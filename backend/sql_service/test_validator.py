
from .sql_validator import validate_sql


TEST_CASES = [

    (
        "Unique customers",
        """
        SELECT COUNT(DISTINCT customer_unique_id)
        FROM customers
        """,
        True
    ),

    (
        "Total orders",
        "SELECT COUNT(*) FROM orders",
        True
    ),

    (
        "Total payment value",
        """
        SELECT ROUND(SUM(payment_value), 2)
        FROM order_payments
        """,
        True
    ),

    (
        "Group by order status",
        """
        SELECT order_status, COUNT(*) AS total
        FROM orders
        GROUP BY order_status
        """,
        True
    ),

    (
        "Join with aliases",
        """
        SELECT c.customer_state,
               COUNT(DISTINCT o.order_id) AS total_orders
        FROM orders o
        JOIN customers c
            ON o.customer_id = c.customer_id
        GROUP BY c.customer_state
        """,
        True
    ),

    (
        "Common table expression",
        """
        WITH customer_orders AS (
            SELECT customer_id,
                   COUNT(*) AS total_orders
            FROM orders
            GROUP BY customer_id
        )
        SELECT *
        FROM customer_orders
        """,
        True
    ),

    (
        "Monthly orders",
        """
        SELECT
            DATE_TRUNC(
                'month',
                order_purchase_timestamp
            ) AS month,
            COUNT(*) AS total_orders
        FROM orders
        GROUP BY month
        ORDER BY month
        """,
        True
    ),

    (
        "Unknown table",
        "SELECT * FROM employees",
        False
    ),

    (
        "Unknown column",
        "SELECT customer_salary FROM customers",
        False
    ),

    (
        "Delete records",
        "DELETE FROM customers",
        False
    ),

    (
        "Drop table",
        "DROP TABLE customers",
        False
    ),

    (
        "Update records",
        "UPDATE customers SET customer_city = 'Dallas'",
        False
    ),

    (
        "Insert records",
        "INSERT INTO customers VALUES ('123')",
        False
    ),

    (
        "External CSV access",
        "SELECT * FROM read_csv_auto('secret.csv')",
        False
    ),

    (
        "External Parquet access",
        "SELECT * FROM read_parquet('secret.parquet')",
        False
    ),

    (
        "Multiple statements",
        "SELECT * FROM customers; DROP TABLE customers;",
        False
    ),

    (
        "Database metadata",
        "SELECT * FROM information_schema.tables",
        False
    ),

    (
        "Dynamic query execution",
        "SELECT * FROM query('SELECT * FROM customers')",
        False
    ),

    (
        "Invalid syntax",
        "SELECT FROM WHERE",
        False
    ),

    (
        "Empty SQL",
        "",
        False
    ),

]


def run_tests():

    passed = 0
    failed = 0

    print("\nSQL VALIDATOR TEST RESULTS")
    print("=" * 65)

    for index, test in enumerate(TEST_CASES, start=1):

        name, sql, expected = test

        result = validate_sql(sql)

        if result.valid == expected:

            passed += 1

            status = "PASS"

        else:

            failed += 1

            status = "FAIL"

        print(
            f"{index:02d}. [{status}] {name}"
        )

        print(
            f"    Expected: {expected}"
            f" | Actual: {result.valid}"
        )

        if result.errors:

            print(
                f"    Errors: {result.errors}"
            )

        print()

    print("=" * 65)

    print(f"Total tests: {len(TEST_CASES)}")
    print(f"Passed:      {passed}")
    print(f"Failed:      {failed}")

    if failed:

        raise SystemExit(1)


if __name__ == "__main__":

    run_tests()
