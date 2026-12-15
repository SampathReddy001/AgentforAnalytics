
import math
import time

from datetime import date, datetime, time as datetime_time
from decimal import Decimal
from threading import Timer, Event
from uuid import UUID

import duckdb

from data_service.connection import DATABASE_PATH

from .models import SQLExecutionResult
from .sql_validator import validate_sql


MAX_RESULT_ROWS = 1000

QUERY_TIMEOUT_SECONDS = 15

MEMORY_LIMIT = "512MB"

MAX_THREADS = 2


def create_secure_connection():

    connection = duckdb.connect(
        database=str(DATABASE_PATH),
        read_only=True,
        config={
            "enable_external_access": "false",
            "autoinstall_known_extensions": "false",
            "autoload_known_extensions": "false",
            "allow_unsigned_extensions": "false",
            "memory_limit": MEMORY_LIMIT,
            "threads": str(MAX_THREADS)
        }
    )

    return connection


def serialize_value(value):

    if value is None:

        return None

    if isinstance(value, Decimal):

        return str(value)

    if isinstance(value, float):

        if not math.isfinite(value):

            return None

        return value

    if isinstance(
        value,
        (datetime, date, datetime_time)
    ):

        return value.isoformat()

    if isinstance(value, UUID):

        return str(value)

    if isinstance(value, bytes):

        return value.hex()

    if isinstance(value, (list, tuple)):

        return [
            serialize_value(item)
            for item in value
        ]

    if isinstance(value, dict):

        return {
            str(key): serialize_value(item)
            for key, item in value.items()
        }

    if isinstance(value, (str, int, bool)):

        return value

    return str(value)


def make_unique_columns(columns):

    unique_columns = []

    used_names = set()

    for column in columns:

        candidate = column

        suffix = 2

        while candidate in used_names:

            candidate = f"{column}_{suffix}"

            suffix += 1

        unique_columns.append(candidate)

        used_names.add(candidate)

    return unique_columns


def execute_sql(sql: str) -> SQLExecutionResult:

    start_time = time.perf_counter()

    connection = None

    timer = None

    timed_out = Event()

    def elapsed_time():

        return round(
            time.perf_counter() - start_time,
            4
        )

    try:

        # Step 1: Validate SQL before execution.

        validation = validate_sql(sql)

        if not validation.valid:

            return SQLExecutionResult(
                success=False,
                sql=sql,
                error="; ".join(validation.errors),
                execution_time_seconds=elapsed_time()
            )

        if not validation.normalized_sql:

            return SQLExecutionResult(
                success=False,
                sql=sql,
                error="Validated SQL is unavailable.",
                execution_time_seconds=elapsed_time()
            )

        normalized_sql = validation.normalized_sql

        # Step 2: Create restricted connection.

        connection = create_secure_connection()

        # Step 3: Configure query timeout.

        def interrupt_query():

            timed_out.set()

            connection.interrupt()

        timer = Timer(
            QUERY_TIMEOUT_SECONDS,
            interrupt_query
        )

        timer.daemon = True

        # Step 4: Enforce maximum result size.
        # Fetch one extra row to detect truncation.

        bounded_sql = f"""
        SELECT *
        FROM (
            {normalized_sql}
        ) AS analytics_result
        LIMIT {MAX_RESULT_ROWS + 1}
        """

        # Step 5: Execute the validated query.

        timer.start()

        result = connection.execute(bounded_sql)

        columns = [
            column[0]
            for column in result.description
        ]

        columns = make_unique_columns(columns)

        raw_rows = result.fetchmany(
            MAX_RESULT_ROWS + 1
        )

        timer.cancel()

        timer.join()

        if timed_out.is_set():

            return SQLExecutionResult(
                success=False,
                sql=normalized_sql,
                error=(
                    "Query exceeded the "
                    f"{QUERY_TIMEOUT_SECONDS}-second "
                    "execution timeout."
                ),
                execution_time_seconds=elapsed_time()
            )

        # Step 6: Detect truncated results.

        truncated = (
            len(raw_rows) > MAX_RESULT_ROWS
        )

        raw_rows = raw_rows[:MAX_RESULT_ROWS]

        # Step 7: Serialize results.

        rows = []

        for row in raw_rows:

            serialized_row = {
                column: serialize_value(value)
                for column, value in zip(
                    columns,
                    row
                )
            }

            rows.append(serialized_row)

        # Step 8: Return structured response.

        return SQLExecutionResult(
            success=True,
            sql=normalized_sql,
            columns=columns,
            rows=rows,
            row_count=len(rows),
            execution_time_seconds=elapsed_time(),
            truncated=truncated
        )

    except Exception as error:

        if timed_out.is_set():

            error_message = (
                "Query exceeded the "
                f"{QUERY_TIMEOUT_SECONDS}-second "
                "execution timeout."
            )

        else:

            error_message = (
                f"Query execution failed: {error}"
            )

        return SQLExecutionResult(
            success=False,
            sql=sql,
            execution_time_seconds=elapsed_time(),
            error=error_message
        )

    finally:

        if timer is not None:

            timer.cancel()

            if timer.ident is not None:

                timer.join()

        if connection is not None:

            connection.close()


if __name__ == "__main__":

    query = input("Enter SQL query: ")

    result = execute_sql(query)

    print(
        result.model_dump_json(indent=2)
    )
