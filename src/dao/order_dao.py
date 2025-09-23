# src/dao/order_dao.py
from typing import List, Dict, Optional
from src.dao import product_dao, customer_dao
from src.config import get_supabase

_sb = get_supabase()

class OrderError(Exception):
    pass

def create_order(customer_id: int, items: List[Dict]) -> Dict:
    # 1️⃣ Check customer exists
    customer = customer_dao.get_customer_by_id(customer_id)
    if not customer:
        raise OrderError(f"Customer {customer_id} does not exist")

    total_amount = 0
    # 2️⃣ Check stock and calculate total
    for item in items:
        prod_id = item["prod_id"]
        qty = item["quantity"]
        product = product_dao.get_product_by_id(prod_id)
        if not product:
            raise OrderError(f"Product {prod_id} does not exist")
        if (product.get("stock") or 0) < qty:
            raise OrderError(f"Not enough stock for product {prod_id}")
        item["price"] = float(product["price"])
        total_amount += item["price"] * qty

    # 3️⃣ Deduct stock
    for item in items:
        prod_id = item["prod_id"]
        qty = item["quantity"]
        product = product_dao.get_product_by_id(prod_id)
        new_stock = (product.get("stock") or 0) - qty
        product_dao.update_product(prod_id, {"stock": new_stock})

    # 4️⃣ Insert into orders table
    resp = _sb.table("orders").insert({
        "cust_id": customer_id,
        "total_amount": total_amount
    }).execute()
    order_id = resp.data[0]["order_id"]

    # 5️⃣ Insert into order_items table
    for item in items:
        _sb.table("order_items").insert({
            "order_id": order_id,
            "prod_id": item["prod_id"],
            "quantity": item["quantity"],
            "price": item["price"]
        }).execute()

    return get_order_details(order_id)

def get_order_details(order_id: int) -> Dict:
    # Fetch order
    resp_order = _sb.table("orders").select("*").eq("order_id", order_id).limit(1).execute()
    order = resp_order.data[0] if resp_order.data else None
    if not order:
        raise OrderError(f"Order {order_id} not found")

    # Fetch customer
    customer = customer_dao.get_customer_by_id(order["cust_id"])

    # Fetch items
    resp_items = _sb.table("order_items").select("*").eq("order_id", order_id).execute()
    items = resp_items.data or []

    return {
        "order": order,
        "customer": customer,
        "items": items
    }

def list_orders_of_customer(customer_id: int) -> List[Dict]:
    resp = _sb.table("orders").select("*").eq("cust_id", customer_id).execute()
    return resp.data or []

def cancel_order(order_id: int) -> Dict:
    order = _sb.table("orders").select("*").eq("order_id", order_id).limit(1).execute().data[0]
    if order["status"] != "PLACED":
        raise OrderError("Only orders with status PLACED can be cancelled")

    # Restore stock
    resp_items = _sb.table("order_items").select("*").eq("order_id", order_id).execute()
    for item in resp_items.data:
        product = product_dao.get_product_by_id(item["prod_id"])
        new_stock = (product.get("stock") or 0) + item["quantity"]
        product_dao.update_product(item["prod_id"], {"stock": new_stock})

    # Update order status
    _sb.table("orders").update({"status": "CANCELLED"}).eq("order_id", order_id).execute()
    return get_order_details(order_id)

def complete_order(order_id: int) -> Dict:
    order = _sb.table("orders").select("*").eq("order_id", order_id).limit(1).execute().data[0]
    if order["status"] != "PLACED":
        raise OrderError("Only orders with status PLACED can be completed")
    _sb.table("orders").update({"status": "COMPLETED"}).eq("order_id", order_id).execute()
    return get_order_details(order_id)
def get_order(order_id: int) -> Optional[Dict]:
    """
    Fetch a bare order row by ID (without customer or items).
    Used mainly for payment validation.
    """
    resp = _sb.table("orders").select("*").eq("order_id", order_id).limit(1).execute()
    return resp.data[0] if resp.data else None
def update_order_status(order_id: int, status: str) -> Dict:
    """
    Update an order's status and return the updated order details.
    """
    resp = _sb.table("orders").update({"status": status}).eq("order_id", order_id).execute()
    if not resp.data:
        raise OrderError(f"Failed to update status for order {order_id}")
    return get_order_details(order_id)


