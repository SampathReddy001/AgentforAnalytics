
from data_service.analytics_service import get_sales_metrics


SURFACE_ID = "analytics-demo"


def create_demo_surface():

    return [
        {
            "version": "1.0",
            "createSurface": {
                "surfaceId": SURFACE_ID,
                "catalogId": (
                    "https://a2ui.org/specification/"
                    "v1_0/catalogs/basic/catalog.json"
                )
            }
        },
        {
            "version": "1.0",
            "updateComponents": {
                "surfaceId": SURFACE_ID,
                "components": [
                    {
                        "id": "root",
                        "component": "Card",
                        "child": "layout"
                    },
                    {
                        "id": "layout",
                        "component": "Column",
                        "children": [
                            "heading",
                            "revenue_label",
                            "revenue_value",
                            "orders_label",
                            "orders_value",
                            "customers_label",
                            "customers_value",
                            "products_label",
                            "products_value",
                            "updated_label",
                            "updated_value",
                            "refresh_button"
                        ]
                    },
                    {
                        "id": "heading",
                        "component": "Text",
                        "text": "Olist E-Commerce Analytics"
                    },
                    {
                        "id": "revenue_label",
                        "component": "Text",
                        "text": "Total Payment Value"
                    },
                    {
                        "id": "revenue_value",
                        "component": "Text",
                        "text": {"@path": "/revenue"}
                    },
                    {
                        "id": "orders_label",
                        "component": "Text",
                        "text": "Total Orders"
                    },
                    {
                        "id": "orders_value",
                        "component": "Text",
                        "text": {"@path": "/orders"}
                    },
                    {
                        "id": "customers_label",
                        "component": "Text",
                        "text": "Unique Customers"
                    },
                    {
                        "id": "customers_value",
                        "component": "Text",
                        "text": {"@path": "/customers"}
                    },
                    {
                        "id": "products_label",
                        "component": "Text",
                        "text": "Total Products"
                    },
                    {
                        "id": "products_value",
                        "component": "Text",
                        "text": {"@path": "/products"}
                    },
                    {
                        "id": "updated_label",
                        "component": "Text",
                        "text": "Last Queried (UTC)"
                    },
                    {
                        "id": "updated_value",
                        "component": "Text",
                        "text": {"@path": "/last_updated"}
                    },
                    {
                        "id": "refresh_button",
                        "component": "Button",
                        "child": "refresh_button_label",
                        "variant": "primary",
                        "action": {
                            "event": {
                                "name": "refresh_data",
                                "context": {}
                            }
                        }
                    },
                    {
                        "id": "refresh_button_label",
                        "component": "Text",
                        "text": "Refresh Data"
                    }
                ]
            }
        },
        {
            "version": "1.0",
            "updateDataModel": {
                "surfaceId": SURFACE_ID,
                "path": "/",
                "value": get_sales_metrics()
            }
        }
    ]


def update_demo_surface():

    return [
        {
            "version": "1.0",
            "updateDataModel": {
                "surfaceId": SURFACE_ID,
                "path": "/",
                "value": get_sales_metrics()
            }
        }
    ]
