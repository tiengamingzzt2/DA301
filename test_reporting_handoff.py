"""Exercise the complete published handoff and rollback, not only generated text."""
import hashlib
import json
import shutil

import pytest

from agent_core.pipeline import pipeline, source_directory
from agent_core.reporting import build_executive
from web_app.api.runs import DOWNLOADS, artifacts, download_manifest


@pytest.fixture(scope="module")
def completed_run(tmp_path_factory):
    output = tmp_path_factory.mktemp("handoff")
    with source_directory() as source:
        pipeline(source, output)
    return output


def test_full_handoff_and_manifest(completed_run):
    output = completed_run
    files = download_manifest(output, DOWNLOADS, "test-run", "standard", "Bộ chuẩn Đề 07")
    delivered = artifacts(output, files)
    assert len(delivered) == 43
    assert len([a for a in delivered if a["name"].endswith(".csv")]) == 25
    manifest = json.loads((output / "data" / "download_manifest.json").read_text(encoding="utf-8"))
    assert len(manifest["files"]) == 42
    for entry in manifest["files"]:
        content = (output / entry["path"]).read_bytes()
        assert len(content) == entry["bytes"]
        assert hashlib.sha256(content).hexdigest() == entry["sha256"]
    assert {p.name for p in (output / "data").glob("*.csv")} == {
        name for directory, name in DOWNLOADS if directory == "data" and name.endswith(".csv")}
    controls = json.loads((output / "data" / "task2_controls.json").read_text(encoding="utf-8"))
    assert len(controls["quality_after"]) == 12
    assert all(row[key] == 0 for row in controls["quality_after"]
               for key in ("missing_count", "invalid_reference", "invalid_other"))
    assert "Tái kiểm tra từng trường" in (output / "reports" / "Task2_Data_Quality_Report.md").read_text(encoding="utf-8")


def test_failed_rerun_preserves_entire_handoff(completed_run, tmp_path):
    output = completed_run
    def snapshot():
        return {str(p.relative_to(output)): hashlib.sha256(p.read_bytes()).hexdigest()
                for folder in ("data", "reports", "charts", "logs")
                for p in (output / folder).iterdir() if p.is_file()}
    before = snapshot()
    with source_directory() as source:
        modified = tmp_path / "source"
        shutil.copytree(source, modified)
        (modified / "source_A.csv").write_text("record_id,record_date\nX1,2025-01-01\n", encoding="utf-8")
        with pytest.raises(ValueError, match="Gate 1"):
            pipeline(modified, output)
    assert snapshot() == before


@pytest.mark.parametrize("mean,median,rho,expected", [
    (100, 200, .5, ("Mean thấp hơn Median", "liên hệ thuận")),
    (200, 200, 0, ("Mean bằng Median", "chưa có liên hệ đơn điệu")),
    (0, 0, None, ("Mean bằng Median", "Không có hệ số hợp lệ")),
])
def test_report_handles_changed_relationships(completed_run, tmp_path, mean, median, rho, expected):
    """Reports must adapt to changed computed results and nullable KPI denominators."""
    import pandas as pd
    output = tmp_path / "changed-results"
    shutil.copytree(completed_run, output)
    data = output / "data"
    evidence = data / "eda_controls.json"
    eda = json.loads(evidence.read_text(encoding="utf-8"))
    eda["stats"].update(mean=str(mean), median=median)
    eda["correlation"]["rho"] = rho
    evidence.write_text(json.dumps(eda), encoding="utf-8")
    if mean == 0:
        kpi = pd.read_csv(data / "kpi_summary.csv", dtype=str, keep_default_na=False)
        for col in ("gross_margin", "aov", "target_attainment", "near_share", "revenue_target"):
            kpi[col] = ""
        kpi.to_csv(data / "kpi_summary.csv", index=False, encoding="utf-8-sig")
        near = pd.read_csv(data / "near_expiry_comparison.csv", dtype=str, keep_default_na=False)
        near["gross_margin"] = ""
        near.to_csv(data / "near_expiry_comparison.csv", index=False, encoding="utf-8-sig")
    report = build_executive(data, output)
    assert all(text in report for text in expected)
    assert "Dấu âm thể hiện" not in report
    assert "cao hơn Median **-" not in report
    if mean == 0:
        assert "NA" in report and "không diễn giải tỷ lệ độ lệch chuẩn" in report
    html = (output / "reports" / "FINAL_EXECUTIVE_REPORT.html").read_text(encoding="utf-8")
    assert all(text in html for text in expected)
