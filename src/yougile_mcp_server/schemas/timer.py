"""Timer schemas."""

from pydantic import BaseModel, ConfigDict, Field


class TimerState(BaseModel):
    """Normalized task timer state."""

    model_config = ConfigDict(extra="ignore", populate_by_name=True)

    task_id: str
    running: bool
    started_at: int | str | None = None
    stopped_at: int | str | None = None
    duration_seconds: int | None = None


class StartTaskTimerArgs(BaseModel):
    """Arguments for the start_task_timer MCP tool."""

    model_config = ConfigDict(extra="forbid")

    task_id: str = Field(..., min_length=1)


class StopTaskTimerArgs(BaseModel):
    """Arguments for the stop_task_timer MCP tool."""

    model_config = ConfigDict(extra="forbid")

    task_id: str = Field(..., min_length=1)
