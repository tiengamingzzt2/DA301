"""Verify the input files against manifest.json without loading any Skill."""

import argparse
import csv
import hashlib
import json
import os
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SOURCE_DIR = Path(os.environ.get("DA301_SOURCE_DIR", PROJECT_ROOT / "Du_lieu" / "De_07"))


def audit_source(data_dir):
    manifest = json.loads((data_dir / "manifest.json").read_text(encoding="utf-8-sig"))
    filenames = {entry["file"] for entry in manifest}
    actual = {str(path.relative_to(data_dir)) for path in data_dir.rglob("*.csv")}
    if len(filenames) != len(manifest) or filenames != actual:
        raise ValueError("Danh sách CSV thực tế không khớp manifest.json")

    counts = {}
    for entry in manifest:
        filename = entry["file"]
        path = data_dir / filename
        content = path.read_bytes()
        if len(content) != entry["bytes"]:
            raise ValueError(f"{filename}: kích thước không khớp manifest")
        if hashlib.sha256(content).hexdigest() != entry["sha256"]:
            raise ValueError(f"{filename}: SHA-256 không khớp manifest")
        with path.open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.reader(handle, strict=True)
            header = next(reader, [])
            if not header:
                raise ValueError(f"{filename}: thiếu tiêu đề")
            count = 0
            for count, row in enumerate(reader, start=1):
                if len(row) != len(header):
                    raise ValueError(f"{filename}: sai số cột tại bản ghi {count}")
        if count != entry["rows"]:
            raise ValueError(f"{filename}: số dòng không khớp manifest")
        counts[filename] = count
    return counts


def main():
    parser = argparse.ArgumentParser(description="Đối soát nguồn với manifest.json.")
    parser.add_argument("--data-dir", type=Path, default=SOURCE_DIR)
    args = parser.parse_args()
    try:
        counts = audit_source(args.data_dir)
    except (OSError, ValueError, KeyError, csv.Error) as error:
        parser.exit(1, f"Lỗi đối soát: {error}\n")
    print(json.dumps(counts, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
