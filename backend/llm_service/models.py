
from typing import Literal

from pydantic import (
    BaseModel,
    Field,
    model_validator
)


class SQLGenerationRequest(BaseModel):

    question: str = Field(
        min_length=3,
        max_length=2000
    )


class SQLGenerationResponse(BaseModel):

    status: Literal[
        "success",
        "clarification_required",
        "unsupported"
    ]

    question: str

    sql: str | None = None

    explanation: str

    tables_used: list[str] = Field(
        default_factory=list
    )

    assumptions: list[str] = Field(
        default_factory=list
    )

    visualization: Literal[
        "number",
        "table",
        "bar",
        "line",
        "pie",
        "none"
    ] = "none"

    clarification: str | None = None

    @model_validator(mode="after")
    def validate_response(self):

        if self.status == "success":

            if not self.sql or not self.sql.strip():
                raise ValueError(
                    "Successful response must contain SQL"
                )

        else:

            if self.sql is not None:
                raise ValueError(
                    "Non-success response cannot contain SQL"
                )

        if self.status == "clarification_required":

            if not self.clarification or not self.clarification.strip():
                raise ValueError(
                    "Clarification question is required"
                )

        return self
