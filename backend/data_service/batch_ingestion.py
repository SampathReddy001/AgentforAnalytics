
from .ingestion import ingest_file, RAW_DATA_DIR


DATASETS = {
    "olist_customers_dataset": "customers",
    "olist_geolocation_dataset": "geolocation",
    "olist_order_items_dataset": "order_items",
    "olist_order_payments_dataset": "order_payments",
    "olist_order_reviews_dataset": "order_reviews",
    "olist_orders_dataset": "orders",
    "olist_products_dataset": "products",
    "olist_sellers_dataset": "sellers",
    "product_category_name_translation": "category_translation"
}

SUPPORTED_EXTENSIONS = {
    ".csv",
    ".xlsx",
    ".json",
    ".parquet"
}


def ingest_all_datasets():

    results = []

    for file_path in sorted(RAW_DATA_DIR.iterdir()):

        if not file_path.is_file():
            continue

        if file_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue

        table_name = DATASETS.get(file_path.stem.lower())

        if table_name is None:
            continue

        print(f"\nIngesting: {file_path.name}")

        try:
            result = ingest_file(
                file_name=file_path.name,
                table_name=table_name
            )

            results.append(result)

            print(f"Table: {table_name}")
            print(f"Rows: {result['rows']}")
            print(f"Columns: {len(result['columns'])}")
            print("Status: Success")

        except Exception as error:

            print(f"Status: Failed - {error}")

    loaded_tables = {result["table"] for result in results}

    missing_tables = set(DATASETS.values()) - loaded_tables

    print("\n----- Ingestion Summary -----")
    print(f"Successfully loaded: {len(results)} datasets")

    if missing_tables:
        print(f"Missing or failed: {sorted(missing_tables)}")

    return results


if __name__ == "__main__":
    ingest_all_datasets()
