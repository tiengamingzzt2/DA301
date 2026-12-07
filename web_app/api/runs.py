"""Per-request execution and browser download data from the DA301 pipeline."""

import base64
import csv
import gzip
import hashlib
from io import BytesIO
import json
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4
from PIL import Image

from agent_core.common import require
from agent_core.pipeline import PACKAGED_SOURCE, PREP, pipeline, source_directory
from agent_core.reporting import render_html
from web_app.api.decision_support import Benchmark, build_support
from web_app.api.reviews import evidence_hashes

MAX_CSV_BYTES = 4_200_000
MAX_RESULT_BYTES = 16_000_000

TABLES = {
    "profile": "quality_before",
    "eda_monthly": "eda_monthly_trend",
    "eda_shelf": "eda_shelf_day_profile",
    "eda_categories": "eda_group_comparison",
    "outliers": "eda_outlier_examples",
    "kpi": "kpi_summary",
    "quarters": "quarter_comparison",
    "categories": "gp_variance_by_category",
    "stores": "gp_variance_by_store_region",
    "expiry": "near_expiry_comparison",
    "mix": "near_expiry_product_mix",
    "hypotheses": "hypothesis_tests",
    "channels": "gp_variance_by_channel",
}
DOWNLOADS = (
    *(("data", name + ".csv") for name in (
        "clean", "quarantine", "duplicates", "enriched_transactions", "monthly_unit_vs_target",
        "events_agg", "quality_before", "valid_outliers", "eda_summary_stats", "eda_correlation",
        "eda_monthly_trend", "eda_group_comparison", "eda_shelf_day_profile", "eda_outlier_examples",
        "eda_hypotheses", "kpi_summary", "kpi_monthly_unit", "quarter_comparison",
        "gp_variance_by_category", "gp_variance_by_store_region", "gp_variance_by_channel",
        "near_expiry_comparison", "near_expiry_product_mix", "hypothesis_tests", "action_baselines",
    )),
    *(("data", name + ".json") for name in (
        "task2_controls", "eda_controls", "diagnostic_controls", "independent_kpi_audit", "execution_log",
    )),
    *(("reports", name) for name in (
        "Task2_Data_Quality_Report.md", "Task3_EDA_Report.md", "Task4_KPI_and_Diagnostic_Report.md",
        "FINAL_EXECUTIVE_REPORT.md", "FINAL_EXECUTIVE_REPORT.html",
    )),
    *(("charts", name + ".png") for name in (
        "01_revenue_distribution", "02_monthly_trend", "03_group_comparison",
        "04_shelf_life_vs_discount", "05_gp_waterfall_q3_q4", "06_near_expiry_comparison",
    )),
    ("logs", "pipeline_execution.log"),
)


def csv_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle, strict=True))


def json_file(path):
    return json.loads(path.read_text(encoding="utf-8"), parse_constant=lambda _: None)


