"""Normalize every historical sales row and publish audited, enriched outputs."""

import argparse
import csv
import hashlib
import json
import re
from collections import Counter
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from time import perf_counter

import pandas as pd

from agent_core.common import (
    LIMIT, ZERO, cli, number, pct, ratio, recognized, require, run_staged, table,
    write_csv, write_json,
)

COUNTS = {"source_A.csv": 24_000, "source_B.csv": 24_480}
TRACE = ("source_file", "source_row_number")
REASONS = ("reason_code", "reason_detail")
DIMENSIONS = {
    "units.csv": ("store_id", "unit_name", "region"),
    "items.csv": ("product_id", "item_name", "category", "standard_price", "sla_days"),
    "parties.csv": ("customer_id", "segment"),
}
DECIMAL = re.compile(r"[+-]?(?:\d+|\d{1,3}(?:,\d{3})+)(?:\.\d+)?")
DATE_PATTERNS = ((r"\d{4}-\d{2}-\d{2}", "%Y-%m-%d"), (r"\d{2}/\d{2}/\d{4}", "%d/%m/%Y"))


def load_contract(root):
    doc = (root / "DATA_DICTIONARY.md").read_text(encoding="utf-8-sig")
    parts = re.split(r"(?m)^## (\d+) ", doc)
    sections = dict(zip(parts[1::2], parts[2::2]))
    require({"2", "3", "4", "5", "6"}.issubset(sections), "Gate 1: thiếu mục trong DATA_DICTIONARY.md")
    fields = dict(re.findall(r"(?m)^\| ([a-z_]+) \| ([^\n|]+) \|", sections["2"]))
    required = {"record_id", "record_date", "store_id", "product_id", "customer_id", "channel",
                "quantity", "unit_price", "unit_cost", "discount_rate", "status", "shelf_days_remaining"}
    require(set(fields) == required, "Gate 1: lược đồ giao dịch Mục 2 không tương thích")
    require(all(label in fields["record_date"] for label in ("YYYY-MM-DD", "DD/MM/YYYY"))
            and "ROUND_HALF_UP" in sections["5"], "Gate 1: thay đổi hợp đồng ngày hoặc ghi nhận tiền")
    mappings = json.loads((root / "schema_mapping.json").read_text(encoding="utf-8-sig"))
    for name in COUNTS:
        mapping = mappings.get(name, {})
        require(len(mapping) == len(fields) and set(mapping.values()) == set(fields),
                f"Gate 1: ánh xạ cho {name} thiếu cột hoặc trùng đích")
    return list(fields), mappings, {
        field: set(re.findall(r"\b[A-Z_]{2,}\b", fields[field])) for field in ("status", "channel")
    }


def read_source(path, columns):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle, strict=True)
        header = next(reader, [])
        missing = sorted(set(columns) - set(header))
        require(not missing and header and len(header) == len(set(header)),
                f"Gate 1: {path.name} thiếu cột {', '.join(missing) or 'hoặc trùng tiêu đề'}")
        rows = []
        for index, row in enumerate(reader, 1):
            require(len(row) == len(header), f"Gate 1: {path.name}, bản ghi {index} sai số cột CSV")
            rows.append(row)
    return pd.DataFrame(rows, columns=header, dtype=object)


def sales_source(path, mapping):
    data = read_source(path, mapping).loc[:, list(mapping)].rename(columns=mapping)
    return data.assign(source_file=path.name, source_row_number=range(1, len(data) + 1))


def as_date(value):
    for pattern, fmt in DATE_PATTERNS:
        if re.fullmatch(pattern, value):
            try:
                return datetime.strptime(value, fmt).date().isoformat()
            except ValueError:
                return None
    return None


def as_decimal(value):
    return Decimal(value.replace(",", "")) if DECIMAL.fullmatch(value) else None


def lookup_tables(root):
    data = {}
    for filename, fields in DIMENSIONS.items():
        frame = read_source(root / filename, fields)[list(fields)].copy()
        key = fields[0]
        frame[key] = frame[key].str.strip().str.upper()
        require(frame[key].ne("").all() and frame[key].is_unique, f"Gate 2: khóa danh mục {filename} không hợp lệ")
        data[filename] = frame
    return data


