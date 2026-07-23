# app/database.py

_ORDERS_DB = {
    "A1001": {"status": "out for delivery", "eta_minutes": 12},
    "A1002": {"status": "preparing", "eta_minutes": 25},
    "A1003": {"status": "delivered", "eta_minutes": 0},
}

def fetch_order_from_db(order_id: str) -> str:
    try:
        if not order_id:
            return "No order ID provided."

        clean_id = str(order_id).strip().upper()

        if clean_id.isdigit():
            clean_id = f"A{clean_id}"

        order = _ORDERS_DB.get(clean_id)

        if order is None:
            return f"No order found with ID '{order_id}'."

        return f"Order {clean_id} is currently '{order['status']}', with about {order['eta_minutes']} minute(s) remaining."
    except Exception as exc:
        
        return f"Order lookup failed due to an internal error: {exc}"



def cancel_order_in_db(order_id: str) -> str:
    """
    Cancel a pending food delivery order if it is still preparing.
    """
    try:
        if not order_id:
            return "Cancellation failed: No order ID provided."

        clean_id = str(order_id).strip().upper()

        if clean_id.isdigit():
            clean_id = f"A{clean_id}"

        order = _ORDERS_DB.get(clean_id)

        if order is None:
            return f"Cancellation failed: No order found with ID '{order_id}'."

        if order["status"] != "preparing":
            return (
                f"Cancellation failed: Order {clean_id} is already "
                f"'{order['status']}' and cannot be cancelled."
            )

        order["status"] = "cancelled"

        return (
            f"Success: Order {clean_id} has been successfully cancelled and refunded."
        )
    except Exception as exc:
        return f"Cancellation failed due to an internal error: {exc}"