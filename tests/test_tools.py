"""Tests for MCP tool-facing behavior."""

import pytest

from yougile_mcp_server.errors import NotFoundError
from yougile_mcp_server.schemas import Comment, CreateTaskArgs, Project
from yougile_mcp_server.server import _success, _success_item, main, safe_tool_call


def test_success_response_has_consistent_shape() -> None:
    response = _success("projects", [Project(id="proj-1", title="Main")])

    assert response["ok"] is True
    assert response["data"]["count"] == 1
    assert response["error"] is None


def test_safe_tool_call_normalizes_known_errors() -> None:
    def broken_tool() -> dict[str, object]:
        raise NotFoundError("Project not found", status_code=404)

    response = safe_tool_call(broken_tool)

    assert response["ok"] is False
    assert response["data"] is None
    assert response["error"]["type"] == "NotFoundError"


def test_success_item_response_has_consistent_shape() -> None:
    response = _success_item("comment", Comment(id="comment-1", task_id="task-1", text="done"))

    assert response["ok"] is True
    assert response["data"]["comment"]["id"] == "comment-1"


def test_safe_tool_call_normalizes_validation_errors() -> None:
    def invalid_tool() -> dict[str, object]:
        CreateTaskArgs(board_id="board-1", column_id="col-1", title="")
        return {}

    response = safe_tool_call(invalid_tool)

    assert response["ok"] is False
    assert response["error"]["type"] == "ValidationError"


def test_safe_tool_call_hides_unexpected_exceptions() -> None:
    def exploding_tool() -> dict[str, object]:
        raise RuntimeError("database password: secret")

    response = safe_tool_call(exploding_tool)

    assert response["ok"] is False
    assert response["error"]["type"] == "InternalServerError"
    assert "secret" not in response["error"]["message"]


def test_main_closes_client_after_server_run(monkeypatch: pytest.MonkeyPatch) -> None:
    events: list[str] = []

    class FakeClient:
        def __init__(self, settings) -> None:
            events.append("client_init")

        def close(self) -> None:
            events.append("client_close")

    class FakeServer:
        def run(self) -> None:
            events.append("server_run")

    def fake_load_settings():
        return object()

    def fake_build_server(*, client):
        events.append("build_server")
        return FakeServer()

    monkeypatch.setattr("yougile_mcp_server.server.YouGileClient", FakeClient)
    monkeypatch.setattr("yougile_mcp_server.server.load_settings", fake_load_settings)
    monkeypatch.setattr("yougile_mcp_server.server.build_server", fake_build_server)

    main()

    assert events == ["client_init", "build_server", "server_run", "client_close"]