def inspect_sale(row, memberships, enums, replay):
    normalized = {}
    issues = {}
    for field, raw in row.items():
        if field in TRACE:
            continue
        value = raw.strip()
        normalized[field] = value
        if not value:
            issues[field] = ("MISSING_REQUIRED", f"{field} trống")
            continue
        if field.endswith("_id") or field in enums:
            normalized[field] = value.upper()
            if field in memberships and normalized[field] not in memberships[field]:
                issues[field] = ("INVALID_REFERENCE", f"{field}={value} ngoài danh mục")
            if field in enums and normalized[field] not in enums[field]:
                issues[field] = ("INVALID_ENUM", f"{field}={value} ngoài miền")
        elif field == "record_date":
            day = as_date(value)
            if day is None or not ("2025-01-01" <= day <= ("2026-01-31" if replay else "2025-12-31")):
                issues[field] = ("INVALID_DATE", f"{field}={value} sai định dạng hoặc ngoài kỳ")
            if day is not None:
                normalized[field] = day
        else:
            value_decimal = as_decimal(value)
            if value_decimal is None:
                issues[field] = ("INVALID_NUMBER", f"{field}={value} không chuyển được sang số")
                continue
            normalized[field] = value_decimal
            integer = field in ("quantity", "shelf_days_remaining")
            if (integer and value_decimal != value_decimal.to_integral_value()) or (
                field == "quantity" and value_decimal <= 0
            ) or value_decimal < 0 or (field == "discount_rate" and value_decimal > 1):
                issues[field] = ("OUT_OF_DOMAIN", f"{field}={value} ngoài miền hợp lệ")
            elif integer:
                normalized[field] = int(value_decimal)
    return normalized, issues


def flagged(frame):
    """Flag valid extremes using Q1/Q3 outer fences within each status."""
    labels = pd.Series("", index=frame.index, dtype=object)
    for status, group in frame.groupby("status", sort=True):
        fields = ("quantity", "unit_price", "unit_cost")
        if status == "COMPLETED":
            fields += ("revenue",)
        for field in fields:
            values = group[field].astype(float)
            lower, upper = values.quantile([0.25, 0.75])
            iqr = upper - lower
            low, high = lower - 3 * iqr, upper + 3 * iqr
            for idx in values.index[(values < low) | (values > high)]:
                note = f"{field} ngoài [{low:.6g}, {high:.6g}] theo ngưỡng 3×IQR của {status}"
                labels.at[idx] = " | ".join(filter(None, (labels.at[idx], note)))
    return frame.assign(is_valid_outlier=labels.ne(""), outlier_reason=labels)


def classify(raw, fields, lookups, enums, *, replay=False):
    memberships = {frame.columns[0]: set(frame.iloc[:, 0]) for frame in lookups.values()}
    records = raw[[*fields, *TRACE]].to_dict("records")
    inspection = [inspect_sale(row, memberships, enums, replay) for row in records]
    groups = {}
    for index, (norm, _) in enumerate(inspection):
        if norm["record_id"]:
            groups.setdefault(norm["record_id"], []).append(index)
    rejected = {}
    duplicate = {}
    for key, indexes in groups.items():
        if len(indexes) == 1:
            continue
        first = indexes[0]
        if any(inspection[index][0] != inspection[first][0] for index in indexes[1:]):
            for index in indexes:
                rejected[index] = ("CONFLICTING_RECORD_ID", f"record_id={key} có nội dung khác nhau")
        else:
            anchor = records[first]
            for index in indexes[1:]:
                duplicate[index] = ("EXACT_DUPLICATE", f"Bản giữ lại {anchor['source_file']}:{anchor['source_row_number']}")
    keep, quarantine, duplicates = [], [], []
    for index, (row, (normalized, issues)) in enumerate(zip(records, inspection)):
        if index in duplicate:
            code, detail = duplicate[index]
            duplicates.append({**row, "reason_code": code, "reason_detail": detail})
        elif index in rejected or issues:
            if index in rejected:
                code, detail = rejected[index]
            else:
                code = "|".join(dict.fromkeys(value[0] for value in issues.values()))
                detail = " | ".join(value[1] for value in issues.values())
            quarantine.append({**row, "reason_code": code, "reason_detail": detail})
        else:
            r, c, g = recognized(*(normalized[key] for key in (
                "status", "quantity", "unit_price", "unit_cost", "discount_rate"
            )))
            keep.append({**normalized, **{key: row[key] for key in TRACE},
                         "month": normalized["record_date"][:7], "revenue": r,
                         "direct_cost": c, "gross_profit": g, "gross_margin": ratio(g, r)})
    trace_columns = [*fields, *TRACE]
    clean = pd.DataFrame(keep, columns=[*trace_columns, "month", "revenue", "direct_cost", "gross_profit", "gross_margin"])
    quarantine = pd.DataFrame(quarantine, columns=[*trace_columns, *REASONS])
    duplicates = pd.DataFrame(duplicates, columns=[*trace_columns, *REASONS])
    require(len(raw) == len(clean) + len(quarantine) + len(duplicates), "Gate 2: sai cân bằng dòng")
    classified = pd.concat([part[list(TRACE)] for part in (clean, quarantine, duplicates)])
    require(not classified.duplicated().any(), "Gate 2: dòng nguồn xuất hiện nhiều lần")
    require(clean["record_id"].is_unique, "Gate 2: khóa clean không duy nhất")
    return flagged(clean), quarantine, duplicates, inspection


