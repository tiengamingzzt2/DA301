"""Server-enforced, bounded human checkpoints for a local analysis session."""
from datetime import datetime, timezone
from hashlib import sha256
from secrets import token_urlsafe
from threading import Condition, Lock
from time import monotonic

from pydantic import BaseModel, ConfigDict, Field
from typing import Literal


class Decision(BaseModel):
    model_config = ConfigDict(extra="forbid")
    stage: int = Field(ge=1, le=4)
    reviewer: str = Field(min_length=2, max_length=100)
    decision: Literal["approve", "reject", "revise"]
    note: str = Field(default="", max_length=2000)


class ReviewSession:
    def __init__(self, timeout=900):
        self.token = token_urlsafe(32)
        self.condition = Condition()
        self.pending = None
        self.answer = None
        self.closed = False
        self.timeout = timeout
        self.history = []

    def submit(self, answer):
        with self.condition:
            if self.closed or self.pending != answer.stage or self.answer is not None:
                raise ValueError("Điểm duyệt không còn chờ hoặc không đúng giai đoạn.")
            if not answer.reviewer.strip():
                raise ValueError("Hãy nhập tên người duyệt.")
            if answer.decision != "approve" and not answer.note.strip():
                raise ValueError("Hãy ghi lý do từ chối hoặc yêu cầu sửa.")
            self.answer = answer.model_dump()
            self.condition.notify_all()

    def checkpoint(self, stage, preview, emit):
        with self.condition:
            if self.closed:
                raise ValueError("Phiên đã hủy do ngắt kết nối.")
            self.pending = stage
            self.answer = None
            deadline = monotonic() + self.timeout
            emit({"kind": "review", "stage": stage, "technical_status": "PASS",
                  "timeout_seconds": self.timeout, "preview": preview})
            while self.answer is None and not self.closed:
                remaining = deadline - monotonic()
                if remaining <= 0:
                    self.closed = True
                    raise ValueError("Hết 15 phút chờ duyệt. Chọn lại cấu hình và chạy lại.")
                self.condition.wait(min(remaining, 1))
            if self.closed:
                raise ValueError("Phiên đã hủy do ngắt kết nối.")
            record = {**self.answer, "reviewer": self.answer["reviewer"].strip(),
                      "at_utc": datetime.now(timezone.utc).isoformat(),
                      "technical_status": "PASS", "evidence_sha256": preview["evidence_sha256"]}
            self.history.append(record)
            self.pending = None
            emit({"kind": "reviewed", **record})
            if record["decision"] != "approve":
                raise ValueError(f"Giai đoạn {stage}: người duyệt yêu cầu dừng ({record['decision']}). {record['note']}")

    def close(self):
        with self.condition:
            self.closed = True
            self.condition.notify_all()


sessions = {}
registry_lock = Lock()


def evidence_hashes(root):
    return {str(p.relative_to(root)).replace("\\", "/"): sha256(p.read_bytes()).hexdigest()
            for folder in ("data", "charts", "reports") for p in sorted((root / folder).glob("*")) if p.is_file()}