def chart_preview(path):
    """Only the review thumbnail is reduced; downloadable PNG evidence stays untouched."""
    with Image.open(path) as original:
        thumbnail = original.convert("RGB")
        thumbnail.thumbnail((1000, 700), Image.Resampling.LANCZOS)
        content = BytesIO()
        thumbnail.save(content, format="JPEG", quality=82, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(content.getvalue()).decode("ascii")


def artifacts(output, files):
    result = []
    for directory, name in files:
        data = (output / directory / name).read_bytes()
        result.append({"name": name, "directory": directory, "bytes": len(data),
                       "gzip_base64": base64.b64encode(gzip.compress(data, mtime=0)).decode("ascii")})
    return result


def download_manifest(output, files, run_id, mode, label):
    """Describe exact per-run bytes; the manifest excludes its own hash."""
    entries = []
    for directory, name in files:
        content = (output / directory / name).read_bytes()
        entries.append({"path": f"{directory}/{name}", "bytes": len(content),
                        "sha256": hashlib.sha256(content).hexdigest()})
    require(len({entry["path"] for entry in entries}) == len(entries), "Gói kết quả trùng đường dẫn")
    manifest = {"run_id": run_id, "mode": mode, "input_label": label,
                "source_sha256": json_file(output / "data" / "task2_controls.json")["source_sha256"],
                "files": entries, "self_hash_excluded": True}
    (output / "data" / "download_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return (*files, ("data", "download_manifest.json"))


def dashboard_histogram(clean, expected):
    """Use interpretable 100,000-VND bins and retain all large sales in a tail bin."""
    bins = [0] * 9
    with clean.open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle, strict=True):
            if row["status"] == "COMPLETED":
                bins[min(int(row["revenue"]) // 100_000, 8)] += 1
    require(sum(bins) == expected, "Gate 3: phân phối Web không khớp số giao dịch hoàn tất")
    return [{"bin": f"{index * 100}–{(index + 1) * 100}" if index < 8 else "≥800", "count": count}
            for index, count in enumerate(bins)]


def stage_upload(source, mode, contents):
    """Overlay a single upload into this request's private copy of the archive."""
    if mode == "standard":
        return
    name = {"replace-a": "source_A.csv", "replace-b": "source_B.csv", "replay": "replay_batch.csv"}[mode]
    (source / name).write_bytes(contents)
    if mode == "replay":
        fields, _, _ = PREP.load_contract(source)
        PREP.sales_source(source / name, {field: field for field in fields})
    manifest = source / "manifest.json"
    entries = json_file(manifest)
    for entry in entries:
        if entry["file"] == name:
            entry["bytes"] = len(contents)
            entry["sha256"] = hashlib.sha256(contents).hexdigest()
    # Gate 1 validates the uploaded schema in the real pipeline. Gate 2 checks the exact historical row counts.
    manifest.write_text(json.dumps(entries, ensure_ascii=False), encoding="utf-8")


def replay_state(source, output, state, *, expect_standard=False):
    state_data = state / "data"
    state_data.mkdir(parents=True)
    historical = output / "data" / "clean.csv"
    shutil.copyfile(historical, state_data / "clean.csv")
    initial_keys = {row["record_id"] for row in csv_rows(historical)}
    first = PREP.replay_once(source, state)
    first_rows = csv_rows(state_data / "clean.csv")
    first_keys = {row["record_id"] for row in first_rows}
    second = PREP.replay_once(source, state)
    second_keys = {row["record_id"] for row in csv_rows(state_data / "clean.csv")}
    same = (first_keys == second_keys and first["after"] == second["after"]
            and first["unique"] == second["unique"] == second["after"]
            and first["revenue"] == second["revenue"])
    require(same, "Gate 2: lượt replay thứ hai thay đổi trạng thái đã hợp lệ")
    if expect_standard:
        require(first["after"] - first["before"] == 1000 and first["duplicates"] == 50
                and second["duplicates"] == 1050, "Gate 2: lô replay chuẩn sai số khóa hoặc bản dư")
    evidence = {"first": first, "second": second, "same_keys": same,
                "key_sha256": hashlib.sha256("\n".join(sorted(second_keys)).encode()).hexdigest()}
    new_rows = [row for row in first_rows if row["record_id"] not in initial_keys]
    return evidence, new_rows


def run_analysis(mode, contents, label, emit, review, config: Benchmark):
    run_id = uuid4().hex[:12]
    with TemporaryDirectory(prefix="da301-web-") as temporary, source_directory(archive=PACKAGED_SOURCE) as source:
        parent = Path(temporary)
        output = parent / "outputs"
        replay = None
        added = []
        try:
            stage_upload(source, mode, contents)
        except (ValueError, UnicodeError, csv.Error) as error:
            emit({"kind": "gate", "gate": 1, "status": "STOP", "message": str(error)})
            raise
        emit({"kind": "session", "token": review.token, "run_id": run_id})

        def checkpoint(number, stage):
            nonlocal replay, added
            data = stage / "data"
            if number == 4 and mode == "replay":
                emit({"kind": "log", "message": "Kiểm tra replay hai lượt trước điểm duyệt công bố."})
                replay, added = replay_state(source, stage, parent / "state_copy")
                (data / "replay_result.json").write_text(json.dumps(replay, ensure_ascii=False, indent=2), encoding="utf-8")
            support = build_support(stage, config, number) if number >= 2 else None
            if number == 4:
                report_file = stage / "reports" / "FINAL_EXECUTIVE_REPORT.md"
                report = report_file.read_text(encoding="utf-8")
                report += "\n\n## Mốc so sánh và biên bản duyệt của phiên Web\n\nXem [diễn giải từng KPI và biểu đồ](DECISION_SUPPORT_REPORT.md), [bảng so sánh mốc KPI](../data/benchmark_comparison.csv) và [biên bản bốn điểm duyệt](../data/human_review.json).\n\n"
                report += "Tên người duyệt do người dùng khai báo, chưa xác thực tài khoản. Bản cuối được phát hành sau khi đủ bốn quyết định duyệt; tên, thời gian, nhận xét nằm trong biên bản JSON. Tham số đã chốt: " + json.dumps(config.model_dump(), ensure_ascii=False)
                report += "\n\n" + (stage / "reports" / "DECISION_SUPPORT_REPORT.md").read_text(encoding="utf-8")
                report_file.write_text(report, encoding="utf-8")
                (stage / "reports" / "FINAL_EXECUTIVE_REPORT.html").write_text(render_html(report, stage / "charts"), encoding="utf-8")
            names = {1: ("quality_before", "quarantine", "duplicates"), 2: ("eda_summary_stats", "eda_monthly_trend"),
                     3: ("benchmark_comparison", "kpi_summary"),
                     4: ("gp_variance_by_category", "gp_variance_by_store_region", "near_expiry_comparison")}[number]
            charts = []
            for path in sorted((stage / "charts").glob("*.png")):
                if (number == 2 and path.name[:2] in ("01", "02", "03", "04")) or (number == 4 and path.name[:2] in ("05", "06")):
                    charts.append({"name": path.name, "src": chart_preview(path)})
            preview = {"title": {1: "Duyệt dữ liệu sạch", 2: "Duyệt EDA và giả thuyết", 3: "Duyệt KPI và mốc so sánh", 4: "Duyệt báo cáo và công bố"}[number],
                       "tables": [{"name": name, "total_rows": len(csv_rows(data / f"{name}.csv")), "rows": csv_rows(data / f"{name}.csv")[:50]} for name in names],
                       "summary": json_file(data / "task2_controls.json") if number == 1 else None,
                       "support": support, "charts": charts,
                       "replay": replay,
                       "report": (stage / "reports" / "FINAL_EXECUTIVE_REPORT.md").read_text(encoding="utf-8") if number == 4 else None,
                       "evidence_sha256": evidence_hashes(stage)}
            review.checkpoint(number, preview, emit)
            (data / "human_review.json").write_text(json.dumps({"run_id": run_id, "config": config.model_dump(),
                "identity_verified": False, "reviews": review.history}, ensure_ascii=False, indent=2), encoding="utf-8")

        pipeline(source, output, progress=emit, checkpoint=checkpoint)
        files = DOWNLOADS + (("data", "human_review.json"), ("data", "decision_support.json"),
                             ("data", "benchmark_comparison.csv"), ("reports", "DECISION_SUPPORT_REPORT.md"))
        if mode == "replay":
            files += (("data", "replay_result.json"),)
            if added:
                with (output / "data" / "replay_added_transactions.csv").open(
                    "w", encoding="utf-8-sig", newline=""
                ) as stream:
                    writer = csv.DictWriter(stream, fieldnames=list(added[0]))
                    writer.writeheader()
                    writer.writerows(added)
                files += (("data", "replay_added_transactions.csv"),)
        eda = json_file(output / "data" / "eda_controls.json")
        eda["web_histogram"] = dashboard_histogram(output / "data" / "clean.csv", eda["stats"]["n"])
        result = {
            "kind": "result", "run_id": run_id, "input_label": label, "mode": mode, "replay": replay,
            "quality": json_file(output / "data" / "task2_controls.json"),
            "eda": eda,
            "diagnostic": json_file(output / "data" / "diagnostic_controls.json"),
            "support": json_file(output / "data" / "decision_support.json"),
            "reviews": review.history,
            "tables": {key: csv_rows(output / "data" / f"{filename}.csv") for key, filename in TABLES.items()},
        }
        files = download_manifest(output, files, run_id, mode, label)
        downloads = artifacts(output, files)
        size = len(json.dumps([result, downloads], ensure_ascii=False).encode("utf-8"))
        require(size <= MAX_RESULT_BYTES, "Gói kết quả vượt giới hạn phản hồi 16 MB của Web Agent")
        for download in downloads:
            emit({"kind": "artifact", **download})
        emit(result)


def prepare_check(source, output):
    from agent_core.common import run_staged

    return run_staged(output, "web-test", lambda stage: PREP.build_prep(source, stage))


def run_replay_check(emit):
    with TemporaryDirectory(prefix="da301-web-check-") as temporary, source_directory(archive=PACKAGED_SOURCE) as source:
        parent = Path(temporary)
        output = parent / "outputs"
        emit({"kind": "log", "message": "Đang chuẩn bị trạng thái chuẩn từ 48.480 dòng."})
        prepare_check(source, output)
        emit({"kind": "log", "message": "Đang nạp replay_batch.csv hai lần."})
        evidence, _ = replay_state(source, output, parent / "state_copy", expect_standard=True)
        emit({"kind": "check", "check": "replay", "status": "PASS", **evidence})


def data_hashes(output):
    return {path.name: hashlib.sha256(path.read_bytes()).hexdigest()
            for path in sorted((output / "data").iterdir()) if path.is_file()}


def run_missing_check(emit):
    with TemporaryDirectory(prefix="da301-web-check-") as temporary, source_directory(archive=PACKAGED_SOURCE) as source:
        output = Path(temporary) / "outputs"
        emit({"kind": "log", "message": "Đang tạo bộ kết quả hợp lệ để đối chiếu SHA-256."})
        prepare_check(source, output)
        before = data_hashes(output)
        history = source / "source_A.csv"
        rows = csv_rows(history)
        fields = [name for name in rows[0] if name != "unit_price"]
        with history.open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(rows)
        emit({"kind": "log", "message": "Đang chạy lại với source_A.csv đã bỏ cột unit_price."})
        try:
            prepare_check(source, output)
        except ValueError as error:
            message = str(error)
            require("Gate 1" in message and "unit_price" in message, message)
        else:
            raise ValueError("Gate 1: kiểm thử thiếu cột đã chạy tiếp ngoài dự kiến")
        after = data_hashes(output)
        require(before and before == after, "Gate 2: một hoặc nhiều tệp công bố thay đổi sau lỗi")
        emit({"kind": "check", "check": "missing-column", "status": "PASS", "gate": 1,
              "rejected": True, "unchanged_files": len(before), "same_hashes": before == after, "message": message})
