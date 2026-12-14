
from pathlib import Path

import duckdb


PROJECT_ROOT = Path(__file__).resolve().parents[2]

WAREHOUSE_DIR = PROJECT_ROOT / "data" / "warehouse"

WAREHOUSE_DIR.mkdir(
    parents=True,
    exist_ok=True
)

DATABASE_PATH = WAREHOUSE_DIR / "analytics.duckdb"


def get_connection(read_only: bool = False):

    return duckdb.connect(
        database=str(DATABASE_PATH),
        read_only=read_only
    )


def test_connection():

    with get_connection() as connection:

        result = connection.execute(
            "SELECT version()"
        ).fetchone()

        return {
            "status": "connected",
            "engine": "DuckDB",
            "version": result[0],
            "database": str(DATABASE_PATH)
        }


if __name__ == "__main__":
    print(test_connection())
