"""Column schemas."""

from pydantic import BaseModel, ConfigDict


class Column(BaseModel):
    """Normalized board column representation."""

    model_config = ConfigDict(extra="ignore", populate_by_name=True)

    id: str
    board_id: str | None = None
    title: str
    color: int | str | None = None
    archived: bool = False
    order: int | None = None


class ListColumnsArgs(BaseModel):
    """Arguments for the list_columns MCP tool."""

    model_config = ConfigDict(extra="forbid")

    board_id: str
