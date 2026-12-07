"""Eight acceptance scenarios on Đề 07, including non-destructive replay and rollback."""
import csv
import hashlib
import shutil
from decimal import Decimal
from importlib import import_module
from pathlib import Path

import pytest

from agent_core.common import ROOT, recognized, run_staged, transactions
from agent_core.pipeline import PREP, source_directory

KPI = import_module("skills.03_kpi_engine.run_kpi")


def csv_rows(file):
    with file.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


@pytest.fixture(scope="module")
def source():
    with source_directory() as root:
        yield root


@pytest.fixture(scope="module")
def ready(tmp_path_factory, source):
    output = tmp_path_factory.mktemp("published")
    stats = run_staged(output, "prep-test", lambda stage: PREP.build_prep(source, stage))
    return output, stats


def test_01_normalization(source, ready):
    clean = csv_rows(ready[0] / "data" / "clean.csv")
    record = next(row for row in clean if row["source_file"] == "source_B.csv")
    b = csv_rows(source / "source_B.csv")[int(record["source_row_number"]) - 1]
    assert record["record_id"] == b["src_record_id"].strip().upper()
    assert record["record_date"] == PREP.as_date(b["src_record_date"].strip())
    assert len(record["record_date"]) == 10 and record["record_date"][4] == "-"
    assert record["store_id"] == b["src_store_id"].strip().upper()
    assert Decimal(record["unit_price"]) == Decimal(b["src_unit_price"].strip().replace(",", ""))
    normalized, errors = PREP.inspect_sale(
        {"record_date": " 09/10/2025 ", "store_id": " s001 ", "unit_price": " 12,050.50 "},
        {"store_id": {"S001"}}, {}, False,
    )
    assert not errors and normalized == {"record_date": "2025-10-09", "store_id": "S001", "unit_price": Decimal("12050.50")}


def test_02_duplicate_trace(ready):
    root, control = ready
    duplicates = csv_rows(root / "data" / "duplicates.csv")
    clean_keys = {row["record_id"] for row in csv_rows(root / "data" / "clean.csv")}
    assert len(duplicates) == control["duplicates"] == 480
    assert all(row["source_file"] and int(row["source_row_number"]) > 0 and row["reason_detail"]
               and row["reason_code"] == "EXACT_DUPLICATE"
               and row["record_id"].strip().upper() in clean_keys for row in duplicates)


def test_03_quarantine_trace(ready, source):
    quarantine = csv_rows(ready[0] / "data" / "quarantine.csv")
    assert len(quarantine) == 2880
    assert {"MISSING_REQUIRED", "INVALID_REFERENCE", "INVALID_DATE", "INVALID_NUMBER"} <= {
        row["reason_code"] for row in quarantine
    }
    assert all(row["source_file"] and row["source_row_number"] and row["reason_code"] and row["reason_detail"]
               for row in quarantine)
    fields, _, enums = PREP.load_contract(source)
    inputs = [
        ({"record_id": ""}, "MISSING_REQUIRED"), ({"record_date": ""}, "MISSING_REQUIRED"),
        ({"unit_price": ""}, "MISSING_REQUIRED"), ({"store_id": "UNKNOWN"}, "INVALID_REFERENCE"),
    ]
    import pandas as pd
    valid = csv_rows(ready[0] / "data" / "clean.csv")[0]
    rows = pd.DataFrame([{**valid, **edit, "source_file": "fixture", "source_row_number": i}
                         for i, (edit, _) in enumerate(inputs, 1)])
    # Distinct keys isolate the four row-quality failures from collision handling.
    rows.loc[1:, "record_id"] = ["CASE2", "CASE3", "CASE4"]
    valid_rows, rejected, duplicate, _ = PREP.classify(rows, fields, PREP.lookup_tables(source), enums)
    assert valid_rows.empty and duplicate.empty
    for rejected_record, (edit, reason) in zip(rejected.to_dict("records"), inputs):
        assert rejected_record["reason_code"] == reason
        assert all(rejected_record[key] == old for key, old in edit.items())


def test_04_valid_outlier_retained(ready):
    clean = csv_rows(ready[0] / "data" / "clean.csv")
    explicit = max((row for row in clean if row["status"] == "COMPLETED"), key=lambda row: Decimal(row["revenue"]))
    assert explicit["is_valid_outlier"] == "True" and explicit["outlier_reason"]
    assert int(explicit["quantity"]) > 0 and Decimal(explicit["unit_price"]) >= 0
    assert sum(row["is_valid_outlier"] == "True" for row in clean) == ready[1]["outliers"]


