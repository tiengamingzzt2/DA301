"""Exercise the running Web Agent through HTTP using the bundled fictional dataset."""

import argparse
import base64
import csv
import gzip
import hashlib
import io
import json
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from zipfile import ZipFile

WEB = Path(__file__).resolve().parents[1]


def fetch(base, path, *, data=None, headers=None, expected=200):
    try:
        response = urlopen(Request(base + path, data=data, headers=headers or {}), timeout=90)
    except HTTPError as error:
        response = error
    with response:
        assert response.status == expected, (path, response.status, response.read(500))
        return response.read(), response.headers


def multipart(mode, filename=None, content=None, benchmark=None):
    boundary = "DA301SmokeTestBoundary"
    body = f'--{boundary}\r\nContent-Disposition: form-data; name="mode"\r\n\r\n{mode}\r\n'.encode()
    if benchmark is not None:
        body += f'--{boundary}\r\nContent-Disposition: form-data; name="benchmark"\r\n\r\n{json.dumps(benchmark)}\r\n'.encode()
    if filename is not None:
        body += (f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{filename}"\r\n'
                 'Content-Type: text/csv\r\n\r\n').encode() + content + b"\r\n"
    return body + f"--{boundary}--\r\n".encode(), {"Content-Type": f"multipart/form-data; boundary={boundary}"}


def stream(base, path, data=b"", headers=None):
    chunks = []
    token = None
    with urlopen(Request(base + path, data=data, headers=headers or {}), timeout=90) as response:
        response_headers = response.headers
        for line in response:
            chunks.append(line)
            if not line.startswith(b"data: "):
                continue
            event = json.loads(line[6:])
            if event["kind"] == "session":
                token = event["token"]
            if event["kind"] == "review":
                assert event["technical_status"] == "PASS" and token
                answer = json.dumps({"stage": event["stage"], "reviewer": "HTTP kiểm thử tự động", "decision": "approve", "note": "Kiểm thử giao thức, không thay thế duyệt chuyên môn."}).encode()
                if event["stage"] == 1:
                    wrong = json.dumps({"stage": 2, "reviewer": "HTTP test", "decision": "approve"}).encode()
                    fetch(base, f"/api/reviews/{token}", data=wrong, headers={"Content-Type": "application/json"}, expected=409)
                fetch(base, f"/api/reviews/{token}", data=answer, headers={"Content-Type": "application/json"})
    raw, response = b"".join(chunks), response_headers
    assert response["Content-Type"].startswith("text/event-stream")
    assert len(raw) < 16_500_000, len(raw)
    events = [json.loads(line[6:]) for line in raw.decode().splitlines() if line.startswith("data: ")]
    assert events and events[-1]["kind"] in ("result", "check", "error")
    return events, len(raw)


def rows(data):
    return list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"), newline="")))


def csv_bytes(records):
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=list(records[0]))
    writer.writeheader()
    writer.writerows(records)
    return output.getvalue().encode("utf-8-sig")


