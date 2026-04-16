"""Tests for service-level behavior."""

from yougile_mcp_server.services.tasks import move_task
from yougile_mcp_server.services.timers import start_task_timer, stop_task_timer


class FakeClient:
    def __init__(self) -> None:
        self.calls: list[tuple[str, str, str | None]] = []

    def move_task(self, task_id: str, column_id: str) -> dict[str, object]:
        self.calls.append(("move_task", task_id, column_id))
        return {"id": task_id}

    def get_task(self, task_id: str) -> dict[str, object]:
        self.calls.append(("get_task", task_id, None))
        return {
            "id": task_id,
            "title": "Moved task",
            "boardId": "board-1",
            "columnId": "in-progress",
        }


def test_move_task_refetches_full_task_after_update() -> None:
    client = FakeClient()

    task = move_task(client, "task-1", "in-progress")

    assert client.calls == [
        ("move_task", "task-1", "in-progress"),
        ("get_task", "task-1", None),
    ]
    assert task.title == "Moved task"
    assert task.board_id == "board-1"


class FakeTimerClient:
    def __init__(self) -> None:
        self.calls: list[tuple[str, str]] = []

    def start_task_timer(self, task_id: str) -> dict[str, object]:
        self.calls.append(("start_task_timer", task_id))
        return {"id": task_id}

    def stop_task_timer(self, task_id: str) -> dict[str, object]:
        self.calls.append(("stop_task_timer", task_id))
        return {"id": task_id}

    def get_task(self, task_id: str) -> dict[str, object]:
        self.calls.append(("get_task", task_id))
        return {
            "id": task_id,
            "stopwatch": {"running": True, "time": 200, "timestamp": 1653029146646},
        }


def test_start_task_timer_refetches_task_after_update() -> None:
    client = FakeTimerClient()

    state = start_task_timer(client, "task-1")

    assert client.calls == [("start_task_timer", "task-1"), ("get_task", "task-1")]
    assert state.running is True
    assert state.duration_seconds == 200


def test_stop_task_timer_refetches_task_after_update() -> None:
    client = FakeTimerClient()

    state = stop_task_timer(client, "task-1")

    assert client.calls == [("stop_task_timer", "task-1"), ("get_task", "task-1")]
    assert state.task_id == "task-1"
