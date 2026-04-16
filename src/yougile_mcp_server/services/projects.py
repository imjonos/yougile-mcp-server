"""Project service functions."""

from yougile_mcp_server.clients.yougile_client import YouGileClient
from yougile_mcp_server.schemas import Project


def list_projects(client: YouGileClient) -> list[Project]:
    """Return normalized projects."""

    return [
        Project(
            id=item["id"],
            title=item.get("title") or item.get("name") or "",
            description=item.get("description"),
            archived=bool(item.get("archived", False)),
        )
        for item in client.list_projects()
    ]
