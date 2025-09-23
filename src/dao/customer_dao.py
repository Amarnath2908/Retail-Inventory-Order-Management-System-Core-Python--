from typing import Optional, List, Dict
from src.config import get_supabase

_sb = get_supabase()  

class CustomerError(Exception):
    pass

def create_customer(name: str, email: str, phone: str, city: Optional[str] = None) -> Dict:
    if get_customer_by_email(email):
        raise CustomerError(f"Email already exists: {email}")
    
    payload = {"name": name, "email": email, "phone": phone, "city": city}
    _sb.table("customers").insert(payload).execute()
    
    return get_customer_by_email(email)

def get_customer_by_id(cust_id: int) -> Optional[Dict]:
    resp = _sb.table("customers").select("*").eq("cust_id", cust_id).limit(1).execute()
    return resp.data[0] if resp.data else None

def get_customer_by_email(email: str) -> Optional[Dict]:
    resp = _sb.table("customers").select("*").eq("email", email).limit(1).execute()
    return resp.data[0] if resp.data else None

def update_customer(cust_id: int, fields: Dict) -> Optional[Dict]:
    allowed_fields = {"phone", "city"}
    fields = {k: v for k, v in fields.items() if k in allowed_fields}
    if not fields:
        raise CustomerError("Only phone or city can be updated")
    
    _sb.table("customers").update(fields).eq("cust_id", cust_id).execute()
    return get_customer_by_id(cust_id)

def delete_customer(cust_id: int) -> Optional[Dict]:
    # Check if customer has orders
    resp_orders = _sb.table("orders").select("*").eq("customer_id", cust_id).limit(1).execute()
    if resp_orders.data:
        raise CustomerError("Cannot delete customer with existing orders")
    
    row = get_customer_by_id(cust_id)
    if row:
        _sb.table("customers").delete().eq("cust_id", cust_id).execute()
    return row

def list_customers(limit: int = 100) -> List[Dict]:
    resp = _sb.table("customers").select("*").order("cust_id", desc=False).limit(limit).execute()
    return resp.data or []

def search_customers(email: Optional[str] = None, city: Optional[str] = None) -> List[Dict]:
    q = _sb.table("customers").select("*")
    if email:
        q = q.ilike("email", f"%{email}%")
    if city:
        q = q.ilike("city", f"%{city}%")
    resp = q.execute()
    return resp.data or []
