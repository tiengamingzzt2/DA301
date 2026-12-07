import hashlib
import json
import subprocess
import sys

import pytest

from agent_core.pipeline import source_directory
from verify_source import PROJECT_ROOT, audit_source


@pytest.fixture(scope="module")
def input_dir():
    with source_directory() as root:
        yield root


def test_source_manifest_and_coverage(input_dir):
    counts = audit_source(input_dir)
    assert len(counts) == 9
    assert counts["source_A.csv"] + counts["source_B.csv"] == 48_480
    assert counts["replay_batch.csv"] == 1_050


def test_rejects_changed_input_at_same_size(tmp_path):
    content = b"record_id\nR001\n"
    row_file = tmp_path / "source_A.csv"
    row_file.write_bytes(content)
    manifest = [{
        "file": row_file.name,
        "rows": 1,
        "bytes": len(content),
        "sha256": hashlib.sha256(content).hexdigest(),
    }]
    (tmp_path / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    assert audit_source(tmp_path) == {row_file.name: 1}
    row_file.write_bytes(b"record_id\nR002\n")
    with pytest.raises(ValueError, match="SHA-256"):
        audit_source(tmp_path)


@pytest.mark.parametrize("skill", (
    "01_data_prep", "02_eda", "03_kpi_engine", "04_diagnostic_engine",
))
def test_skill_schema_check(skill, input_dir):
    subprocess.run(
        [sys.executable, "-B", "-m", f"skills.{skill}", "--data-dir", str(input_dir)],
        cwd=PROJECT_ROOT,
        check=True,
    )


def test_skill_exits_when_mapped_column_is_missing(tmp_path, input_dir):
    mapping = (input_dir / "schema_mapping.json").read_bytes()
    (tmp_path / "schema_mapping.json").write_bytes(mapping)
    (tmp_path / "source_A.csv").write_text("record_id\n", encoding="utf-8")
    result = subprocess.run(
        [sys.executable, "-B", "-m", "skills.01_data_prep", "--data-dir", str(tmp_path)],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 1
    assert "source_A.csv" in result.stderr
    assert "shelf_days_remaining" in result.stderr
