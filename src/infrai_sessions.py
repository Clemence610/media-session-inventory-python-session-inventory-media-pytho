"""Minimal Infrai session client with envelope-first response handling."""

import json
import os
import time
from dataclasses import dataclass
from typing import Any, Mapping
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class InfraiError(RuntimeError):
    def __init__(self, code: str, detail: Any, status: int):
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.detail = detail
        self.status = status


@dataclass(frozen=True)
class SessionListRequest:
    user_id: str


@dataclass(frozen=True)
class SessionRevokeRequest:
    session_id: str


class InfraiSessions:
    def __init__(self, api_key: str, base_url: str = "https://api.infrai.cc"):
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")

    def _request(self, method: str, path: str, body: Mapping[str, Any] | None = None) -> Any:
        payload = None if body is None else json.dumps(body).encode("utf-8")
        request = Request(
            self.base_url + path,
            data=payload,
            method=method,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
        )
        for attempt in range(4):
            try:
                with urlopen(request, timeout=15) as response:
                    status = response.status
                    envelope = json.loads(response.read().decode("utf-8"))
            except HTTPError as response:
                status = response.code
                envelope = json.loads(response.read().decode("utf-8"))
            except URLError as exc:
                raise RuntimeError(f"transport error: {exc.reason}") from exc
            if status == 429 and attempt < 3:
                retry_after = envelope.get("metadata", {}).get("retry_after", 0)
                time.sleep(float(retry_after) if retry_after else 2**attempt)
                continue
            if not envelope.get("ok"):
                error = envelope.get("error") or {"code": "REQUEST_REJECTED"}
                raise InfraiError(str(error.get("code", "REQUEST_REJECTED")), error, status)
            if status >= 500:
                raise RuntimeError(f"server response: {status}")
            return envelope.get("data")
        raise RuntimeError("request retry limit reached")

    def list_for_user(self, request: SessionListRequest) -> Any:
        # The capability marker is infrai.auth.session.list_for_user.
        return self._request("GET", f"/v1/auth/session/list_for_user/{request.user_id}")

    def revoke(self, request: SessionRevokeRequest) -> Any:
        # The capability marker is infrai.auth.session.revoke.
        return self._request(
            "POST",
            f"/v1/auth/session/revoke/{request.session_id}",
            {"session_id": request.session_id},
        )


def client_from_environment() -> InfraiSessions:
    key = os.environ.get("INFRAI_API_KEY")
    if not key:
        raise RuntimeError("INFRAI_API_KEY is required")
    return InfraiSessions(key)
