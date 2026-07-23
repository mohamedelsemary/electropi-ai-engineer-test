
from livekit.agents import RunContext, function_tool
from section_1_livekit.database import fetch_order_from_db, cancel_order_in_db

@function_tool
async def get_order_status(context: RunContext, order_id: str) -> str:
    """Look up the current status of a food delivery order by its order ID.

    Args:
        order_id: The order identifier, e.g. "A1001".
    """
    return fetch_order_from_db(order_id)

@function_tool
async def cancel_order(context: RunContext, order_id: str) -> str:
    """
    Cancel a pending food delivery order by its order ID, ONLY if the status is 'preparing'.
    Do NOT call this tool until you have explicitly asked the user for confirmation first.

    Args:
        order_id: The order identifier, e.g. "A1002".
    """
    return cancel_order_in_db(order_id)