"""Compressed transport must flush checkpoints without changing evidence or JSON."""
import asyncio
import json
import zlib

import pytest

from web_app.api.index import gzip_allowed, sse


@pytest.mark.parametrize("header,expected", [("", False), ("gzip, deflate, br", True),
    ("gzip;q=0", False), ("br, gzip;q=0.5", True), ("gzip; q=0.0", False), ("gzip;q=invalid", False)])
def test_encoding_negotiation(header, expected):
    assert gzip_allowed(header) is expected


@pytest.mark.parametrize("compress", [False, True])
def test_events_are_readable_before_connection_ends(compress):
    event = {"kind": "review", "stage": 1, "message": "Dữ liệu đã đạt; chờ người duyệt.",
             "evidence": "Dữ liệu kiểm thử truyền tải. " * 1000}
    async def collect():
        response = sse(lambda emit: emit(event), compress=compress)
        decoder = zlib.decompressobj(16 + zlib.MAX_WBITS) if compress else None
        pieces = []
        async for chunk in response.body_iterator:
            pieces.append(decoder.decompress(chunk) if decoder else chunk)
        return response, pieces
    response, pieces = asyncio.run(collect())
    assert pieces[0] == b": connected\n\n"
    data = b"".join(pieces).decode("utf-8")
    message = json.loads(next(line[6:] for line in data.splitlines() if line.startswith("data: ")))
    assert all(message[key] == value for key, value in event.items())
    assert response.headers.get("content-encoding") == ("gzip" if compress else None)
