"""Agent tools for the Starbucks barista."""

from typing import Any

from langchain_core.tools import tool

from db.session import get_async_session
from models.order import OrderModel


@tool
async def create_order(drinks: list[dict[str, Any]], thread_id: str) -> str:
    """
    Create a new order with the specified drinks and save it to the database.
    
    Call this tool when the customer has confirmed their complete order.
    
    Args:
        drinks: List of drink specifications. Each drink should have:
            - drink: The type of drink (e.g., "latte", "cappuccino")
            - size: The size (e.g., "tall", "grande", "venti")
            - milk: Optional milk type (e.g., "oat", "almond")
            - syrup: Optional syrup flavor (e.g., "vanilla", "caramel")
            - sweetener: Optional sweetener (e.g., "sugar", "stevia")
            - topping: Optional topping (e.g., "whipped_cream")
            - quantity: Number of this drink (default 1)
        thread_id: The conversation thread ID for this order
    
    Returns:
        A confirmation message with the order ID
    """
    async with get_async_session() as session:
        order = OrderModel(
            thread_id=thread_id,
            order_details={"drinks": drinks}
        )
        session.add(order)
        await session.flush()
        order_id = str(order.id)
    
    # Format a nice confirmation message
    drink_summary = []
    for drink in drinks:
        qty = drink.get("quantity", 1)
        size = drink.get("size", "")
        milk = drink.get("milk", "")
        syrup = drink.get("syrup", "")
        drink_type = drink.get("drink", "")
        
        parts = []
        if qty > 1:
            parts.append(f"{qty}x")
        parts.append(size)
        if milk:
            parts.append(milk)
        if syrup:
            parts.append(syrup)
        parts.append(drink_type)
        
        drink_summary.append(" ".join(filter(None, parts)))
    
    drinks_text = ", ".join(drink_summary)
    
    return f"Order created successfully! Order ID: {order_id}. Your order: {drinks_text}. It will be ready shortly!"

