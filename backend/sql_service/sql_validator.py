
import sqlglot

from sqlglot import exp
from sqlglot.optimizer.qualify import qualify
from sqlglot.optimizer.scope import traverse_scope

from data_service.schema_service import discover_schema

from .models import SQLValidationResult


MAX_SQL_LENGTH = 20000

DIALECT = "duckdb"


# Supported analytical functions.
ALLOWED_FUNCTIONS = {
    "COUNT",
    "SUM",
    "AVG",
    "MIN",
    "MAX",
    "ROUND",
    "ABS",
    "CEIL",
    "FLOOR",
    "COALESCE",
    "NULLIF",
    "CAST",
    "TRY_CAST",
    "DATE_TRUNC",
    "TIMESTAMP_TRUNC",
    "DATE_DIFF",
    "DATEDIFF",
    "TIMESTAMP_DIFF",
    "EXTRACT",
    "YEAR",
    "MONTH",
    "DAY",
    "LOWER",
    "UPPER",
    "LENGTH",
    "TRIM",
    "CONCAT",
    "SUBSTRING",
    "REPLACE",
    "CASE",
    "IF",
    "AND",
    "OR",
    "NOT",
    "ROW_NUMBER",
    "RANK",
    "DENSE_RANK",
    "LAG",
    "LEAD",
    "FIRST_VALUE",
    "LAST_VALUE",
    "STDDEV",
    "STDDEV_POP",
    "STDDEV_SAMP",
    "VARIANCE",
    "MEDIAN",
    "GREATEST",
    "LEAST",
    "STRFTIME",
    "POWER",
    "SQRT",
}


# Operations that must never be accepted.
BLOCKED_NODE_TYPES = {
    "Insert",
    "Update",
    "Delete",
    "Drop",
    "Create",
    "Alter",
    "TruncateTable",
    "Merge",
    "Command",
    "Copy",
    "Attach",
    "Detach",
    "Transaction",
    "Commit",
    "Rollback",
    "Grant",
    "Revoke",
    "Set",
    "Use",
    "Pragma",
    "Execute",
    "Into",
    "LoadData",
    "Lock",
    "Pivot",
    "Unpivot",
    "TableSample",
}


def get_database_schema():

    discovered = discover_schema()

    schema = {}

    for table_name, columns in discovered["tables"].items():

        schema[table_name.lower()] = {
            column["column"].lower(): column["type"]
            for column in columns
        }

    return schema


def get_function_name(function):

    if isinstance(function, exp.Anonymous):
        return function.name.upper()

    return function.sql_name().upper()


def validate_sql(sql: str) -> SQLValidationResult:

    errors = []
    warnings = []

    tables_used = set()
    columns_used = set()

    def build_result(normalized_sql=None):

        return SQLValidationResult(
            valid=len(errors) == 0,
            original_sql=sql,
            normalized_sql=normalized_sql,
            tables_used=sorted(tables_used),
            columns_used=sorted(columns_used),
            errors=errors,
            warnings=warnings
        )

    # 1. Validate input.

    if not sql or not sql.strip():

        errors.append("SQL query cannot be empty.")

        return build_result()

    if len(sql) > MAX_SQL_LENGTH:

        errors.append("SQL query exceeds maximum length.")

        return build_result()

    # 2. Parse SQL.

    try:

        statements = sqlglot.parse(
            sql,
            read=DIALECT
        )

    except Exception as error:

        errors.append(
            f"Invalid SQL syntax: {error}"
        )

        return build_result()

    # 3. Allow only one statement.

    if len(statements) != 1 or statements[0] is None:

        errors.append(
            "Exactly one SQL statement is allowed."
        )

        return build_result()

    tree = statements[0]

    # 4. Allow SELECT queries only.
    # WITH ... SELECT is represented as a SELECT
    # with a WITH clause.

    if not isinstance(tree, exp.Select):

        errors.append(
            "Only read-only SELECT queries are allowed."
        )

        return build_result()

    # 5. Inspect the complete AST.

    for node in tree.walk():

        node_type = type(node).__name__

        if node_type in BLOCKED_NODE_TYPES:

            errors.append(
                f"Forbidden SQL operation: {node_type}"
            )

        # Block recursive CTEs for now.

        if isinstance(node, exp.With):

            if node.args.get("recursive"):

                errors.append(
                    "Recursive CTEs are not allowed."
                )

        # Block UNION, INTERSECT and EXCEPT
        # until explicitly supported.

        if isinstance(node, exp.SetOperation):

            errors.append(
                "SQL set operations are not supported."
            )

    # 6. Validate functions.

    for function in tree.find_all(exp.Func):

        function_name = get_function_name(function)

        if function_name not in ALLOWED_FUNCTIONS:

            errors.append(
                f"Function not allowed: {function_name}"
            )

    # 7. Block external and qualified table references.

    for table in tree.find_all(exp.Table):

        if not isinstance(table.this, exp.Identifier):

            errors.append(
                "Table functions and external sources "
                "are not allowed."
            )

        if table.catalog or table.db:

            errors.append(
                "Catalog-qualified and schema-qualified "
                "table references are not allowed."
            )

    if errors:

        return build_result()

    # 8. Retrieve the actual DuckDB schema.

    try:

        database_schema = get_database_schema()

    except Exception:

        errors.append(
            "Unable to retrieve the database schema."
        )

        return build_result()

    # 9. Resolve physical tables and CTE references.

    try:

        scopes = list(traverse_scope(tree))

        for scope in scopes:

            for alias, (_, source) in (
                scope.selected_sources.items()
            ):

                if isinstance(source, exp.Table):

                    table_name = source.name.lower()

                    tables_used.add(table_name)

                    if table_name not in database_schema:

                        errors.append(
                            f"Unknown table: {table_name}"
                        )

                else:

                    # Only ordinary SELECT subqueries
                    # and CTEs are supported.

                    source_expression = getattr(
                        source,
                        "expression",
                        None
                    )

                    if not isinstance(
                        source_expression,
                        exp.Select
                    ):

                        errors.append(
                            f"Unsupported data source: {alias}"
                        )

    except Exception as error:

        errors.append(
            f"Unable to resolve query sources: {error}"
        )

    if not tables_used:

        errors.append(
            "Query must reference an approved database table."
        )

    if errors:

        return build_result()

    # 10. Validate columns, aliases and scopes.

    try:

        qualified_tree = qualify(
            tree.copy(),
            dialect=DIALECT,
            schema=database_schema,
            validate_qualify_columns=True,
            identify=False
        )

        for column in qualified_tree.find_all(exp.Column):

            if column.table:

                columns_used.add(
                    f"{column.table}.{column.name}"
                )

            else:

                columns_used.add(column.name)

    except Exception as error:

        errors.append(
            f"Column validation failed: {error}"
        )

        return build_result()

    # 11. Add warnings.

    for star in tree.find_all(exp.Star):

        if not isinstance(star.parent, exp.Count):

            warnings.append(
                "SELECT * detected. Prefer explicit columns."
            )

            break

    if not tree.args.get("limit"):

        warnings.append(
            "No explicit LIMIT clause. "
            "Execution limits will be enforced separately."
        )

    # 12. Generate normalized DuckDB SQL.

    normalized_sql = tree.sql(
        dialect=DIALECT,
        pretty=True
    )

    return build_result(
        normalized_sql=normalized_sql
    )


if __name__ == "__main__":

    query = input("Enter SQL query: ")

    result = validate_sql(query)

    print(
        result.model_dump_json(indent=2)
    )
