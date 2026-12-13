from __future__ import annotations

from typing import NotRequired, TypedDict

from .models import Order


class OrderSummaryPayload(TypedDict):
    """TypedDict для передачі/експорту зведення про замовлення."""

    order_id: int
    customer_name: str
    items_count: int
    total_amount: float
    currency: str
    is_paid: bool
    note: NotRequired[str]


def build_order_summary(order: Order, note: str | None = None) -> OrderSummaryPayload:
    total = order.total_amount() if len(order.items) > 0 else order.total_amount()
    payload: OrderSummaryPayload = {
        "order_id": order.id,
        "customer_name": order.customer_name,
        "items_count": len(order.items),
        "total_amount": total.amount,
        "currency": total.currency,
        "is_paid": order.is_paid,
    }
    if note is not None:
        payload["note"] = note
    return payload