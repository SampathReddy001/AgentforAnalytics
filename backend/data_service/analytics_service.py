
from datetime import datetime, timezone

from .connection import get_connection


def get_sales_metrics():

    with get_connection(read_only=True) as connection:

        result = connection.execute("""
            SELECT
                (
                    SELECT COUNT(DISTINCT order_id)
                    FROM orders
                ) AS total_orders,

                (
                    SELECT COALESCE(SUM(payment_value), 0)
                    FROM order_payments
                ) AS total_payments,

                (
                    SELECT COUNT(DISTINCT customer_unique_id)
                    FROM customers
                ) AS total_customers,

                (
                    SELECT COUNT(DISTINCT product_id)
                    FROM products
                ) AS total_products
        """).fetchone()

        return {
            "revenue": f"R$ {result[1]:,.2f}",
            "orders": f"{result[0]:,}",
            "customers": f"{result[2]:,}",
            "products": f"{result[3]:,}",
            "last_updated": datetime.now(
                timezone.utc
            ).isoformat()
        }


if __name__ == "__main__":
    print(get_sales_metrics())
