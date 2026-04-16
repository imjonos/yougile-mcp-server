"""Project schemas."""

from pydantic import BaseModel, ConfigDict, Field


class Project(BaseModel):
    """Normalized project representation."""

    model_config = ConfigDict(extra="ignore", populate_by_name=True)

    id: str
    title: str = Field(validation_alias="title")
    description: str | None = None
    archived: bool = False