def integrity(root, expected):
    path = root / "manifest.json"
    if not path.exists() and expected != 48_480:
        return {}
    manifest = json.loads(path.read_text(encoding="utf-8-sig"))
    entries = {item["file"]: item for item in manifest}
    require(set(entries) == {*COUNTS, *DIMENSIONS, "targets.csv", "context.csv", "events.csv", "replay_batch.csv"},
            "Gate 1: manifest thiếu hoặc dư tên tệp")
    digests = {}
    for filename, item in entries.items():
        content = (root / filename).read_bytes()
        digest = hashlib.sha256(content).hexdigest()
        require(digest == item["sha256"] and len(content) == item["bytes"],
                f"Gate 1: sai checksum/kích thước {filename}")
        digests[filename] = digest
    for filename in ("schema_mapping.json", "DATA_DICTIONARY.md", "manifest.json"):
        digests[filename] = hashlib.sha256((root / filename).read_bytes()).hexdigest()
    return digests


def monthly_lookup(root, filename, more):
    keys = ["month", "store_id"]
    frame = read_source(root / filename, [*keys, *more])[[*keys, *more]].copy()
    frame["store_id"] = frame["store_id"].str.strip().str.upper()
    require(frame["store_id"].ne("").all() and frame["month"].str.fullmatch(r"\d{4}-(0[1-9]|1[0-2])").all()
            and not frame.duplicated(keys).any(), f"Gate 2: khóa tháng–đơn vị sai hoặc lặp trong {filename}")
    return frame


def event_summary(root):
    fields = ("event_id", "record_id", "event_type", "event_date", "event_score")
    events = read_source(root / "events.csv", fields)[list(fields)].copy()
    for col in fields[:3]:
        events[col] = events[col].str.strip().str.upper()
    require(events["event_id"].ne("").all() and events["event_id"].is_unique and events["record_id"].ne("").all(),
            "Gate 2: mã sự kiện hoặc record_id sai")
    require(events["event_type"].eq("QUALITY_REPORT").all(), "Gate 1: event_type ngoài QUALITY_REPORT của từ điển")
    events["event_date"] = events["event_date"].str.strip().map(as_date)
    events["event_score"] = events["event_score"].map(as_decimal)
    require(events["event_date"].notna().all()
            and events["event_score"].map(lambda s: s is not None and 1 <= s <= 5).all(),
            "Gate 1: ngày/điểm sự kiện ngoài miền")
    events["event_score"] = events["event_score"].astype(float)
    agg = events.groupby("record_id", as_index=False).agg(
        event_count=("event_id", "size"), event_score_mean=("event_score", "mean"),
        first_event_date=("event_date", "min"), last_event_date=("event_date", "max"),
    )
    agg["has_return_event"] = pd.NA
    agg["has_refund_event"] = pd.NA
    require(agg["record_id"].is_unique and int(agg["event_count"].sum()) == len(events),
            "Gate 2: events_agg không bảo toàn hoặc khóa lặp")
    return agg


def enrich(clean, lookups, context, events):
    audits = []
    frame = clean
    for name, right, keys in (
        *((name, dimension, [dimension.columns[0]]) for name, dimension in lookups.items()),
        ("context.csv", context, ["month", "store_id"]), ("events_agg", events, ["record_id"]),
    ):
        count = len(frame)
        revenue = sum(frame["revenue"], ZERO)
        frame = frame.merge(right, how="left", on=keys, validate="many_to_one")
        actual = sum(frame["revenue"], ZERO)
        require(len(frame) == count and actual == revenue,
                f"Gate 2: fanout hoặc lệch doanh thu tại {name}")
        audits.append([name, count, len(frame), str(revenue), str(actual), str(actual - revenue)])
    frame["event_count"] = frame["event_count"].fillna(0).astype(int)
    return frame, audits


