import sys
from pathlib import Path
import asyncio
import json as jsonlib
from typing import Any
from urllib.parse import urlencode, urlsplit

import httpx
import pytest
import fastapi.dependencies.utils
import fastapi.routing
import starlette.concurrency
from fastapi.testclient import TestClient

# Add repo root to PYTHONPATH so "import app" works
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


async def _asgi_request(
    app: Any,
    method: str,
    path: str,
    *,
    headers: dict[str, str] | None = None,
    body: bytes = b"",
    query_string: bytes = b"",
    timeout: float = 5.0,
) -> tuple[int, dict[str, str], bytes]:
    normalized_headers = {k.lower(): v for k, v in (headers or {}).items()}
    normalized_headers.setdefault("host", "testserver")
    encoded_headers = [
        (k.encode("latin-1"), v.encode("latin-1")) for k, v in normalized_headers.items()
    ]

    scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "scheme": "http",
        "method": method.upper(),
        "path": path,
        "raw_path": path.encode(),
        "query_string": query_string,
        "server": ("testserver", 80),
        "client": ("testclient", 123),
        "headers": encoded_headers,
    }

    first_receive = True
    status: int | None = None
    response_header_items: list[tuple[str, str]] = []
    response_body = bytearray()

    async def receive() -> dict[str, Any]:
        nonlocal first_receive
        if first_receive:
            first_receive = False
            return {"type": "http.request", "body": body, "more_body": False}
        return {"type": "http.disconnect"}

    async def send(message: dict[str, Any]) -> None:
        nonlocal status
        message_type = message.get("type")
        if message_type == "http.response.start":
            status = int(message["status"])
            for k, v in message.get("headers", []):
                response_header_items.append(
                    (k.decode("latin-1").lower(), v.decode("latin-1"))
                )
        elif message_type == "http.response.body":
            response_body.extend(message.get("body", b""))

    await asyncio.wait_for(app(scope, receive, send), timeout=timeout)
    if status is None:
        raise RuntimeError("ASGI app did not send http.response.start")

    merged_headers: dict[str, str] = {}
    for key, value in response_header_items:
        if key in merged_headers:
            merged_headers[key] = f"{merged_headers[key]}, {value}"
        else:
            merged_headers[key] = value

    return status, merged_headers, bytes(response_body)


def _patched_request(
    self: TestClient,
    method: str,
    url: httpx._types.URLTypes,
    *,
    content: httpx._types.RequestContent | None = None,
    data: Any = None,
    files: Any = None,
    json: Any = None,
    params: httpx._types.QueryParamTypes | None = None,
    headers: httpx._types.HeaderTypes | None = None,
    cookies: httpx._types.CookieTypes | None = None,
    auth: Any = httpx.USE_CLIENT_DEFAULT,
    follow_redirects: bool | None = None,
    timeout: httpx._types.TimeoutTypes | httpx._client.UseClientDefault = httpx.USE_CLIENT_DEFAULT,
    extensions: dict[str, Any] | None = None,
) -> httpx.Response:
    del files, cookies, auth, follow_redirects, timeout, extensions
    if data is not None and content is None:
        content = urlencode(data, doseq=True).encode("utf-8")
    if json is not None and content is None:
        content = jsonlib.dumps(json).encode("utf-8")

    parsed = urlsplit(str(url))
    path = parsed.path or "/"
    query_items: list[tuple[str, str]] = []
    if parsed.query:
        query_items.extend(httpx.QueryParams(parsed.query).multi_items())
    if params is not None:
        query_items.extend(httpx.QueryParams(params).multi_items())
    query_string = urlencode(query_items, doseq=True).encode("utf-8")

    header_dict = dict(httpx.Headers(headers))
    status, response_headers, response_body = asyncio.run(
        _asgi_request(
            self.app,
            method,
            path,
            headers=header_dict,
            body=content if isinstance(content, bytes) else (content or b""),
            query_string=query_string,
        )
    )

    return httpx.Response(
        status_code=status,
        headers=response_headers,
        content=response_body,
        request=httpx.Request(method=method.upper(), url=f"http://testserver{path}"),
    )


@pytest.fixture(autouse=True)
def _patch_testclient_request(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(TestClient, "request", _patched_request)
    # Sandbox threads can deadlock, so run sync callables inline during tests.
    async def _run_in_threadpool_inline(func: Any, *args: Any, **kwargs: Any) -> Any:
        return func(*args, **kwargs)

    monkeypatch.setattr(starlette.concurrency, "run_in_threadpool", _run_in_threadpool_inline)
    monkeypatch.setattr(fastapi.routing, "run_in_threadpool", _run_in_threadpool_inline)
    monkeypatch.setattr(fastapi.dependencies.utils, "run_in_threadpool", _run_in_threadpool_inline)
