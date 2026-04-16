"""Comment service functions."""

from yougile_mcp_server.clients.yougile_client import YouGileClient
from yougile_mcp_server.schemas import Comment


def add_task_comment(client: YouGileClient, task_id: str, text: str) -> Comment:
    """Add a normalized comment to a task."""

    item = client.add_task_comment(task_id, text)
    return Comment(
        id=item["id"],
        task_id=item.get("taskId") or item.get("task_id") or task_id,
        text=item.get("text") or item.get("body") or "",
        created_at=item.get("createdAt") or item.get("created_at"),
        author_id=item.get("authorId") or item.get("author_id"),
    )
