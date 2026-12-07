"""Shared arithmetic, CSV contracts, report formatting and staged publication."""

import argparse
from contextlib import contextmanager
import json
import os
import shutil
import tempfile
import time
from decimal import Decimal, ROUND_HALF_UP, localcontext
from pathlib import Path

import pandas as pd

if os.name == "nt":
    import msvcrt
else:
    import fcntl

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "Du_lieu" / "De_07"
OUTPUTS = ROOT / "outputs"
ZERO = Decimal(0)
RATIO_QUANTUM = Decimal("0.000000000001")
LIMIT = (
    "Dữ liệu chỉ bao phủ giao dịch bán và sự kiện phản hồi chất lượng. Thiếu dữ liệu "
    "nhập kho, tồn đầu/cuối kỳ và biên bản hủy hàng. Tỷ lệ hủy hàng và vòng quay tồn kho "
    "nằm ngoài phạm vi phân tích."
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def recognized(status, quantity, price, cost, discount):
    if status != "COMPLETED":
        return ZERO, ZERO, ZERO
    revenue = (quantity * price * (1 - discount)).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
    direct_cost = quantity * cost
    return revenue, direct_cost, revenue - direct_cost


def ratio(numerator, denominator):
    if denominator is None or denominator == 0:
        return None
    with localcontext() as context:
        context.prec = 40
        return (Decimal(numerator) / Decimal(denominator)).quantize(
            RATIO_QUANTUM, rounding=ROUND_HALF_UP
        )


def read_csv(path):
    return pd.read_csv(path, encoding="utf-8-sig", dtype=str, keep_default_na=False)


def write_csv(frame, path):
    frame.to_csv(path, index=False, encoding="utf-8-sig", lineterminator="\n")


def transactions(path):
    frame = read_csv(path)
    for field in ("quantity", "shelf_days_remaining", "event_count"):
        if field in frame:
            frame[field] = frame[field].map(int)
    for field in ("unit_price", "unit_cost", "discount_rate", "revenue", "direct_cost", "gross_profit"):
        frame[field] = frame[field].map(Decimal)
    return frame


def summarize_transactions(frame):
    completed = frame["status"].eq("COMPLETED")
    return {
        "transaction_count": len(frame),
        "completed_count": int(completed.sum()),
        "near_completed_count": int((completed & frame["shelf_days_remaining"].le(3)).sum()),
        "revenue": sum(frame["revenue"], ZERO),
        "direct_cost": sum(frame["direct_cost"], ZERO),
        "gross_profit": sum(frame["gross_profit"], ZERO),
    }


def write_json(data, path):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2, default=str) + "\n", encoding="utf-8")


def number(value, digits=0):
    if value is None or pd.isna(value):
        return "NA"
    return f"{value:,.{digits}f}".translate(str.maketrans({",": ".", ".": ","}))


def pct(value, digits=2):
    return "NA" if value is None or pd.isna(value) else f"{number(value * 100, digits)}%"


def table(headers, rows):
    def render(cells):
        return "| " + " | ".join(str(cell).replace("|", "\\|").replace("\n", " ") for cell in cells) + " |"

    return "\n".join([render(headers), render(["---"] * len(headers)), *(render(row) for row in rows)])


def publish(stage, root):
    """Install checked files under the writer lock and restore backups on I/O error."""
    backups = stage / "previous"
    changed = []
    try:
        for kind in ("data", "charts", "reports", "logs"):
            for artifact in sorted((stage / kind).iterdir()):
                destination = root / kind / artifact.name
                destination.parent.mkdir(parents=True, exist_ok=True)
                old = backups / kind / artifact.name
                if destination.exists():
                    old.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(destination, old)
                os.replace(artifact, destination)
                changed.append((destination, old))
    except BaseException:
        for destination, old in reversed(changed):
            if old.exists():
                os.replace(old, destination)
            else:
                destination.unlink()
        raise


@contextmanager
def writer_lock(path):
    """Lock one byte on Windows and the file on POSIX for staged publication."""
    with path.open("a+b") as lock:
        if os.name == "nt":
            if path.stat().st_size == 0:
                lock.write(b"\0")
                lock.flush()
            while True:
                try:
                    lock.seek(0)
                    msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
                    break
                except OSError as error:
                    if error.errno not in (13, 36):
                        raise
                    time.sleep(.1)
        else:
            fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            yield
        finally:
            if os.name == "nt":
                lock.seek(0)
                msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(lock, fcntl.LOCK_UN)


def run_staged(output_root, name, build):
    output_root = Path(output_root).resolve()
    staging = output_root / "staging"
    staging.mkdir(parents=True, exist_ok=True)
    with writer_lock(staging / ".publish.lock"):
        stage = Path(tempfile.mkdtemp(prefix=f"{name}-", dir=staging))
        for kind in ("data", "charts", "reports", "logs"):
            (stage / kind).mkdir()
        try:
            result = build(stage)
            publish(stage, output_root)
        except Exception as error:
            (stage / "logs" / "failure.log").write_text(f"{type(error).__name__}: {error}\n", encoding="utf-8")
            print(f"STOP {name} | {error} | staging={stage}", flush=True)
            raise
        shutil.rmtree(stage)
        return result


def cli(description, source=False):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--output-dir", type=Path, default=OUTPUTS)
    if source:
        parser.add_argument("--data-dir", type=Path, default=SOURCE)
    return parser