def monthly_results(clean, targets, context):
    keys = ["month", "store_id"]
    working = clean.assign(
        completed=clean["status"].eq("COMPLETED").astype(int),
        near=(clean["status"].eq("COMPLETED") & clean["shelf_days_remaining"].le(3)).astype(int),
    )
    metrics = working.groupby(keys, as_index=False).agg(
        transaction_count=("record_id", "size"), completed_count=("completed", "sum"),
        near_completed_count=("near", "sum"), revenue=("revenue", "sum"),
        direct_cost=("direct_cost", "sum"), gross_profit=("gross_profit", "sum"),
    )
    universe = pd.concat([metrics[keys], targets[keys]], ignore_index=True).drop_duplicates()
    metrics = universe.merge(metrics, on=keys, how="left", validate="one_to_one").fillna(0)
    for field in ("transaction_count", "completed_count", "near_completed_count"):
        metrics[field] = metrics[field].astype(int)
    count, revenue = int(metrics["transaction_count"].sum()), sum(metrics["revenue"], ZERO)
    require(count == len(clean) and revenue == sum(clean["revenue"], ZERO), "Gate 2: tổng hợp tháng–đơn vị sai")
    targets["revenue_target"] = targets["revenue_target"].map(as_decimal)
    require(targets["revenue_target"].map(lambda n: n is not None and n >= 0).all(),
            "Gate 1: revenue_target ngoài miền")
    steps = []
    for name, lookup in (("targets.csv (tháng–đơn vị)", targets), ("context.csv (tháng–đơn vị)", context)):
        previous_rows = len(metrics)
        metrics = metrics.merge(lookup, on=keys, how="left", validate="one_to_one")
        require(len(metrics) == previous_rows and int(metrics["transaction_count"].sum()) == count
                and sum(metrics["revenue"], ZERO) == revenue,
                f"Gate 2: nối tháng–đơn vị sai tại {name}")
        steps.append([name, count, count, str(revenue), str(revenue), "0"])
    require(metrics["revenue_target"].notna().sum() == len(targets) and
            sum(metrics["revenue_target"].dropna(), ZERO) == sum(targets["revenue_target"], ZERO),
            "Gate 2: tổng chỉ tiêu hoặc số khóa chỉ tiêu bị nhân lên")
    metrics["target_attainment"] = [
        ratio(rev, None if pd.isna(target) else target) for rev, target in
        zip(metrics["revenue"], metrics["revenue_target"])
    ]
    return metrics.sort_values(keys), steps


def quality_profile(raw, fields, inspection):
    rows = []
    for field in fields:
        nulls = int(raw[field].str.strip().eq("").sum())
        types = Counter(type(norm[field]).__name__ for norm, issues in inspection if field not in issues)
        problems = Counter(issues[field][0] for _, issues in inspection if field in issues)
        rows.append({"field": field, "raw_type": "CSV text", "parsed_types": str(dict(sorted(types.items()))),
                     "missing_count": nulls, "missing_rate": nulls / len(raw),
                     "invalid_reference": problems["INVALID_REFERENCE"], "invalid_other": sum(problems.values()) - nulls - problems["INVALID_REFERENCE"]})
    return pd.DataFrame(rows)


