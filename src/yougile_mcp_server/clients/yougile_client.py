"""Low-level HTTP client for the YouGile API."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import httpx

from yougile_mcp_server.config import Settings
from yougile_mcp_server.errors import (
    AuthenticationError,
    ConflictError,
    NotFoundError,
    YouGileApiError,
)


class YouGileClient:
    """Thin wrapper over YouGile HTTP API."""

    def __init__(self, settings: Settings, *, transport: httpx.BaseTransport | None = None) -> None:
        self._settings = settings
        self._client = httpx.Client(
            base_url=settings.yougile_base_url.rstrip("/"),
            headers={
                "Accept": "application/json",
                "Authorization": f"Bearer {settings.yougile_api_key}",
            },
            timeout=settings.yougile_timeout_seconds,
            transport=transport,
        )

    def close(self) -> None:
        """Close the underlying HTTP client."""

        self._client.close()

    def list_projects(self) -> list[dict[str, Any]]:
        """Return projects visible to the API token."""

        payload = self._request("GET", "/projects")
        return self._extract_list(payload, ("content", "items", "projects", "data"))

    def list_boards(self, project_id: str) -> list[dict[str, Any]]:
        """Return boards for a specific project."""

        payload = self._request(
            "GET",
            "/boards",
            params={"projectId": project_id},
        )
        return self._extract_list(payload, ("content", "items", "boards", "data"))

    def list_columns(self, board_id: str) -> list[dict[str, Any]]:
        """Return columns for a specific board."""

        payload = self._request(
            "GET",
            "/columns",
            params={"boardId": board_id},
        )
        return self._extract_list(payload, ("content", "items", "columns", "data"))

    def list_tasks(self, board_id: str, column_id: str, limit: int = 50) -> list[dict[str, Any]]:
        """Return tasks for a specific board column."""

        payload = self._request(
            "GET",
            "/task-list",
            params={
                "columnId": column_id,
                "limit": limit,
            },
        )
        return self._extract_list(payload, ("content", "items", "tasks", "data"))

    def create_task(
        self,
        board_id: str,
        column_id: str,
        title: str,
        description: str | None = None,
    ) -> dict[str, Any]:
        """Create a task in a specific board column."""

        payload = self._request(
            "POST",
            "/tasks",
            json={
                "columnId": column_id,
                "title": title,
                "description": description,
            },
        )
        return self._extract_item(payload, ("task", "data", "item"))

    def get_task(self, task_id: str) -> dict[str, Any]:
        """Return a single task by id."""

        payload = self._request("GET", f"/tasks/{task_id}")
        return self._extract_item(payload, ("task", "data", "item"))

    def move_task(self, task_id: str, column_id: str) -> dict[str, Any]:
        """Move a task to another column."""

        payload = self._request(
            "PUT",
            f"/tasks/{task_id}",
            json={"columnId": column_id},
        )
        return self._extract_item(payload, ("task", "data", "item"))

    def start_task_timer(self, task_id: str) -> dict[str, Any]:
        """Start time tracking for a task."""

        payload = self._request(
            "PUT",
            f"/tasks/{task_id}",
            json={"stopwatch": {"running": True}},
        )
        return self._extract_item(payload, ("task", "data", "item"))

    def stop_task_timer(self, task_id: str) -> dict[str, Any]:
        """Stop time tracking for a task."""

        payload = self._request(
            "PUT",
            f"/tasks/{task_id}",
            json={"stopwatch": {"running": False}},
        )
        return self._extract_item(payload, ("task", "data", "item"))

    def add_task_comment(self, task_id: str, text: str) -> dict[str, Any]:
        """Add a comment to a task."""

        payload = self._request(
            "POST",
            f"/tasks/{task_id}/comments",
            json={"text": text},
        )
        return self._extract_item(payload, ("comment", "data", "item"))

    def _request(
        self,
        method: str,
        path: str,
        *,
        params: Mapping[str, Any] | None = None,
        json: Mapping[str, Any] | None = None,
    ) -> Any:
        """Execute an HTTP request and map common API failures."""

        response = self._client.request(method, path, params=params, json=json)

        if response.status_code == 401:
            raise AuthenticationError("YouGile API rejected the token.", status_code=401)
        if response.status_code == 404:
            raise NotFoundError(f"Resource not found for path {path}.", status_code=404)
        if response.status_code == 409:
            raise ConflictError(f"Conflict while calling {path}.", status_code=409)
        if response.is_error:
            detail = self._extract_error_detail(response)
            raise YouGileApiError(
                f"YouGile API request failed for {path}: {detail}",
                status_code=response.status_code,
            )

        if not response.content:
            return {}

        return response.json()

    @staticmethod
    def _extract_list(payload: Any, candidate_keys: tuple[str, ...]) -> list[dict[str, Any]]:
        """Normalize list-shaped responses from a few common API envelopes."""

        if isinstance(payload, list):
            return payload

        if isinstance(payload, dict):
            for key in candidate_keys:
                value = payload.get(key)
                if isinstance(value, list):
                    return value

        raise YouGileApiError("Unexpected list response format from YouGile API.")

    @staticmethod
    def _extract_item(payload: Any, candidate_keys: tuple[str, ...]) -> dict[str, Any]:
        """Normalize object-shaped responses from a few common API envelopes."""

        if isinstance(payload, dict):
            for key in candidate_keys:
                value = payload.get(key)
                if isinstance(value, dict):
                    return value
            if "id" in payload:
                return payload

        raise YouGileApiError("Unexpected object response format from YouGile API.")

    @staticmethod
    def _extract_error_detail(response: httpx.Response) -> str:
        """Get the most informative error message available."""

        try:
            payload = response.json()
        except ValueError:
            return response.text or response.reason_phrase

        if isinstance(payload, dict):
            for key in ("message", "error", "detail", "title"):
                value = payload.get(key)
                if isinstance(value, str) and value.strip():
                    return value

        return response.text or response.reason_phrase
