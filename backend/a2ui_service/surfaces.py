
def create_demo_surface():
    surface_id = "analytics-demo"

    return [
        {
            "version": "1.0",
            "createSurface": {
                "surfaceId": surface_id,
                "catalogId": (
                    "https://a2ui.org/specification/"
                    "v1_0/catalogs/basic/catalog.json"
                )
            }
        },
        {
            "version": "1.0",
            "updateComponents": {
                "surfaceId": surface_id,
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
                            "refresh_button"
                        ]
                    },
                    {
                        "id": "heading",
                        "component": "Text",
                        "text": "Sales Performance"
                    },
                    {
                        "id": "revenue_label",
                        "component": "Text",
                        "text": "Total Revenue"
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
                "surfaceId": surface_id,
                "path": "/",
                "value": {
                    "revenue": "$125,000",
                    "orders": "1,250"
                }
            }
        }
    ]


def update_demo_surface():
    return [
        {
            "version": "1.0",
            "updateDataModel": {
                "surfaceId": "analytics-demo",
                "path": "/",
                "value": {
                    "revenue": "$148,500",
                    "orders": "1,485"
                }
            }
        }
    ]