def test_05_anti_fanout(ready):
    root, control = ready
    clean = transactions(root / "data" / "clean.csv")
    joined = transactions(root / "data" / "enriched_transactions.csv")
    events = csv_rows(root / "data" / "events_agg.csv")
    monthly = csv_rows(root / "data" / "monthly_unit_vs_target.csv")
    assert len({r["record_id"] for r in events}) == len(events)
    assert sum(int(row["event_count"]) for row in events) == 72485
    assert len(monthly) == len({(row["month"], row["store_id"]) for row in monthly}) == 360
    assert len(clean) == len(joined) == control["enriched"]
    assert sum(clean["revenue"]) == sum(joined["revenue"])
    assert len(clean) + control["quarantine"] + control["duplicates"] == control["raw"] == 48480


def test_06_kpi_and_zero_denominator():
    d = Decimal
    assert recognized("COMPLETED", 1, d("10.5"), d("5"), d("0")) == (d(11), d(5), d(6))
    assert recognized("RETURNED", 1, d("10.5"), d("5"), d("0")) == (0, 0, 0)
    sample = {"revenue": d(100), "gross_profit": d(40), "completed_count": 4, "near_completed_count": 1}
    values = KPI.record_kpis(sample, d(200))
    assert (values["aov"], values["gross_margin"], values["near_share"], values["target_attainment"]) == (25, d(".4"), d(".25"), d(".5"))
    zeros = KPI.record_kpis(dict.fromkeys(sample, 0), 0)
    assert all(zeros[key] is None for key in ("aov", "gross_margin", "near_share", "target_attainment"))
    assert zeros["kpi_warnings"].count("zero_denominator") == 4


def test_07_replay_idempotency(source, ready):
    state = ROOT / "tests" / "state_copy" / "replay"
    state_data = state / "data"
    state_data.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ready[0] / "data" / "clean.csv", state_data / "clean.csv")
    first = PREP.replay_once(source, state)
    first_keys = {row["record_id"] for row in csv_rows(state_data / "clean.csv")}
    second = PREP.replay_once(source, state)
    second_keys = {row["record_id"] for row in csv_rows(state_data / "clean.csv")}
    assert first["after"] - first["before"] == 1000 and first["duplicates"] == 50
    assert first_keys == second_keys and first["after"] == first["unique"] == second["after"] == second["unique"]
    assert first["revenue"] == second["revenue"] and second["duplicates"] == 1050
    key_sha = hashlib.sha256("\n".join(sorted(first_keys)).encode()).hexdigest()
    print(f"Replay evidence: first={first}, second={second}, equal_keys={len(first_keys)}, keys_SHA256={key_sha}")


def test_08_missing_column_rollback(source, ready, tmp_path):
    sandbox = tmp_path / "source"
    shutil.copytree(source, sandbox)
    file = sandbox / "source_A.csv"
    records = csv_rows(file)
    columns = [name for name in records[0] if name != "unit_price"]
    with file.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(records)
    output = ready[0]
    def hashes():
        return {file.name: hashlib.sha256(file.read_bytes()).hexdigest()
                for file in (output / "data").glob("*.csv")}
    prior = hashes()
    with pytest.raises(ValueError, match="Gate 1.*unit_price"):
        run_staged(output, "rollback-test", lambda stage: PREP.build_prep(sandbox, stage))
    assert prior and hashes() == prior
    print(f"Rollback evidence: {len(prior)} CSV SHA-256 hashes unchanged")
    for name, sha in sorted(prior.items()):
        print(f"  {name}: before={sha}, after={sha}")


def test_09_independent_audit_ratio_of_integer_counts(ready, source):
    from independent_kpi_audit import check

    output = ready[0]
    run_staged(output, "kpi-audit-test", lambda stage: KPI.build_kpi(output / "data", stage))
    result = check(output / "data", source)
    assert len(result["checks"]) == 18
    assert all(row["pass"] and Decimal(row["diff"]) == 0 for row in result["checks"])
    assert all(Decimal(row["actual"]) > 0 for row in result["checks"] if row["metric"] == "near_share")
