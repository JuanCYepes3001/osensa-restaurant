CONFIG_TOPIC = "restaurant/config"

ORDER_TOPIC_FILTER = "restaurant/table/+/order"


def table_state_topic(table_id: int) -> str:
    return f"restaurant/table/{table_id}/state"


def table_order_topic(table_id: int) -> str:
    return f"restaurant/table/{table_id}/order"