def verify_full(events):
    assert [event["skill"] for event in events if event["kind"] == "skill" and event["status"] == "RUNNING"] == [1, 2, 3, 4]
    assert [event["skill"] for event in events if event["kind"] == "skill" and event["status"] == "PASS"] == [1, 2, 3, 4]
    assert [event["gate"] for event in events if event["kind"] == "gate" and event["status"] == "PASS"] == [1, 2, 3, 4]
    result = events[-1]
    assert result["kind"] == "result", result
    assert [r["stage"] for r in result["reviews"]] == [1, 2, 3, 4]
    assert len(result["support"]["comparisons"]) == 6 and len(result["support"]["insights"]) >= 6
    quality = result["quality"]
    assert quality["raw"] == quality["clean"] + quality["quarantine"] + quality["duplicates"] == 48480
    assert quality["clean"] == quality["enriched"] and Decimal(quality["join_delta"]) == 0
    assert len(quality["quality_after"]) == 12
    assert all(row[key] == 0 for row in quality["quality_after"] for key in ("missing_count", "invalid_reference", "invalid_other"))
    assert result["tables"]["quarters"] and result["eda"]["correlation"]["N_valid"]
    assert sum(point["count"] for point in result["eda"]["web_histogram"]) == result["eda"]["stats"]["n"]
    files = {}
    for event in events:
        if event["kind"] != "artifact":
            continue
        data = gzip.decompress(base64.b64decode(event["gzip_base64"]))
        assert len(data) == event["bytes"]
        files[event["name"]] = data
    assert {"clean.csv", "quarantine.csv", "duplicates.csv", "kpi_summary.csv",
            "Task4_KPI_and_Diagnostic_Report.md", "execution_log.json",
            "01_revenue_distribution.png", "06_near_expiry_comparison.png"} <= files.keys()
    assert len(rows(files["clean.csv"])) == quality["clean"]
    assert files["01_revenue_distribution.png"].startswith(b"\x89PNG")
    audit = json.loads(files["independent_kpi_audit.json"])
    assert len(audit["checks"]) == 18 and all(x["pass"] for x in audit["checks"])
    required_tables = {"clean", "quarantine", "duplicates", "enriched_transactions", "monthly_unit_vs_target",
                       "events_agg", "quality_before", "valid_outliers", "eda_summary_stats", "eda_correlation",
                       "eda_monthly_trend", "eda_group_comparison", "eda_shelf_day_profile", "eda_outlier_examples",
                       "eda_hypotheses", "kpi_summary", "kpi_monthly_unit", "quarter_comparison",
                       "gp_variance_by_category", "gp_variance_by_store_region", "gp_variance_by_channel",
                       "near_expiry_comparison", "near_expiry_product_mix", "hypothesis_tests", "action_baselines"}
    assert {name + ".csv" for name in required_tables} <= files.keys()
    report = files["FINAL_EXECUTIVE_REPORT.md"].decode("utf-8")
    html = files["FINAL_EXECUTIVE_REPORT.html"].decode("utf-8")
    import re
    visible_html = re.sub(r'data:image/png;base64,[A-Za-z0-9+/=]+', '', html)
    assert all(name in report and name in html for name in (
        "Nguyễn Bắc Việt Tiến", "Đỗ Duy Trường", "Cung Gia Khánh"))
    assert all(stale not in report + visible_html for stale in ("DuyTruong Insight", "Bước 6", "TV4", "Điền tên"))
    assert "data:image/png;base64," in html
    assert "Tiêu chí đề xuất" in report and "0,5 điểm %" in report
    manifest = json.loads(files["download_manifest.json"])
    assert manifest["run_id"] == result["run_id"] and manifest["mode"] == result["mode"]
    assert len(manifest["files"]) == len(files) - 1
    assert len(files) == (49 if result["mode"] == "replay" else 47)
    assert len([name for name in files if name.endswith(".csv")]) == (27 if result["mode"] == "replay" else 26)
    final_preview = next(e["preview"] for e in events if e["kind"] == "review" and e["stage"] == 4)
    for path, digest in final_preview["evidence_sha256"].items():
        if path == "data/human_review.json":
            continue  # The fourth decision is added after viewing the business evidence.
        assert hashlib.sha256(files[path.split("/", 1)[1]]).hexdigest() == digest, path
    assert "DECISION_SUPPORT_REPORT.md" in final_preview["report"]
    if result["mode"] == "replay":
        assert final_preview["replay"]["same_keys"]
    for entry in manifest["files"]:
        payload = files[entry["path"].split("/", 1)[1]]
        assert len(payload) == entry["bytes"]
        assert hashlib.sha256(payload).hexdigest() == entry["sha256"]
    # Reports must keep working after a real download and extraction.
    import posixpath
    available = {item["path"] for item in manifest["files"]} | {"data/download_manifest.json"}
    for name in ("Task2_Data_Quality_Report.md", "Task3_EDA_Report.md", "Task4_KPI_and_Diagnostic_Report.md", "FINAL_EXECUTIVE_REPORT.md"):
        for target in re.findall(r"\]\(([^)]+)\)", files[name].decode("utf-8")):
            if target.startswith("../"):
                assert posixpath.normpath("reports/" + target) in available, (name, target)
    return result, files


def adjusted_history(original, comparison, baseline):
    comparison_keys = {row["src_record_id"].strip().upper() for row in rows(comparison)}
    candidate = next(row for row in rows(baseline)
                     if row["source_file"] == "source_A.csv" and row["status"] == "COMPLETED"
                     and row["record_id"] not in comparison_keys and Decimal(row["discount_rate"]) < 1)
    csv_rows = rows(original)
    changed = csv_rows[int(candidate["source_row_number"]) - 1]
    price = Decimal(candidate["unit_price"]) + 100
    changed["unit_price"] = str(price)
    revenue = (Decimal(candidate["quantity"]) * price * (1 - Decimal(candidate["discount_rate"]))).quantize(
        Decimal("1"), rounding=ROUND_HALF_UP)
    return csv_bytes(csv_rows), revenue - Decimal(candidate["revenue"])


