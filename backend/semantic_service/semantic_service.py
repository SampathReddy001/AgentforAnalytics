
from pathlib import Path

import yaml

from data_service.schema_service import discover_schema


SEMANTIC_MODEL_PATH = (
    Path(__file__).resolve().parent / "semantic_model.yaml"
)


def load_semantic_model():

    with open(
        SEMANTIC_MODEL_PATH,
        "r",
        encoding="utf-8"
    ) as file:

        return yaml.safe_load(file)


def validate_semantic_model():

    model = load_semantic_model()
    schema = discover_schema()["tables"]

    errors = []

    actual_columns = {
        table: {
            column["column"]
            for column in columns
        }
        for table, columns in schema.items()
    }

    for table, definition in model["tables"].items():

        if table not in actual_columns:

            errors.append(f"Missing table: {table}")
            continue

        declared_columns = set(
            definition.get("columns", {})
        )

        declared_columns.update(
            definition.get("primary_key", [])
        )

        for column in declared_columns:

            if column not in actual_columns[table]:

                errors.append(
                    f"Missing column: {table}.{column}"
                )

    for relationship in model["relationships"]:

        for side in ["from", "to"]:

            table = relationship[f"{side}_table"]
            column = relationship[f"{side}_column"]

            if column not in actual_columns.get(table, set()):

                errors.append(
                    f"Invalid relationship: {table}.{column}"
                )

    for name, metric in model["metrics"].items():

        if metric["table"] not in actual_columns:

            errors.append(
                f"Invalid metric table: {name}"
            )

    return {
        "valid": len(errors) == 0,
        "tables": len(model["tables"]),
        "relationships": len(model["relationships"]),
        "metrics": len(model["metrics"]),
        "errors": errors
    }


def get_semantic_context():

    return {
        "semantic_model": load_semantic_model(),
        "database_schema": discover_schema()
    }


if __name__ == "__main__":

    import json

    print(
        json.dumps(
            validate_semantic_model(),
            indent=4
        )
    )