def build_prep(root, stage, *, expected_rows=48_480):
    started = perf_counter()
    fields, mappings, enums = load_contract(root)
    parts = [sales_source(root / name, mappings[name]) for name in COUNTS]
    fingerprints = integrity(root, expected_rows)
    raw = pd.concat(parts, ignore_index=True)
    require(len(raw) == expected_rows and (expected_rows != 48_480 or
            dict(zip(COUNTS, map(len, parts))) == COUNTS), "Gate 2: số dòng nguồn không đạt mức lịch sử")
    lookups = lookup_tables(root)
    clean, quarantine, duplicates, inspection = classify(raw, fields, lookups, enums)
    if expected_rows == 48_480:
        require(not clean.empty, "Gate 2: không còn giao dịch hợp lệ")
    profile = quality_profile(raw, fields, inspection)
    memberships = {frame.columns[0]: set(frame.iloc[:, 0]) for frame in lookups.values()}
    clean_text = clean[fields].astype(str)
    after_inspection = [inspect_sale(row, memberships, enums, False) for row in clean_text.to_dict("records")]
    require(all(not issues for _, issues in after_inspection), "Gate 2: tập sạch vẫn có trường ngoài hợp đồng")
    after_profile = quality_profile(clean_text, fields, after_inspection)
    context = monthly_lookup(root, "context.csv", ["promo_index", "operating_days"])
    targets = monthly_lookup(root, "targets.csv", ["revenue_target"])
    events = event_summary(root)
    enriched, detail = enrich(clean, lookups, context, events)
    monthly, monthly_detail = monthly_results(clean, targets, context)
    revenue = sum(clean["revenue"], ZERO)
    outliers = clean.loc[clean["is_valid_outlier"]]
    raw_records = [norm for norm, issues in inspection if not issues]
    raw_valid = pd.DataFrame(raw_records, columns=fields)
    raw_valid["revenue"] = [
        recognized(*values)[0] for values in raw_valid[["status", "quantity", "unit_price", "unit_cost", "discount_rate"]].itertuples(index=False, name=None)
    ]
    raw_extremes = int(flagged(raw_valid)["is_valid_outlier"].sum())
    require(fingerprints == integrity(root, expected_rows), "Gate 1: tệp nguồn thay đổi giữa lần chạy")
    stats = {
        "raw": len(raw), "source_A": len(parts[0]), "source_B": len(parts[1]), "clean": len(clean),
        "quarantine": len(quarantine), "duplicates": len(duplicates), "raw_candidate_outliers": raw_extremes,
        "outliers": len(outliers), "enriched": len(enriched), "event_rows": int(events["event_count"].sum()),
        "event_keys": len(events), "event_unmatched": int((~events["record_id"].isin(clean["record_id"])).sum()),
        "monthly_unit_keys": len(monthly), "revenue_before": str(revenue),
        "revenue_after": str(sum(enriched["revenue"], ZERO)), "join_delta": "0",
        "promo_context_missing": int(enriched["promo_index"].isna().sum()),
        "monthly_missing_target": int(monthly["revenue_target"].isna().sum()),
        "quality_after": after_profile.to_dict("records"),
        "source_sha256": fingerprints, "gate_1": "PASS", "gate_2": "PASS",
    }
    for name, frame in {
        "clean": clean, "quarantine": quarantine, "duplicates": duplicates,
        "enriched_transactions": enriched, "monthly_unit_vs_target": monthly,
        "events_agg": events, "quality_before": profile, "valid_outliers": outliers,
    }.items():
        write_csv(frame, stage / "data" / f"{name}.csv")
    if quarantine["reason_code"].eq("CONFLICTING_RECORD_ID").any():
        raise ValueError("Gate 2: mã giao dịch trùng khác nội dung. Xem quarantine.csv trong staging.")
    write_json(stats, stage / "data" / "task2_controls.json")
    counts = [
        ("Nguồn A", len(parts[0])), ("Nguồn B", len(parts[1])), ("Tổng đầu vào", len(raw)),
        ("Hợp lệ", len(clean)), ("Cách ly", len(quarantine)), ("Dư lặp", len(duplicates)),
        ("Sau làm giàu", len(enriched)), ("Ngoại lai hợp lệ giữ lại", len(outliers)),
    ]
    reasons = [(label, reason, n) for label, frame in (("Cách ly", quarantine), ("Dư lặp", duplicates))
               for reason, n in frame["reason_code"].value_counts().items()]
    quality = [
        (row.field, row.raw_type, row.parsed_types, row.missing_count, pct(row.missing_rate), row.invalid_reference, row.invalid_other)
        for row in profile.itertuples(index=False)
    ]
    after_quality = [
        (row.field, row.parsed_types, row.missing_count, row.invalid_reference, row.invalid_other)
        for row in after_profile.itertuples(index=False)
    ]
    candidates = [
        (row.record_id, row.source_file, row.source_row_number, number(row.revenue), row.outlier_reason)
        for row in outliers.sort_values("revenue", ascending=False).head(10).itertuples(index=False)
    ]
    report = f"""# Task 2 — Chất lượng dữ liệu và đối soát

## Chất lượng trước xử lý

Toàn bộ {number(len(raw))} dòng được đọc dưới dạng văn bản CSV trước khi chuẩn hóa. Kiểu bên dưới là kiểu của các giá trị chuyển đổi hợp lệ. Các lỗi tính theo trường có thể đồng thời xuất hiện trên cùng một dòng.

{table(("Cột", "Kiểu nguồn", "Kiểu sau đọc", "Khuyết", "Tỷ lệ", "Mã ngoài danh mục", "Sai khác"), quality)}

Có {number(len(duplicates))} bản dư tương đương sau khi chuẩn hóa khóa và giá trị. Trên các dòng đạt miền giá trị trước khử lặp, {number(raw_extremes)} dòng có ít nhất một giá trị nằm ngoài ngưỡng 3×IQR theo trạng thái.

## Kết quả sau xử lý

{table(("Tập dữ liệu", "Số dòng"), counts)}

Tái kiểm tra từng trường trên toàn bộ {number(len(clean))} giao dịch sạch sau chuẩn hóa và khử lặp. Khuyết, mã sai và các lỗi miền được đếm lại từ tập sạch, không lấy bằng cách trừ tổng lỗi đầu vào.

{table(("Cột", "Kiểu sau xử lý", "Khuyết sau", "Mã sai sau", "Lỗi khác sau"), after_quality)}

{table(("Tập", "Mã lý do", "Số dòng"), reasons)}

Giữ cả ba trạng thái hợp lệ. Mỗi dòng cách ly hoặc dư lặp có tệp nguồn, số bản ghi và lý do. [Cách ly](../data/quarantine.csv) · [Dư lặp](../data/duplicates.csv)

## Ngoại lai hợp lệ giữ lại

{table(("Giao dịch", "Tệp", "Dòng", "Doanh thu (VNĐ)", "Cờ"), candidates)}

[Toàn bộ danh sách ngoại lai hợp lệ](../data/valid_outliers.csv)

## Gate 2 — Anti-Fanout

{table(("Bước nối", "Giao dịch trước", "Giao dịch sau", "Doanh thu trước (VNĐ)", "Doanh thu sau (VNĐ)", "Sai lệch"), detail + monthly_detail)}

{number(stats['event_rows'])} sự kiện về {number(stats['event_keys'])} khóa giao dịch. Có {number(stats['event_unmatched'])} khóa sự kiện nằm ngoài tập sạch. Ngày sự kiện đầu/cuối và điểm trung bình chỉ có khi có sự kiện. Từ điển chỉ quy định QUALITY_REPORT nên hai cờ trả hàng và hoàn tiền từ sự kiện để NA. Có {number(stats['monthly_missing_target'])} khóa tháng–đơn vị thiếu chỉ tiêu và {number(stats['promo_context_missing'])} giao dịch thiếu bối cảnh sau nối. Gate 2 đạt, tổng chỉ tiêu được bảo toàn và sai lệch doanh thu sau nối bằng 0 VNĐ.

## Phạm vi dữ liệu

{LIMIT}
"""
    (stage / "reports" / "Task2_Data_Quality_Report.md").write_text(report, encoding="utf-8")
    lines = [f"Task 2 | Gate 1 PASS | Gate 2 PASS | {perf_counter() - started:.3f} s",
             f"{len(raw)} = {len(clean)} + {len(quarantine)} + {len(duplicates)}",
             f"Enriched={len(enriched)} | Revenue before={revenue} | Revenue after={stats['revenue_after']} | delta=0",
             f"Event rows={stats['event_rows']} | event unique keys={len(events)} | monthly-unit keys={len(monthly)}"]
    (stage / "logs" / "task2_prep.log").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines), flush=True)
    return stats


