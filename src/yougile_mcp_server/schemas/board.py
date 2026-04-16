"""Board schemas."""

from pydantic import BaseModel, ConfigDict


class Board(BaseModel):
    """Normalized board representation."""

    model_config = ConfigDict(extra="ignore", populate_by_name=True)

    id: str
    project_id: str | None = None
    title: str
    description: str | None = None
    archived: bool = False


class ListBoardsArgs(BaseModel):
    """Arguments for the list_boards MCP tool."""

    model_config = ConfigDict(extra="forbid")

    project_id: str
