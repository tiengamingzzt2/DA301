"""Measure two complete runs and compare their deterministic output files."""
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

from agent_core.common import OUTPUTS, run_staged, write_json
from agent_core.pipeline import pipeline, source_directory


def benchmark(output):
    with source_directory() as source, TemporaryDirectory(prefix="da301-benchmark-") as tmp:
        run_output = Path(tmp) / "outputs"
        seconds = []
        snapshots = []
        for _ in range(2):
            start = perf_counter()
            pipeline(source, run_output)
            seconds.append(round(perf_counter() - start, 3))
            snapshots.append({path.name: hashlib.sha256(path.read_bytes()).hexdigest()
                              for path in (run_output / "data").glob("*.csv")})
        if snapshots[0] != snapshots[1]:
            raise ValueError("Benchmark: kết quả CSV thay đổi giữa hai lượt")
        stats = {"first_seconds": seconds[0], "second_seconds": seconds[1],
                 "same_csv_sha256": len(snapshots[0]), "passed": True}
        run_staged(output, "benchmark", lambda stage: write_json(stats, stage / "data" / "benchmark.json"))
        print(json.dumps(stats))


if __name__ == "__main__":
    benchmark(OUTPUTS)
