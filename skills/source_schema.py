"""Shared read-only schema checks for the four initialization commands."""

import argparse
import csv
import json
from pathlib import Path


SOURCE_DIR = Path(__file__).resolve().parents[1] / "Du_lieu" / "De_07"
HISTORICAL_FILES = ("source_A.csv", "source_B.csv")


def read_header(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        columns = next(csv.reader(handle, strict=True), [])
    if not columns or "" in columns or len(columns) != len(set(columns)):
        raise ValueError(f"{path.name}: tiêu đề CSV trống hoặc có cột trùng tên")
    return columns


def require_columns(filename, available, required):
    missing = sorted(set(required).difference(available))
    if missing:
        raise ValueError(f"{filename}: thiếu cột {', '.join(missing)}")


def check_source_schema(data_dir, sales_columns, table_columns):
    mapping_file = data_dir / "schema_mapping.json"
    mapping = json.loads(mapping_file.read_text(encoding="utf-8-sig"))
    for filename in HISTORICAL_FILES:
        header = read_header(data_dir / filename)
        renames = mapping[filename]
        require_columns(filename, header, renames)
        canonical = [renames.get(column, column) for column in header]
        if len(set(canonical)) != len(canonical):
            raise ValueError(f"{filename}: trùng tên cột sau ánh xạ")
        require_columns(filename, canonical, sales_columns)

    for filename, required in table_columns.items():
        require_columns(filename, read_header(data_dir / filename), required)


def run_check(description, sales_columns, table_columns):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--data-dir", type=Path, default=SOURCE_DIR)
    args = parser.parse_args()
    try:
        check_source_schema(args.data_dir, sales_columns, table_columns)
    except (OSError, ValueError, KeyError, csv.Error) as error:
        parser.exit(1, f"Lỗi kiểm tra lược đồ: {error}\n")
    print("Đã xác nhận lược đồ đầu vào.")
