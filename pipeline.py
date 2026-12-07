"""Stable orchestration entry point for the CLI and HTTP Agent."""
import argparse
import csv
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from contextlib import contextmanager
from importlib import import_module
from pathlib import Path
from time import perf_counter
from zipfile import ZipFile

from agent_core.common import LIMIT, OUTPUTS, ROOT, SOURCE, require, run_staged, transactions, write_json
from agent_core.reporting import build_executive

PACKAGED_SOURCE = ROOT / "web_app" / "assets" / "de07.zip"
ARCHIVE_SHA = {
    "DATA_DICTIONARY.md": "676e4a021ff026436e9f2d06489d7dba2646f3e01059ee940578326005b31e26",
    "manifest.json": "be9470faab32d76421a1ca81bdf6d7d2116bb0a3226144ff74d8288c3bfa580d",
    "schema_mapping.json": "85de2eadab5b06f40b4a408d60afd9bb14f6bc1720c9979a45a44a593919ca79",
}
SOURCE_FILES = {*ARCHIVE_SHA, "source_A.csv", "source_B.csv", "context.csv", "events.csv",
                "items.csv", "parties.csv", "targets.csv", "units.csv", "replay_batch.csv"}
PREP = import_module("skills.01_data_prep.run_prep")


@contextmanager
def source_directory(requested=None, *, archive=None):
    root = Path(requested) if requested else Path(os.environ.get("DA301_SOURCE_DIR", SOURCE))
    if archive is None and (requested or root.is_dir()):
        yield root.resolve()
        return
    with tempfile.TemporaryDirectory(prefix="da301-source-") as temporary:
        restored = Path(temporary) / "Du_lieu" / "De_07"
        restored.mkdir(parents=True)
        with ZipFile(archive or PACKAGED_SOURCE) as bundle:
            require(set(bundle.namelist()) == SOURCE_FILES, "Gói Đề 07 thiếu hoặc dư tệp")
            for name in sorted(SOURCE_FILES):
                content = bundle.read(name)
                if name in ARCHIVE_SHA:
                    require(hashlib.sha256(content).hexdigest() == ARCHIVE_SHA[name], f"Gói Đề 07 sai SHA-256: {name}")
                (restored / name).write_bytes(content)
        yield restored


def audit_kpis(data, source, evidence):
    cmd = [sys.executable, "-B", str(ROOT / "tests" / "independent_kpi_audit.py"),
           "--data", str(data), "--source", str(source), "--evidence", str(evidence)]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    require(proc.returncode == 0, proc.stderr.strip() or "Gate 3: kiểm toán độc lập lỗi")
    return proc.stdout.strip()


def review_extremes(data):
    sales = transactions(data / "enriched_transactions.csv")
    periods = (sales["month"].between("2025-07", "2025-09"), sales["month"].between("2025-10", "2025-12"))
    ordinary = sales["is_valid_outlier"].str.lower().eq("false")
    values = [sales.loc[mask, "gross_profit"].sum() for mask in periods]
    sensitivity = [sales.loc[mask & ordinary, "gross_profit"].sum() for mask in periods]
    delta, filtered_delta = values[1] - values[0], sensitivity[1] - sensitivity[0]
    require((delta > 0) - (delta < 0) == (filtered_delta > 0) - (filtered_delta < 0),
            "Gate 3: ngoại lai hợp lệ làm đổi chiều Δ lợi nhuận gộp, cần duyệt")
    return {"full_delta": str(delta), "sensitivity_delta": str(filtered_delta)}


def pipeline(source, output, progress=None, checkpoint=None):
    evidence = []
    started = perf_counter()

    def record(kind, **values):
        event = {"kind": kind, "elapsed_seconds": round(perf_counter() - started, 3), **values}
        evidence.append(event)
        if progress:
            progress(event)

    def build(stage):
        data = stage / "data"
        tasks = (
            (1, "Chuẩn bị dữ liệu", lambda: PREP.build_prep(source, stage)),
            (2, "EDA", lambda: import_module("skills.02_eda.run_eda").build_eda(data, stage)),
            (3, "KPI", lambda: import_module("skills.03_kpi_engine.run_kpi").build_kpi(data, stage)),
            (4, "Chẩn đoán", lambda: import_module("skills.04_diagnostic_engine.run_diagnostic").build_diagnostic(data, stage)),
        )
        gates = {1: (1, 2), 3: (3,), 4: (4,)}
        for num, label, call in tasks:
            record("skill", skill=num, name=label, status="RUNNING")
            before = perf_counter()
            try:
                result = call()
                if num == 3:
                    audit = audit_kpis(data, source, data / "independent_kpi_audit.json")
                    extreme = review_extremes(data)
                    record("log", message=audit, sensitivity=extreme)
                if num == 4:
                    report = (stage / "reports" / "Task4_KPI_and_Diagnostic_Report.md").read_text(encoding="utf-8")
                    require(LIMIT in report and all(row["return_event_rate"] is None and row["refund_event_rate"] is None
                                                   for row in result["near"]),
                            "Gate 4: báo cáo vượt phạm vi hoặc gán cờ sự kiện ngoài từ điển")
                    build_executive(data, stage)
            except Exception as error:
                detail = str(error)
                gate = next((n for n in range(1,5) if f"Gate {n}" in detail), {1:1, 2:3, 3:3, 4:4}[num])
                record("gate", gate=gate, status="STOP", message=detail)
                raise
            if num == 1:
                record("log", message=f"{result['raw']} = {result['clean']} + {result['quarantine']} + {result['duplicates']}. Δ doanh thu nối = {result['join_delta']} VNĐ.")
            record("skill", skill=num, name=label, status="PASS", seconds=round(perf_counter() - before, 3))
            for gate in gates.get(num, ()):
                record("gate", gate=gate, status="PASS")
            if checkpoint:
                checkpoint(num, stage)
        write_json(evidence, stage / "data" / "execution_log.json")
        (stage / "logs" / "pipeline_execution.log").write_text(
            "\n".join(json.dumps(event, ensure_ascii=False) for event in evidence) + "\n", encoding="utf-8")
        return evidence

    return run_staged(output, "agent", build)


def main():
    parser = argparse.ArgumentParser(description="Chạy bốn Skill, kiểm toán và công bố hàng loạt.")
    parser.add_argument("--data-dir", type=Path)
    parser.add_argument("--output-dir", type=Path, default=OUTPUTS)
    args = parser.parse_args()
    with source_directory(args.data_dir) as source:
        pipeline(source, args.output_dir)


if __name__ == "__main__":
    main()
