"""FastAPI entry point shared by local Uvicorn, Render and the Vercel Python runtime."""

import asyncio
import csv
import json
import logging
import os
import sys
import zlib
from pathlib import Path
from threading import Lock
from time import perf_counter
from typing import Annotated, Literal

# Vercel may load this file from the function directory rather than the repository root.
repo = str(Path(__file__).resolve().parents[2])
if repo not in sys.path:
    sys.path.insert(0, repo)

from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles

from web_app.api.runs import (
    MAX_CSV_BYTES, PACKAGED_SOURCE, run_analysis, run_missing_check, run_replay_check,
)
from web_app.api.decision_support import Benchmark
from web_app.api.reviews import Decision, ReviewSession, sessions, registry_lock

app = FastAPI(title="Tươi Mỗi Ngày · DA301 API", docs_url="/api/docs",
              openapi_url="/api/openapi.json", redoc_url=None, swagger_ui_oauth2_redirect_url=None)
origins = os.environ.get("DA301_ALLOWED_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip().rstrip("/") for origin in origins.split(",") if origin.strip()],
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)
worker_slot = Lock()
logger = logging.getLogger("da301.web")
Mode = Literal["standard", "replace-a", "replace-b", "replay"]


def gzip_allowed(value):
    for item in value.lower().split(","):
        name, *options = item.strip().split(";")
        if name != "gzip":
            continue
        try:
            quality = next((float(p.strip()[2:]) for p in options if p.strip().startswith("q=")), 1)
        except ValueError:
            return False
        return quality > 0
    return False


def sse(work, review=None, *, compress=False):
    async def stream():
        loop = asyncio.get_running_loop()
        messages = asyncio.Queue()
        start = perf_counter()

        def emit(event):
            if event is not None:
                event = {"elapsed_seconds": round(perf_counter() - start, 3), **event}
                if "message" in event:
                    event["message"] = event["message"].split("\n", 1)[0][:600]
            if not loop.is_closed():
                loop.call_soon_threadsafe(messages.put_nowait, event)

        def execute():
            if not worker_slot.acquire(blocking=False):
                emit({"kind": "error", "message": "Agent đang xử lý một lượt khác. Hãy thử lại sau khi lượt đó kết thúc."})
                emit(None)
                if review:
                    review.close()
                    with registry_lock:
                        sessions.pop(review.token, None)
                return
            try:
                work(emit)
            except (ValueError, UnicodeError, csv.Error) as error:
                emit({"kind": "error", "message": str(error)})
            except Exception:
                logger.exception("Lỗi xử lý Web Agent")
                emit({"kind": "error", "message": "Lượt chạy gặp lỗi hệ thống. Xem nhật ký backend để kiểm tra."})
            finally:
                worker_slot.release()
                if review:
                    review.close()
                    with registry_lock:
                        sessions.pop(review.token, None)
                emit(None)

        loop.run_in_executor(None, execute)
        yield b": connected\n\n"
        try:
            while True:
                try:
                    event = await asyncio.wait_for(messages.get(), timeout=4.0)
                except asyncio.TimeoutError:
                    yield b": keep-alive\n\n"
                    continue
                if event is None:
                    return
                payload = json.dumps(event, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
                yield f"data: {payload}\n\n".encode("utf-8")
        finally:
            if review:
                review.close()

    async def encoded():
        source = stream()
        encoder = zlib.compressobj(wbits=16 + zlib.MAX_WBITS) if compress else None
        try:
            async for chunk in source:
                # Flush every event so human checkpoints arrive while the connection stays open.
                yield encoder.compress(chunk) + encoder.flush(zlib.Z_SYNC_FLUSH) if encoder else chunk
            if encoder:
                yield encoder.flush(zlib.Z_FINISH)
        finally:
            await source.aclose()
            if review:
                review.close()

    headers = {"Cache-Control": "no-cache, no-transform", "X-Accel-Buffering": "no", "Vary": "Accept-Encoding"}
    if compress:
        headers["Content-Encoding"] = "gzip"
    return StreamingResponse(encoded(), media_type="text/event-stream", headers=headers)


@app.get("/api/health")
def health():
    if not PACKAGED_SOURCE.is_file():
        raise HTTPException(503, "Thiếu bộ nguồn đóng gói")
    return {"status": "ok", "dataset": "De_07"}


@app.get("/api/datasets")
def datasets():
    return {"datasets": [{"id": "De_07", "label": "Bộ chuẩn Đề 07", "history_rows": 48480, "year": 2025}],
            "upload_max_bytes": MAX_CSV_BYTES, "modes": ["replace-a", "replace-b", "replay"]}


@app.post("/api/run")
async def run(
    request: Request,
    mode: Annotated[Mode, Form()] = "standard",
    benchmark: Annotated[str, Form()] = "{}",
    file: Annotated[UploadFile | None, File()] = None,
):
    if int(request.headers.get("content-length", "0")) > MAX_CSV_BYTES + 16_384:
        raise HTTPException(413, "Dung lượng tải lên vượt 4,2 MB")
    if (mode == "standard") != (file is None):
        if file is not None:
            await file.close()
        raise HTTPException(422, "Chọn bộ chuẩn hoặc đúng một CSV cho chế độ tải lên")
    contents, label = None, "Bộ chuẩn Đề 07"
    if file is not None:
        try:
            label = Path(file.filename or "upload").name
            if not label.lower().endswith(".csv"):
                raise HTTPException(415, "Hãy chọn tệp có đuôi .csv")
            contents = await file.read(MAX_CSV_BYTES + 1)
            if len(contents) > MAX_CSV_BYTES:
                raise HTTPException(413, "Tệp CSV vượt 4,2 MB")
            if not contents:
                raise HTTPException(422, "Tệp CSV rỗng")
        finally:
            await file.close()
    try:
        config = Benchmark.model_validate_json(benchmark)
    except ValueError as error:
        raise HTTPException(422, str(error))
    review = ReviewSession()
    with registry_lock:
        sessions[review.token] = review
    return sse(lambda emit: run_analysis(mode, contents, label, emit, review, config), review,
               compress=gzip_allowed(request.headers.get("accept-encoding", "")))


@app.post("/api/reviews/{token}")
def decide(token: str, answer: Decision):
    with registry_lock:
        review = sessions.get(token)
    if review is None:
        raise HTTPException(404, "Phiên không tồn tại hoặc đã kết thúc.")
    try:
        review.submit(answer)
    except ValueError as error:
        raise HTTPException(409, str(error))
    return {"accepted": True, "stage": answer.stage}


@app.post("/api/checks/replay")
def check_replay(request: Request):
    return sse(run_replay_check, compress=gzip_allowed(request.headers.get("accept-encoding", "")))


@app.post("/api/checks/missing-column")
def check_missing_column(request: Request):
    return sse(run_missing_check, compress=gzip_allowed(request.headers.get("accept-encoding", "")))


# Register after API routes: public assets never replace analysis or review endpoints.
static_directory = os.environ.get("DA301_STATIC_DIR")
if static_directory:
    app.mount("/", StaticFiles(directory=static_directory, html=True), name="web")
