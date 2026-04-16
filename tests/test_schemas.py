"""Tests for schema validation and serialization."""

import pytest
from pydantic import ValidationError

from yougile_mcp_server.schemas import (
    AddTaskCommentArgs,
    Board,
    Column,
    CreateTaskArgs,
    ListTasksArgs,
    MoveTaskArgs,
    Project,
    StartTaskTimerArgs,
    StopTaskTimerArgs,
    Task,
)


def test_project_schema_serializes_expected_fields() -> None:
    project = Project(id="proj-1", title="Backend", archived=True)

    assert project.model_dump() == {
        "id": "proj-1",
        "title": "Backend",
        "description": None,
        "archived": True,
    }


def test_task_args_validate_limit_range() -> None:
    args = ListTasksArgs(board_id="board-1", column_id="col-1", limit=25)

    assert args.limit == 25


def test_other_entities_keep_normalized_shape() -> None:
    board = Board(id="board-1", project_id="proj-1", title="Main")
    column = Column(id="col-1", board_id="board-1", title="Todo", color=1)
    task = Task(id="task-1", title="Implement MCP", board_id="board-1", column_id="col-1")

    assert board.project_id == "proj-1"
    assert column.board_id == "board-1"
    assert column.color == 1
    assert task.column_id == "col-1"


def test_create_task_args_require_non_empty_title() -> None:
    with pytest.raises(ValidationError):
        CreateTaskArgs(board_id="board-1", column_id="col-1", title="")


@pytest.mark.parametrize(
    "schema_cls, kwargs",
    [
        (MoveTaskArgs, {"task_id": "", "column_id": "col-1"}),
        (StartTaskTimerArgs, {"task_id": ""}),
        (StopTaskTimerArgs, {"task_id": ""}),
        (AddTaskCommentArgs, {"task_id": "", "text": "ok"}),
    ],
)
def test_task_id_based_args_require_non_empty_task_id(schema_cls, kwargs) -> None:
    with pytest.raises(ValidationError):
        schema_cls(**kwargs)
