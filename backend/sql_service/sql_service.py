
import time
import logging

from llm_service.sql_generator import generate_sql
from llm_service.models import SQLGenerationResponse
from llm_service.config import OLLAMA_MODEL

from .sql_validator import validate_sql
from .sql_executor import execute_sql
from .models import AnalyticsResponse


logger = logging.getLogger(__name__)


def analyze_question(question: str) -> AnalyticsResponse:

    start_time = time.perf_counter()

    response = AnalyticsResponse(
        status="generation_error",
        question=question,
        model=OLLAMA_MODEL
    )

    def finish():

        response.total_time_seconds = round(
            time.perf_counter() - start_time,
            4
        )

        return response

    # STEP 1: Generate SQL using the LLM.

    try:

        generation = generate_sql(question)

        generated_result = (
            SQLGenerationResponse.model_validate(
                generation["result"]
            )
        )

        response.model = generation.get(
            "model",
            OLLAMA_MODEL
        )

        response.generation_time_seconds = (
            generation.get(
                "generation_time_seconds",
                0.0
            )
        )

    except Exception:

        logger.exception("SQL generation failed")

        response.status = "generation_error"

        response.error = (
            "Unable to generate a valid analytical "
            "response. Please try again."
        )

        return finish()

    # STEP 2: Copy LLM response metadata.

    response.sql = generated_result.sql

    response.explanation = (
        generated_result.explanation
    )

    response.clarification = (
        generated_result.clarification
    )

    response.visualization = (
        generated_result.visualization
    )

    response.assumptions = (
        generated_result.assumptions
    )

    # STEP 3: Handle clarification requests.

    if generated_result.status == "clarification_required":

        response.status = "clarification_required"

        response.visualization = "none"

        return finish()

    # STEP 4: Handle unsupported questions.

    if generated_result.status == "unsupported":

        response.status = "unsupported"

        response.visualization = "none"

        return finish()

    # STEP 5: Validate generated SQL.

    try:

        validation = validate_sql(
            generated_result.sql
        )

    except Exception:

        logger.exception("SQL validation failed")

        response.status = "validation_error"

        response.error = (
            "Unable to validate the generated SQL."
        )

        return finish()

    response.tables_used = validation.tables_used

    response.warnings = validation.warnings

    if not validation.valid:

        response.status = "validation_error"

        response.error = "; ".join(
            validation.errors
        )

        response.visualization = "none"

        return finish()

    if not validation.normalized_sql:

        response.status = "validation_error"

        response.error = "Normalized SQL is unavailable."

        response.visualization = "none"

        return finish()

    response.sql = validation.normalized_sql

    # STEP 6: Execute validated SQL.
    # The executor performs its own validation.

    try:

        execution = execute_sql(
            validation.normalized_sql
        )

    except Exception:

        logger.exception("SQL execution failed")

        response.status = "execution_error"

        response.error = (
            "Unable to execute the analytical query."
        )

        response.visualization = "none"

        return finish()

    response.execution_time_seconds = (
        execution.execution_time_seconds
    )

    if not execution.success:

        response.status = "execution_error"

        response.error = execution.error

        response.visualization = "none"

        return finish()

    # STEP 7: Populate the final analytics response.

    response.status = "success"

    response.sql = execution.sql

    response.columns = execution.columns

    response.rows = execution.rows

    response.row_count = execution.row_count

    response.truncated = execution.truncated

    if execution.truncated:

        response.warnings.append(
            "The result exceeded the maximum "
            "number of returned rows."
        )

    # STEP 8: Return the completed response.

    return finish()


if __name__ == "__main__":

    question = input(
        "Enter your analytics question: "
    )

    result = analyze_question(question)

    print("\n--- ANALYTICS RESPONSE ---\n")

    print(
        result.model_dump_json(indent=2)
    )
