from datetime import datetime
from src.dao import order_dao
from src.config import get_supabase

_sb = get_supabase()

class PaymentError(Exception):
    pass

def create_pending_payment(order_id: int, amount: float):
    """
    Called when an order is created → insert a pending payment record
    """
    resp = _sb.table("payments").insert({
        "order_id": order_id,
        "amount": amount,
        "status": "PENDING"
    }).execute()
    return resp.data[0] if resp.data else None

def process_payment(order_id: int, method: str):
    """
    Mark payment as paid and complete the order.
    """
    # check order exists
    order = order_dao.get_order_details(order_id)
    if not order:
        raise PaymentError(f"Order {order_id} not found")

    # update payment
    resp = _sb.table("payments").update({
        "method": method,
        "status": "PAID",
        "paid_at": datetime.utcnow().isoformat()
    }).eq("order_id", order_id).execute()

    if not resp.data:
        raise PaymentError("Payment record not found")

    # update order
    order_dao.update_order_status(order_id, "COMPLETED")

    return resp.data[0]

def refund_payment(order_id: int):
    """
    Mark payment as refunded if order is cancelled.
    """
    resp = _sb.table("payments").update({
        "status": "REFUNDED"
    }).eq("order_id", order_id).execute()

    if not resp.data:
        raise PaymentError("Payment record not found")

    order_dao.update_order_status(order_id, "CANCELLED")

    return resp.data[0]

def get_payment(order_id: int):
    resp = _sb.table("payments").select("*").eq("order_id", order_id).limit(1).execute()
    return resp.data[0] if resp.data else None
