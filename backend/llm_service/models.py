
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator
)


class SQLGenerationRequest(BaseModel):

    question: str = Field(
        min_length=3,
        max_length=2000
    )


class SQLGenerationResponse(BaseModel):

    model_config = ConfigDict(extra="forbid")

    status: Literal[
        "success",
        "clarification_required",
        "unsupported"
    ]

    question: str

    sql: str | None = Field(
        ...,
        description=(
            "Complete DuckDB SELECT query when status "
            "is success. Otherwise null."
        )
    )

    explanation: str

    tables_used: list[str]

    assumptions: list[str]

    visualization: Literal[
        "number",
        "table",
        "bar",
        "line",
        "pie",
        "none"
    ]

    clarification: str | None = Field(
        ...,
        description=(
            "Clarification question when status is "
            "clarification_required. Otherwise null."
        )
    )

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

        elif self.clarification is not None:

            raise ValueError(
                "Clarification must be null unless "
                "clarification is required"
            )

        return self
