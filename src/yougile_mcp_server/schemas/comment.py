"""Comment schemas."""

from pydantic import BaseModel, ConfigDict, Field


class Comment(BaseModel):
    """Normalized task comment representation."""

    model_config = ConfigDict(extra="ignore", populate_by_name=True)

    id: str
    task_id: str | None = None
    text: str
    created_at: str | None = None
    author_id: str | None = None


class AddTaskCommentArgs(BaseModel):
    """Arguments for the add_task_comment MCP tool."""

    model_config = ConfigDict(extra="forbid")

    task_id: str = Field(..., min_length=1)
    text: str = Field(..., min_length=1)
