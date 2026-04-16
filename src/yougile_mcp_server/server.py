"""MCP server exposing read-only YouGile tools."""

from __future__ import annotations

import logging
from collections.abc import Callable
from typing import Any

from pydantic import ValidationError

from yougile_mcp_server.clients.yougile_client import YouGileClient
from yougile_mcp_server.config import get_settings
from yougile_mcp_server.errors import ConfigurationError, InternalServerError, YougileMcpError
from yougile_mcp_server.schemas import (
    AddTaskCommentArgs,
    CreateTaskArgs,
    ListBoardsArgs,
    ListColumnsArgs,
    ListTasksArgs,
    MoveTaskArgs,
    StartTaskTimerArgs,
    StopTaskTimerArgs,
)
from yougile_mcp_server.services import (
    add_task_comment,
    create_task,
    list_boards,
    list_columns,
    list_projects,
    list_tasks,
    move_task,
    start_task_timer,
    stop_task_timer,
)

try:
    from mcp.server.fastmcp import FastMCP
except ImportError:  # pragma: no cover - exercised only when dependency is missing
    FastMCP = None  # type: ignore[assignment]


logger = logging.getLogger(__name__)


def build_server(*, client: YouGileClient | None = None) -> Any:
    """Create and configure the FastMCP server."""

    if FastMCP is None:
        raise RuntimeError("The 'mcp' package is required to run the MCP server.")

    active_client = client or YouGileClient(load_settings())
    mcp = FastMCP("yougile-mcp-server")

    @mcp.tool(name="list_projects")
    def list_projects_tool() -> dict[str, Any]:
        return safe_tool_call(lambda: _success("projects", list_projects(active_client)))

    @mcp.tool(name="list_boards")
    def list_boards_tool(project_id: str) -> dict[str, Any]:
        def operation() -> dict[str, Any]:
            args = ListBoardsArgs(project_id=project_id)
            return _success("boards", list_boards(active_client, args.project_id))

        return safe_tool_call(operation)

    @mcp.tool(name="list_columns")
    def list_columns_tool(board_id: str) -> dict[str, Any]:
        def operation() -> dict[str, Any]:
            args = ListColumnsArgs(board_id=board_id)
            return _success("columns", list_columns(active_client, args.board_id))

        return safe_tool_call(operation)

    @mcp.tool(name="list_tasks")
    def list_tasks_tool(board_id: str, column_id: str, limit: int = 50) -> dict[str, Any]:
        def operation() -> dict[str, Any]:
            args = ListTasksArgs(board_id=board_id, column_id=column_id, limit=limit)
            return _success("tasks", list_tasks(active_client, args.board_id, args.column_id, args.limit))

        return safe_tool_call(operation)

    @mcp.tool(name="create_task")
    def create_task_tool(
        board_id: str,
        column_id: str,
        title: str,
        description: str | None = None,
    ) -> dict[str, Any]:
        def operation() -> dict[str, Any]:
            args = CreateTaskArgs(
                board_id=board_id,
                column_id=column_id,
                title=title,
                description=description,
            )
            task = create_task(active_client, args.board_id, args.column_id, args.title, args.description)
            return _success_item("task", task)

        return safe_tool_call(operation)

    @mcp.tool(name="move_task")
    def move_task_tool(task_id: str, column_id: str) -> dict[str, Any]:
        def operation() -> dict[str, Any]:
            args = MoveTaskArgs(task_id=task_id, column_id=column_id)
            task = move_task(active_client, args.task_id, args.column_id)
            return _success_item("task", task)

        return safe_tool_call(operation)

    @mcp.tool(name="start_task_timer")
    def start_task_timer_tool(task_id: str) -> dict[str, Any]:
        def operation() -> dict[str, Any]:
            args = StartTaskTimerArgs(task_id=task_id)
            timer = start_task_timer(active_client, args.task_id)
            return _success_item("timer", timer)

        return safe_tool_call(operation)

    @mcp.tool(name="stop_task_timer")
    def stop_task_timer_tool(task_id: str) -> dict[str, Any]:
        def operation() -> dict[str, Any]:
            args = StopTaskTimerArgs(task_id=task_id)
            timer = stop_task_timer(active_client, args.task_id)
            return _success_item("timer", timer)

        return safe_tool_call(operation)

    @mcp.tool(name="add_task_comment")
    def add_task_comment_tool(task_id: str, text: str) -> dict[str, Any]:
        def operation() -> dict[str, Any]:
            args = AddTaskCommentArgs(task_id=task_id, text=text)
            comment = add_task_comment(active_client, args.task_id, args.text)
            return _success_item("comment", comment)

        return safe_tool_call(operation)

    return mcp


def load_settings():
    """Load settings and convert validation errors to a readable configuration error."""

    try:
        return get_settings()
    except ValidationError as exc:
        raise ConfigurationError(
            "YOUGILE_API_KEY is required. Copy .env.example to .env and set the token."
        ) from exc


def safe_tool_call(operation: Callable[..., dict[str, Any]], *args: Any, **kwargs: Any) -> dict[str, Any]:
    """Execute a tool operation and normalize known errors."""

    try:
        return operation(*args, **kwargs)
    except YougileMcpError as exc:
        return {
            "ok": False,
            "data": None,
            "error": {
                "type": exc.__class__.__name__,
                "message": str(exc),
            },
        }
    except ValidationError as exc:
        return {
            "ok": False,
            "data": None,
            "error": {
                "type": "ValidationError",
                "message": str(exc),
            },
        }
    except Exception:  # pragma: no cover - defensive fallback
        logger.exception("Unhandled exception while executing MCP tool")
        internal_error = InternalServerError("Unexpected internal server error.")
        return {
            "ok": False,
            "data": None,
            "error": {
                "type": internal_error.__class__.__name__,
                "message": str(internal_error),
            },
        }


def _success(resource_name: str, items: list[Any]) -> dict[str, Any]:
    """Create a consistent successful tool response."""

    return {
        "ok": True,
        "data": {
            resource_name: [item.model_dump(mode="json") for item in items],
            "count": len(items),
        },
        "error": None,
    }


def _success_item(resource_name: str, item: Any) -> dict[str, Any]:
    """Create a consistent successful tool response for a single entity."""

    return {
        "ok": True,
        "data": {
            resource_name: item.model_dump(mode="json"),
        },
        "error": None,
    }


def main() -> None:
    """Run the MCP server process."""

    client = YouGileClient(load_settings())
    try:
        server = build_server(client=client)
        server.run()
    finally:
        client.close()
