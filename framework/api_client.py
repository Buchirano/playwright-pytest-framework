"""A thin API client wrapper: auth handling, timing, and assertions
that produce failure messages a human can act on."""

from __future__ import annotations

import time

import httpx

from framework.config import settings


class ApiClient:
    def __init__(self, base_url: str | None = None) -> None:
        self._client = httpx.Client(base_url=base_url or settings.base_url,
                                    timeout=settings.api_timeout,
                                    trust_env=False)
        self._token: str | None = None
        self.last_elapsed_ms: float | None = None

    def login(self, username: str, password: str) -> httpx.Response:
        response = self.post("/api/login", json={"username": username, "password": password})
        if response.status_code == 200:
            self._token = response.json()["token"]
        return response

    def _request(self, method: str, path: str, **kwargs) -> httpx.Response:
        headers = kwargs.pop("headers", {})
        if self._token:
            headers.setdefault("Authorization", f"Bearer {self._token}")
        start = time.perf_counter()
        response = self._client.request(method, path, headers=headers, **kwargs)
        self.last_elapsed_ms = (time.perf_counter() - start) * 1000
        return response

    def get(self, path: str, **kwargs) -> httpx.Response:
        return self._request("GET", path, **kwargs)

    def post(self, path: str, **kwargs) -> httpx.Response:
        return self._request("POST", path, **kwargs)

    def close(self) -> None:
        self._client.close()
