
import re

import pandas as pd

from .connection import get_connection, PROJECT_ROOT


RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"

SUPPORTED_FORMATS = {
    ".csv",
    ".xlsx",
    ".json",
    ".parquet"
}


def ingest_file(file_name: str, table_name: str):

    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", table_name):
        raise ValueError("Invalid table name")

    file_path = (RAW_DATA_DIR / file_name).resolve()

    if not file_path.is_relative_to(RAW_DATA_DIR.resolve()):
        raise ValueError("Invalid file path")

    if not file_path.is_file():
        raise FileNotFoundError(f"File not found: {file_name}")

    extension = file_path.suffix.lower()

    if extension not in SUPPORTED_FORMATS:
        raise ValueError(f"Unsupported format: {extension}")

    with get_connection() as connection:

        if extension == ".csv":

            connection.execute(
                f'CREATE OR REPLACE TABLE "{table_name}" '
                "AS SELECT * FROM read_csv_auto(?)",
                [str(file_path)]
            )

        elif extension == ".parquet":

            connection.execute(
                f'CREATE OR REPLACE TABLE "{table_name}" '
                "AS SELECT * FROM read_parquet(?)",
                [str(file_path)]
            )

        elif extension == ".json":

            connection.execute(
                f'CREATE OR REPLACE TABLE "{table_name}" '
                "AS SELECT * FROM read_json_auto(?)",
                [str(file_path)]
            )

        elif extension == ".xlsx":

            dataframe = pd.read_excel(file_path)

            connection.register("source_data", dataframe)

            connection.execute(
                f'CREATE OR REPLACE TABLE "{table_name}" '
                "AS SELECT * FROM source_data"
            )

            connection.unregister("source_data")

        row_count = connection.execute(
            f'SELECT COUNT(*) FROM "{table_name}"'
        ).fetchone()[0]

        columns = connection.execute(
            f'DESCRIBE "{table_name}"'
        ).fetchall()

        return {
            "status": "success",
            "file": file_name,
            "table": table_name,
            "rows": row_count,
            "columns": [
                {
                    "name": column[0],
                    "type": column[1]
                }
                for column in columns
            ]
        }
