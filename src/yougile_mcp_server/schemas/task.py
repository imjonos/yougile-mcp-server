"""Task schemas."""

from pydantic import BaseModel, ConfigDict, Field


class Task(BaseModel):
    """Normalized task representation."""

    model_config = ConfigDict(extra="ignore", populate_by_name=True)

    id: str
    board_id: str | None = None
    column_id: str | None = None
    project_id: str | None = None
    title: str
    description: str | None = None
    archived: bool = False
    completed: bool = False
    assignee_ids: list[str] = Field(default_factory=list)


class ListTasksArgs(BaseModel):
    """Arguments for the list_tasks MCP tool."""

    model_config = ConfigDict(extra="forbid")

    board_id: str
    column_id: str
    limit: int = Field(default=50, ge=1, le=200)


class CreateTaskArgs(BaseModel):
    """Arguments for the create_task MCP tool."""

    model_config = ConfigDict(extra="forbid")

    board_id: str
    column_id: str
    title: str = Field(..., min_length=1)
    description: str | None = None


class MoveTaskArgs(BaseModel):
    """Arguments for the move_task MCP tool."""

    model_config = ConfigDict(extra="forbid")

    task_id: str = Field(..., min_length=1)
    column_id: str = Field(..., min_length=1)
