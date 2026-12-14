
from .connection import get_connection


def discover_schema():

    with get_connection(read_only=True) as connection:

        rows = connection.execute("""
            SELECT
                table_name,
                column_name,
                data_type,
                is_nullable
            FROM information_schema.columns
            WHERE table_schema = 'main'
            ORDER BY table_name, ordinal_position
        """).fetchall()

        schema = {}

        for table, column, data_type, nullable in rows:

            if table not in schema:
                schema[table] = []

            schema[table].append({
                "column": column,
                "type": data_type,
                "nullable": nullable == "YES"
            })

        return {
            "total_tables": len(schema),
            "tables": schema
        }


if __name__ == "__main__":

    import json

    print(json.dumps(discover_schema(), indent=4))
