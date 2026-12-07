"""Real checkpoint blocking, invalid decisions, cancellation and KPI edge cases."""
from concurrent.futures import ThreadPoolExecutor
from threading import Event

import pytest
from pydantic import ValidationError

from web_app.api.reviews import Decision, ReviewSession
from web_app.api.decision_support import Benchmark, comparisons


@pytest.mark.parametrize("choice", ["approve", "reject", "revise"])
def test_review_waits_and_requires_matching_stage(choice):
    session = ReviewSession(timeout=3)
    waiting = Event()
    emitted = []
    def emit(event):
        emitted.append(event)
        if event["kind"] == "review":
            waiting.set()
    with ThreadPoolExecutor() as pool:
        future = pool.submit(session.checkpoint, 1, {"evidence_sha256": {"data/clean.csv": "abc"}}, emit)
        assert waiting.wait(2) and not future.done()
        with pytest.raises(ValueError):
            session.submit(Decision(stage=2, reviewer="Reviewer", decision="approve"))
        with pytest.raises(ValueError):
            session.submit(Decision(stage=1, reviewer="Reviewer", decision="reject"))
        session.submit(Decision(stage=1, reviewer="Reviewer", decision=choice, note="Reason"))
        if choice == "approve":
            future.result(timeout=2)
        else:
            with pytest.raises(ValueError, match="người duyệt yêu cầu dừng"):
                future.result(timeout=2)
    with pytest.raises(ValueError):
        session.submit(Decision(stage=1, reviewer="Reviewer", decision="approve"))
    assert len(session.history) == 1 and session.history[0]["evidence_sha256"]["data/clean.csv"] == "abc"


def test_cancel_wakes_waiter():
    session = ReviewSession()
    waiting = Event()
    with ThreadPoolExecutor() as pool:
        future = pool.submit(session.checkpoint, 1, {"evidence_sha256": {}}, lambda _: waiting.set())
        assert waiting.wait(2)
        session.close()
        with pytest.raises(ValueError, match="ngắt kết nối"):
            future.result(timeout=2)


def test_review_expires():
    session = ReviewSession(timeout=.01)
    with pytest.raises(ValueError, match="chờ duyệt"):
        session.checkpoint(1, {"evidence_sha256": {}}, lambda _: None)


@pytest.mark.parametrize("patch", [{"current": "Q3-2025"}, {"current": "2025"},
    {"mode": "manual"}, {"directions": {}},
    {"mode": "manual", "values": {"revenue": "NaN"}}])
def test_invalid_config_rejected(patch):
    with pytest.raises(ValidationError):
        Benchmark(**patch)


def test_manual_baselines_zero_negative_and_ratio(tmp_path):
    (tmp_path / "kpi_summary.csv").write_text(
        "period,revenue,gross_profit,gross_margin,aov,target_attainment,near_share\n"
        "Q4-2025,100,-5,-0.05,10,,0.2\n", encoding="utf-8")
    config = Benchmark(mode="manual", values={"revenue": "0", "gross_profit": "-10", "gross_margin": "-0.1", "aov": "20", "target_attainment": "1", "near_share": "0.25"})
    result = {r["metric"]: r for r in comparisons(tmp_path, config)}
    assert result["revenue"]["relative_change"] is None
    assert result["gross_profit"]["relative_change"] is None and result["gross_profit"]["outcome"] == "Đạt"
    assert result["gross_margin"]["delta"] == "0.05"
    assert result["aov"]["outcome"] == "Chưa đạt"
    assert result["near_share"]["outcome"] == "Đạt"
    assert result["target_attainment"]["outcome"] == "NA"
