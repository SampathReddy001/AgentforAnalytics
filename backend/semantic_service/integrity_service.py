
from data_service.connection import get_connection
from .semantic_service import load_semantic_model


def quote_identifier(name):
    return '"' + name.replace('"', '""') + '"'


def validate_integrity():

    model = load_semantic_model()

    report = {
        "primary_keys": [],
        "relationships": [],
        "metrics": []
    }

    with get_connection(read_only=True) as connection:

        # 1. Validate primary keys

        for table, definition in model["tables"].items():

            keys = definition.get("primary_key", [])

            if not keys:
                continue

            table_sql = quote_identifier(table)

            key_columns = ", ".join(
                quote_identifier(key) for key in keys
            )

            null_condition = " OR ".join(
                f"{quote_identifier(key)} IS NULL"
                for key in keys
            )

            duplicate_groups = connection.execute(f"""
                SELECT COUNT(*)
                FROM (
                    SELECT {key_columns}
                    FROM {table_sql}
                    GROUP BY {key_columns}
                    HAVING COUNT(*) > 1
                ) AS duplicates
            """).fetchone()[0]

            null_records = connection.execute(f"""
                SELECT COUNT(*)
                FROM {table_sql}
                WHERE {null_condition}
            """).fetchone()[0]

            report["primary_keys"].append({
                "table": table,
                "columns": keys,
                "duplicate_groups": duplicate_groups,
                "null_records": null_records,
                "valid": (
                    duplicate_groups == 0
                    and null_records == 0
                )
            })

        # 2. Validate relationships

        for relationship in model["relationships"]:

            source = quote_identifier(
                relationship["from_table"]
            )

            target = quote_identifier(
                relationship["to_table"]
            )

            source_column = quote_identifier(
                relationship["from_column"]
            )

            target_column = quote_identifier(
                relationship["to_column"]
            )

            orphan_records = connection.execute(f"""
                SELECT COUNT(*)
                FROM {source} AS s
                WHERE s.{source_column} IS NOT NULL
                AND NOT EXISTS (
                    SELECT 1
                    FROM {target} AS t
                    WHERE t.{target_column}
                        = s.{source_column}
                )
            """).fetchone()[0]

            duplicate_target_keys = connection.execute(f"""
                SELECT COUNT(*)
                FROM (
                    SELECT {target_column}
                    FROM {target}
                    WHERE {target_column} IS NOT NULL
                    GROUP BY {target_column}
                    HAVING COUNT(*) > 1
                ) AS duplicates
            """).fetchone()[0]

            null_foreign_keys = connection.execute(f"""
                SELECT COUNT(*)
                FROM {source}
                WHERE {source_column} IS NULL
            """).fetchone()[0]

            report["relationships"].append({
                "from": (
                    relationship["from_table"] + "."
                    + relationship["from_column"]
                ),
                "to": (
                    relationship["to_table"] + "."
                    + relationship["to_column"]
                ),
                "cardinality": relationship["cardinality"],
                "orphan_records": orphan_records,
                "duplicate_target_keys": duplicate_target_keys,
                "null_foreign_keys": null_foreign_keys,
                "valid": (
                    orphan_records == 0
                    and duplicate_target_keys == 0
                )
            })

        # 3. Validate metric expressions

        for name, metric in model["metrics"].items():

            table = quote_identifier(metric["table"])
            expression = metric["expression"]

            try:

                value = connection.execute(f"""
                    SELECT {expression}
                    FROM {table}
                """).fetchone()[0]

                report["metrics"].append({
                    "name": name,
                    "value": value,
                    "valid": True
                })

            except Exception as error:

                report["metrics"].append({
                    "name": name,
                    "error": str(error),
                    "valid": False
                })

    checks = (
        report["primary_keys"]
        + report["relationships"]
        + report["metrics"]
    )

    report["summary"] = {
        "total_checks": len(checks),
        "passed": sum(check["valid"] for check in checks),
        "failed": sum(not check["valid"] for check in checks),
        "valid": all(check["valid"] for check in checks)
    }

    return report


if __name__ == "__main__":

    import json

    print(
        json.dumps(
            validate_integrity(),
            indent=4,
            default=str
        )
    )
