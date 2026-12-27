"""Shared fixtures: boot the demo app once per session, hand out API
clients and browser pages that are already wired to it."""

from __future__ import annotations

import socket
import threading
import time
from http.server import ThreadingHTTPServer

import httpx
import pytest

from demo_app.server import Handler
from framework.api_client import ApiClient
from framework.config import settings


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture(scope="session")
def base_url() -> str:
    port = _free_port()
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    url = f"http://127.0.0.1:{port}"
    for _ in range(50):
        try:
            with httpx.Client(trust_env=False, timeout=1) as probe:
                if probe.get(url + "/").status_code == 200:
                    break
        except httpx.HTTPError:
            time.sleep(0.1)
    yield url
    server.shutdown()


@pytest.fixture()
def api(base_url) -> ApiClient:
    client = ApiClient(base_url=base_url)
    yield client
    client.close()


@pytest.fixture()
def admin_api(api) -> ApiClient:
    response = api.login("ada", "correct horse")
    assert response.status_code == 200
    return api


@pytest.fixture()
def browser_page(base_url):
    from playwright.sync_api import sync_playwright

    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=settings.headless)
        page = browser.new_page()
        yield page
        browser.close()
