"""Task service functions."""

from yougile_mcp_server.clients.yougile_client import YouGileClient
from yougile_mcp_server.schemas import Task


def list_tasks(client: YouGileClient, board_id: str, column_id: str, limit: int = 50) -> list[Task]:
    """Return normalized tasks for a board column."""

    return [
        Task(
            id=item["id"],
            board_id=item.get("boardId") or item.get("board_id") or board_id,
            column_id=item.get("columnId") or item.get("column_id") or column_id,
            project_id=item.get("projectId") or item.get("project_id"),
            title=item.get("title") or item.get("name") or "",
            description=item.get("description"),
            archived=bool(item.get("archived", False)),
            completed=bool(item.get("completed", False)),
            assignee_ids=[
                str(assignee_id)
                for assignee_id in (
                    item.get("assigneeIds") or item.get("assignee_ids") or []
                )
            ],
        )
        for item in client.list_tasks(board_id, column_id, limit)
    ]


def create_task(
    client: YouGileClient,
    board_id: str,
    column_id: str,
    title: str,
    description: str | None = None,
) -> Task:
    """Create and normalize a task."""

    item = client.create_task(board_id, column_id, title, description)
    return _normalize_task(item, board_id=board_id, column_id=column_id)


def move_task(client: YouGileClient, task_id: str, column_id: str) -> Task:
    """Move and normalize a task."""

    client.move_task(task_id, column_id)
    item = client.get_task(task_id)
    return _normalize_task(item, task_id=task_id, column_id=column_id)


def _normalize_task(
    item: dict[str, object],
    *,
    board_id: str | None = None,
    column_id: str | None = None,
    task_id: str | None = None,
) -> Task:
    return Task(
        id=str(item.get("id") or task_id or ""),
        board_id=item.get("boardId") or item.get("board_id") or board_id,
        column_id=item.get("columnId") or item.get("column_id") or column_id,
        project_id=item.get("projectId") or item.get("project_id"),
        title=item.get("title") or item.get("name") or "",
        description=item.get("description"),
        archived=bool(item.get("archived", False)),
        completed=bool(item.get("completed", False)),
        assignee_ids=[
            str(assignee_id)
            for assignee_id in (item.get("assigneeIds") or item.get("assignee_ids") or [])
        ],
    )
