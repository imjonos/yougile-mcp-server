"""Tests for the low-level YouGile client."""

import httpx
import pytest

from yougile_mcp_server.clients.yougile_client import YouGileClient
from yougile_mcp_server.config import Settings
from yougile_mcp_server.errors import AuthenticationError, ConflictError, NotFoundError


@pytest.fixture
def settings() -> Settings:
    return Settings(
        yougile_api_key="test-token",
        yougile_base_url="https://example.test/api-v2",
        yougile_timeout_seconds=10,
    )


def test_list_projects_returns_content_from_envelope(settings: Settings) -> None:
    transport = httpx.MockTransport(
        lambda request: httpx.Response(
            200,
            json={"content": [{"id": "proj-1", "title": "Project One"}]},
        )
    )
    client = YouGileClient(settings, transport=transport)

    projects = client.list_projects()

    assert projects == [{"id": "proj-1", "title": "Project One"}]


def test_list_boards_raises_authentication_error(settings: Settings) -> None:
    transport = httpx.MockTransport(lambda request: httpx.Response(401, json={"message": "bad token"}))
    client = YouGileClient(settings, transport=transport)

    with pytest.raises(AuthenticationError):
        client.list_boards("proj-1")


def test_list_boards_uses_boards_endpoint_with_project_filter(settings: Settings) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.method == "GET"
        assert request.url.path.endswith("/boards")
        assert request.url.params["projectId"] == "proj-1"
        return httpx.Response(200, json={"content": [{"id": "board-1", "title": "Main"}]})

    client = YouGileClient(settings, transport=httpx.MockTransport(handler))

    boards = client.list_boards("proj-1")

    assert boards == [{"id": "board-1", "title": "Main"}]


def test_list_tasks_raises_not_found_error(settings: Settings) -> None:
    transport = httpx.MockTransport(lambda request: httpx.Response(404, json={"message": "missing"}))
    client = YouGileClient(settings, transport=transport)

    with pytest.raises(NotFoundError):
        client.list_tasks("board-1", "col-1")


def test_list_columns_uses_columns_endpoint_with_board_filter(settings: Settings) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.method == "GET"
        assert request.url.path.endswith("/columns")
        assert request.url.params["boardId"] == "board-1"
        return httpx.Response(200, json={"content": [{"id": "col-1", "title": "Todo"}]})

    client = YouGileClient(settings, transport=httpx.MockTransport(handler))

    columns = client.list_columns("board-1")

    assert columns == [{"id": "col-1", "title": "Todo"}]


def test_list_tasks_uses_task_search_endpoint(settings: Settings) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.method == "GET"
        assert request.url.path.endswith("/task-list")
        assert request.url.params["columnId"] == "col-1"
        assert request.url.params["limit"] == "25"
        return httpx.Response(200, json={"content": [{"id": "task-1", "title": "Task"}]})

    client = YouGileClient(settings, transport=httpx.MockTransport(handler))

    tasks = client.list_tasks("board-1", "col-1", limit=25)

    assert tasks == [{"id": "task-1", "title": "Task"}]


def test_create_task_returns_normalized_item_from_envelope(settings: Settings) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.method == "POST"
        assert request.url.path.endswith("/tasks")
        assert request.content == b'{"columnId":"col-1","title":"New task","description":null}'
        return httpx.Response(
            200,
            json={
                "task": {
                    "id": "task-1",
                    "boardId": "board-1",
                    "columnId": "col-1",
                    "title": "New task",
                }
            },
        )

    client = YouGileClient(settings, transport=httpx.MockTransport(handler))

    task = client.create_task("board-1", "col-1", "New task")

    assert task["id"] == "task-1"
    assert task["title"] == "New task"


def test_get_task_uses_task_get_endpoint(settings: Settings) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.method == "GET"
        assert request.url.path.endswith("/tasks/task-1")
        return httpx.Response(200, json={"id": "task-1", "title": "Existing task"})

    client = YouGileClient(settings, transport=httpx.MockTransport(handler))

    task = client.get_task("task-1")

    assert task["id"] == "task-1"


def test_add_task_comment_returns_direct_object(settings: Settings) -> None:
    transport = httpx.MockTransport(
        lambda request: httpx.Response(
            200,
            json={"id": "comment-1", "taskId": "task-1", "text": "Looks good"},
        )
    )
    client = YouGileClient(settings, transport=transport)

    comment = client.add_task_comment("task-1", "Looks good")

    assert comment["id"] == "comment-1"
    assert comment["taskId"] == "task-1"


def test_move_task_returns_direct_object(settings: Settings) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.method == "PUT"
        assert request.url.path.endswith("/tasks/task-1")
        assert request.content == b'{"columnId":"done"}'
        return httpx.Response(
            200,
            json={"id": "task-1", "columnId": "done", "title": "Moved"},
        )

    client = YouGileClient(settings, transport=httpx.MockTransport(handler))

    task = client.move_task("task-1", "done")

    assert task["columnId"] == "done"


def test_start_task_timer_raises_conflict_error(settings: Settings) -> None:
    transport = httpx.MockTransport(lambda request: httpx.Response(409, json={"message": "already running"}))
    client = YouGileClient(settings, transport=transport)

    with pytest.raises(ConflictError):
        client.start_task_timer("task-1")


def test_stop_task_timer_returns_timer_payload(settings: Settings) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.method == "PUT"
        assert request.url.path.endswith("/tasks/task-1")
        assert request.content == b'{"stopwatch":{"running":false}}'
        return httpx.Response(200, json={"id": "task-1"})

    client = YouGileClient(settings, transport=httpx.MockTransport(handler))

    task = client.stop_task_timer("task-1")

    assert task["id"] == "task-1"


def test_start_task_timer_uses_task_update_endpoint(settings: Settings) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.method == "PUT"
        assert request.url.path.endswith("/tasks/task-1")
        assert request.content == b'{"stopwatch":{"running":true}}'
        return httpx.Response(200, json={"id": "task-1"})

    client = YouGileClient(settings, transport=httpx.MockTransport(handler))

    task = client.start_task_timer("task-1")

    assert task["id"] == "task-1"
