
from typing import Any

from pydantic import BaseModel, Field


class SQLValidationRequest(BaseModel):

    sql: str = Field(
        min_length=1,
        max_length=20000
    )


class SQLValidationResult(BaseModel):

    valid: bool

    original_sql: str

    normalized_sql: str | None = None

    tables_used: list[str] = Field(
        default_factory=list
    )

    columns_used: list[str] = Field(
        default_factory=list
    )

    errors: list[str] = Field(
        default_factory=list
    )

    warnings: list[str] = Field(
        default_factory=list
    )


class SQLExecutionResult(BaseModel):

    success: bool

    sql: str

    columns: list[str] = Field(
        default_factory=list
    )

    rows: list[dict[str, Any]] = Field(
        default_factory=list
    )

    row_count: int = 0

    execution_time_seconds: float = 0.0

    truncated: bool = False

    error: str | None = None


from typing import Literal


class AnalyticsRequest(BaseModel):

    question: str = Field(
        min_length=3,
        max_length=2000
    )


class AnalyticsResponse(BaseModel):

    status: Literal[
        "success",
        "clarification_required",
        "unsupported",
        "generation_error",
        "validation_error",
        "execution_error"
    ]

    question: str

    model: str | None = None

    sql: str | None = None

    explanation: str | None = None

    clarification: str | None = None

    visualization: Literal[
        "number",
        "table",
        "bar",
        "line",
        "pie",
        "none"
    ] = "none"

    tables_used: list[str] = Field(
        default_factory=list
    )

    assumptions: list[str] = Field(
        default_factory=list
    )

    columns: list[str] = Field(
        default_factory=list
    )

    rows: list[dict[str, Any]] = Field(
        default_factory=list
    )

    row_count: int = 0

    truncated: bool = False

    generation_time_seconds: float = 0.0

    execution_time_seconds: float = 0.0

    total_time_seconds: float = 0.0

    warnings: list[str] = Field(
        default_factory=list
    )

    error: str | None = None

