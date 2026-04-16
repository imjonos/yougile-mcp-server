"""Timer service functions."""

from yougile_mcp_server.clients.yougile_client import YouGileClient
from yougile_mcp_server.schemas import TimerState


def start_task_timer(client: YouGileClient, task_id: str) -> TimerState:
    """Start time tracking for a task and normalize the response."""

    client.start_task_timer(task_id)
    item = client.get_task(task_id)
    return _normalize_timer(item, task_id=task_id, default_running=True)


def stop_task_timer(client: YouGileClient, task_id: str) -> TimerState:
    """Stop time tracking for a task and normalize the response."""

    client.stop_task_timer(task_id)
    item = client.get_task(task_id)
    return _normalize_timer(item, task_id=task_id, default_running=False)


def _normalize_timer(item: dict[str, object], *, task_id: str, default_running: bool) -> TimerState:
    stopwatch = item.get("stopwatch") if isinstance(item.get("stopwatch"), dict) else {}
    timer = item.get("timer") if isinstance(item.get("timer"), dict) else {}
    return TimerState(
        task_id=str(item.get("taskId") or item.get("task_id") or task_id),
        running=bool(
            stopwatch.get("running", timer.get("running", item.get("running", default_running)))
        ),
        started_at=(
            stopwatch.get("timestamp")
            or timer.get("timestamp")
            or item.get("startedAt")
            or item.get("started_at")
        ),
        stopped_at=item.get("stoppedAt") or item.get("stopped_at"),
        duration_seconds=(
            stopwatch.get("time")
            or timer.get("seconds")
            or item.get("durationSeconds")
            or item.get("duration_seconds")
        ),
    )
