
import json

from data_service.schema_service import discover_schema

from semantic_service.semantic_service import (
    load_semantic_model
)

from semantic_service.verified_query_service import (
    load_verified_queries
)


def build_context():

    schema = discover_schema()

    semantic_model = load_semantic_model()

    verified_queries = load_verified_queries()

    context = {
        "database_dialect": "duckdb",

        "database_schema": schema,

        "table_definitions": semantic_model.get(
            "tables", {}
        ),

        "relationships": semantic_model.get(
            "relationships", []
        ),

        "metrics": semantic_model.get(
            "metrics", {}
        ),

        "business_rules": semantic_model.get(
            "business_rules", []
        ),

        "sql_examples": verified_queries
    }

    return context


def build_context_text():

    context = build_context()

    return json.dumps(
        context,
        indent=2,
        default=str,
        ensure_ascii=False
    )


if __name__ == "__main__":

    context = build_context()

    print(build_context_text())

    print("\n--- Context Summary ---")

    print(
        "Database dialect:",
        context["database_dialect"]
    )

    print(
        "Tables:",
        len(context["table_definitions"])
    )

    print(
        "Relationships:",
        len(context["relationships"])
    )

    print(
        "Metrics:",
        len(context["metrics"])
    )

    print(
        "Business rules:",
        len(context["business_rules"])
    )

    print(
        "Context size:",
        len(build_context_text()),
        "characters"
    )