def smoke(base):
    health, _ = fetch(base, "/api/health")
    assert json.loads(health)["status"] == "ok"
    datasets, headers = fetch(base, "/api/datasets", headers={"Origin": "http://localhost:3000"})
    assert headers["Access-Control-Allow-Origin"] == "http://localhost:3000"
    assert json.loads(datasets)["datasets"][0]["history_rows"] == 48480
    spec, _ = fetch(base, "/api/openapi.json")
    docs, _ = fetch(base, "/api/docs")
    assert "/api/checks/missing-column" in json.loads(spec)["paths"] and b"Swagger UI" in docs
    print("PASS GET health, datasets, OpenAPI, Swagger UI and allowed CORS origin", flush=True)

    events, size = stream(base, "/api/run", *multipart("standard"))
    standard, files = verify_full(events)
    print(f"PASS standard 4 skills / 4 gates / {len(files)} artifacts / {size:,} SSE bytes", flush=True)

    with ZipFile(WEB / "assets" / "de07.zip") as bundle:
        upload, delta = adjusted_history(bundle.read("source_A.csv"), bundle.read("source_B.csv"), files["clean.csv"])
        replay_rows = rows(bundle.read("replay_batch.csv"))
        changed_row = next(row for row in replay_rows if row["record_date"].startswith("2026-01")
                           and row["status"].strip().upper() == "COMPLETED")
        changed_price = Decimal(changed_row["unit_price"].strip().replace(",", "")) + 100
        changed_row["unit_price"] = str(changed_price)
        replay_file = csv_bytes(replay_rows)

    events, _ = stream(base, "/api/run", *multipart("replace-a", "source_A.csv", upload))
    changed, changed_files = verify_full(events)
    assert changed["run_id"] != standard["run_id"]
    assert Decimal(changed["quality"]["revenue_before"]) - Decimal(standard["quality"]["revenue_before"]) == delta != 0
    changed_revenue = f"{int(Decimal(changed['quality']['revenue_before'])):,}".replace(",", ".")
    assert changed_revenue in changed_files["FINAL_EXECUTIVE_REPORT.md"].decode("utf-8")
    assert changed_revenue in changed_files["FINAL_EXECUTIVE_REPORT.html"].decode("utf-8")
    assert changed_files["FINAL_EXECUTIVE_REPORT.md"] != files["FINAL_EXECUTIVE_REPORT.md"]
    print(f"PASS historical CSV upload changed calculated revenue by {delta} VND", flush=True)

    events, size = stream(base, "/api/run", *multipart("replay", "replay_batch.csv", replay_file))
    replay, files = verify_full(events)
    assert replay["tables"]["kpi"] == standard["tables"]["kpi"]
    assert replay["replay"]["first"]["after"] == replay["replay"]["second"]["after"] == 46120
    added = rows(files["replay_added_transactions.csv"])
    assert len(added) == 1000
    actual = next(row for row in added if row["record_id"] == changed_row["record_id"].strip().upper())
    assert Decimal(actual["unit_price"]) == changed_price
    print(f"PASS uploaded replay isolated / 1,000 additions / {size:,} SSE bytes", flush=True)

    events, _ = stream(base, "/api/run", *multipart("replace-a", "test.csv", b"record_id,record_date\nX1,2025-01-01\n"))
    assert events[-1]["kind"] == "error" and "unit_price" in events[-1]["message"]
    assert any(event.get("gate") == 1 and event["status"] == "STOP" for event in events)
    assert not any(event["kind"] in ("result", "artifact") for event in events)
    print("PASS missing-column CSV upload stopped at Gate 1 without results", flush=True)

    replay, _ = stream(base, "/api/checks/replay")
    assert replay[-1]["status"] == "PASS" and replay[-1]["same_keys"]
    assert replay[-1]["first"]["unique"] == replay[-1]["second"]["unique"] == 46120
    missing, _ = stream(base, "/api/checks/missing-column")
    assert missing[-1]["status"] == "PASS" and missing[-1]["same_hashes"] and missing[-1]["unchanged_files"] == 9
    print("PASS live replay and missing-column rollback checks (9 identical hashes)", flush=True)

    body, headers = multipart("replace-a", "wrong.txt", b"record_id\nX\n")
    fetch(base, "/api/run", data=body, headers=headers, expected=415)
    body, headers = multipart("replace-a")
    fetch(base, "/api/run", data=body, headers=headers, expected=422)
    body, headers = multipart("replace-a", "oversize.csv", b"x" * 4_200_001)
    fetch(base, "/api/run", data=body, headers=headers, expected=413)
    print("PASS file type, missing file, and size validation", flush=True)
    body, headers = multipart("standard", benchmark={"current": "2025"})
    fetch(base, "/api/run", data=body, headers=headers, expected=422)
    body, headers = multipart("standard", benchmark={"mode": "manual", "values": {}})
    fetch(base, "/api/run", data=body, headers=headers, expected=422)
    fetch(base, "/api/reviews/expired-token", data=json.dumps({"stage": 1, "reviewer": "Test", "decision": "approve"}).encode(), headers={"Content-Type": "application/json"}, expected=404)
    print("PASS invalid benchmark and unavailable review rejected; final report bytes match approved preview", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:8000")
    smoke(parser.parse_args().url.rstrip("/"))
