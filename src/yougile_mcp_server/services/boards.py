"""Board service functions."""

from yougile_mcp_server.clients.yougile_client import YouGileClient
from yougile_mcp_server.schemas import Board


def list_boards(client: YouGileClient, project_id: str) -> list[Board]:
    """Return normalized boards for a project."""

    return [
        Board(
            id=item["id"],
            project_id=item.get("projectId") or item.get("project_id") or project_id,
            title=item.get("title") or item.get("name") or "",
            description=item.get("description"),
            archived=bool(item.get("archived", False)),
        )
        for item in client.list_boards(project_id)
    ]
