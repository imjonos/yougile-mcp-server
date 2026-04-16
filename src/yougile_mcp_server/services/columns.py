"""Column service functions."""

from yougile_mcp_server.clients.yougile_client import YouGileClient
from yougile_mcp_server.schemas import Column


def list_columns(client: YouGileClient, board_id: str) -> list[Column]:
    """Return normalized columns for a board."""

    return [
        Column(
            id=item["id"],
            board_id=item.get("boardId") or item.get("board_id") or board_id,
            title=item.get("title") or item.get("name") or "",
            color=item.get("color"),
            archived=bool(item.get("archived", False)),
            order=item.get("order"),
        )
        for item in client.list_columns(board_id)
    ]
