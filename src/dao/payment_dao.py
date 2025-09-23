# src/dao/payment_dao.py
from typing import Optional, Dict
from src.config import get_supabase

_sb = get_supabase()

def create_payment(order_id: int, amount: float) -> Optional[Dict]:
    payload = {"order_id": order_id, "amount": amount, "status": "PENDING"}
    _sb.table("payments").insert(payload).execute()
    resp = _sb.table("payments").select("*").eq("order_id", order_id).limit(1).execute()
    return resp.data[0] if resp.data else None

def get_payment_by_order(order_id: int) -> Optional[Dict]:
    resp = _sb.table("payments").select("*").eq("order_id", order_id).limit(1).execute()
    return resp.data[0] if resp.data else None

def update_payment(order_id: int, status: str, method: str | None = None) -> Optional[Dict]:
    payload = {"status": status}
    if method:
        payload["method"] = method
    if status == "PAID":
        from datetime import datetime
        payload["paid_at"] = datetime.utcnow().isoformat()
    _sb.table("payments").update(payload).eq("order_id", order_id).execute()
    resp = _sb.table("payments").select("*").eq("order_id", order_id).limit(1).execute()
    return resp.data[0] if resp.data else None