def replay_once(root, state_root):
    def build(stage):
        fields, _, enums = load_contract(root)
        base = read_source(state_root / "data" / "clean.csv", [*fields, *TRACE])
        base["source_row_number"] = base["source_row_number"].astype(int)
        batch = sales_source(root / "replay_batch.csv", {field: field for field in fields})
        records = pd.concat([base, batch], ignore_index=True)
        # The same replay line is legitimate input on both runs. Its new occurrence gets a distinct trace.
        repeated = records.duplicated(list(TRACE), keep="first")
        records.loc[repeated, "source_file"] = records.loc[repeated, "source_file"] + "#replay_attempt"
        clean, quarantine, duplicates, _ = classify(records, fields, lookup_tables(root), enums, replay=True)
        require(quarantine.empty, "Replay có giao dịch xung đột hoặc không hợp lệ")
        write_csv(clean, stage / "data" / "clean.csv")
        return {"before": len(base), "after": len(clean), "unique": clean["record_id"].nunique(),
                "duplicates": len(duplicates), "revenue": str(sum(clean["revenue"], ZERO))}
    return run_staged(state_root, "replay", build)


def main():
    args = cli("Task 2 — Chuẩn bị toàn bộ dữ liệu bán", source=True).parse_args()
    run_staged(args.output_dir, "task2", lambda stage: build_prep(args.data_dir, stage))


if __name__ == "__main__":
    main()
