
from pathlib import Path

import yaml

from data_service.connection import get_connection


QUERIES_PATH = (
    Path(__file__).resolve().parent
    / "verified_queries.yaml"
)


def load_verified_queries():

    with open(
        QUERIES_PATH,
        "r",
        encoding="utf-8"
    ) as file:

        return yaml.safe_load(file)["queries"]


def validate_queries():

    queries = load_verified_queries()

    results = []

    with get_connection(read_only=True) as connection:

        for query in queries:

            try:

                result = connection.execute(query["sql"])

                columns = [
                    column[0]
                    for column in result.description
                ]

                sample_rows = result.fetchmany(5)

                results.append({
                    "id": query["id"],
                    "question": query["question"],
                    "valid": True,
                    "columns": columns,
                    "sample_rows": sample_rows
                })

            except Exception as error:

                results.append({
                    "id": query["id"],
                    "question": query["question"],
                    "valid": False,
                    "error": str(error)
                })

    return {
        "total_queries": len(results),
        "passed": sum(item["valid"] for item in results),
        "failed": sum(not item["valid"] for item in results),
        "results": results
    }


if __name__ == "__main__":

    import json

    print(
        json.dumps(
            validate_queries(),
            indent=4,
            default=str
        )
    )
