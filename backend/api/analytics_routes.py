
import logging
import os

from fastapi import APIRouter, HTTPException

from data_service.connection import DATABASE_PATH

from llm_service.ollama_client import (
    check_ollama_connection
)

from sql_service.models import (
    AnalyticsRequest,
    AnalyticsResponse,
    SQLValidationRequest,
    SQLValidationResult,
    SQLExecutionResult
)

from sql_service.sql_service import analyze_question

from sql_service.sql_validator import validate_sql

from sql_service.sql_executor import (
    execute_sql,
    create_secure_connection
)


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api",
    tags=["Analytics"]
)


# 1. Natural-language analytics endpoint.

@router.post(
    "/analytics/query",
    response_model=AnalyticsResponse
)
def analytics_query(request: AnalyticsRequest):

    question = request.question.strip()

    if len(question) < 3:

        raise HTTPException(
            status_code=422,
            detail="Please enter a valid question."
        )

    return analyze_question(question)


# 2. SQL validation endpoint.

@router.post(
    "/sql/validate",
    response_model=SQLValidationResult
)
def sql_validate(request: SQLValidationRequest):

    return validate_sql(request.sql)


# 3. SQL execution endpoint.
# Enabled explicitly for local development only.

@router.post(
    "/sql/execute",
    response_model=SQLExecutionResult
)
def sql_execute(request: SQLValidationRequest):

    enabled = os.getenv(
        "ENABLE_DIRECT_SQL_API",
        "false"
    ).lower() == "true"

    if not enabled:

        raise HTTPException(
            status_code=403,
            detail="Direct SQL execution is disabled."
        )

    return execute_sql(request.sql)


# 4. Analytics health endpoint.

@router.get("/analytics/health")
def analytics_health():

    database_connected = False

    connection = None

    try:

        if DATABASE_PATH.is_file():

            connection = create_secure_connection()

            result = connection.execute(
                "SELECT 1"
            ).fetchone()

            database_connected = result == (1,)

    except Exception:

        logger.exception(
            "Database health check failed"
        )

    finally:

        if connection is not None:

            connection.close()

    ollama_status = check_ollama_connection()

    llm_ready = (
        ollama_status.get("connected", False)
        and
        ollama_status.get("model_available", False)
    )

    healthy = database_connected and llm_ready

    return {
        "status": (
            "healthy" if healthy else "degraded"
        ),
        "database": {
            "connected": database_connected,
            "engine": "DuckDB",
            "database_exists": DATABASE_PATH.is_file()
        },
        "llm": {
            "connected": ollama_status.get(
                "connected", False
            ),
            "model": ollama_status.get(
                "configured_model"
            ),
            "model_available": ollama_status.get(
                "model_available", False
            )
        },
        "analytics_ready": healthy
    }
