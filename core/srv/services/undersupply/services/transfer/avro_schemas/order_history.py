order_history_schema = """{
    "type": "record",
    "namespace": "nevada.rn.operative",
    "name": "historyOrders",
    "fields": [
        {"name": "store", "type": "string"},
        {"name": "itemCode", "type": "string"},
        {"name": "order", "type": "string"},
        {"name": "supplierCode", "type": "string"},
        {
            "name": "rows",
            "type": {
                "type": "array",
                "items": {
                    "name": "Account",
                    "type": "record",
                    "fields": [
                        {"name": "store", "type": "string"},
                        {"name": "item", "type": "string"},
                        {"name": "itemCode", "type": "string"},
                        {"name": "order", "type": "string"},
                        {"name": "supplierCode", "type": "string"},
                        {"name": "supplier", "type": "string"},
                        {"name": "quantityOrdered", "type": "string", "logicalType": "decimal"},
                        {"name": "sumOrdered", "type": "string", "logicalType": "decimal"},
                        {"name": "quantityUnderdelivery", "type": "string", "logicalType": "decimal"},
                        {"name": "sumUnderdelivery", "type": "string", "logicalType": "decimal"},
                        {"name": "orderStatus", "type": "string"},
                        {"name": "receiptDate", "type": "string"},
                        {"name": "numberTtn", "type": "string"},
                        {"name": "documentDate", "type": "string"},
                        {"name": "reason", "type": "string"},
                        {"name": "supplierComment", "type": "string"},
                        {"name": "managerComment", "type": "string"},
                        {"name": "segment", "type": "string"},
                        {"name": "category", "type": "string"},
                        {"name": "family", "type": "string"},
                        {"name": "producer", "type": "string"},
                        {"name": "format", "type": "string"},
                        {"name": "city", "type": "string"}
                    ]
                }
            }
        }
    ]
}
"""
