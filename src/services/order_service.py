# src/services/order_service.py
from typing import List, Dict
from src.dao import order_dao

class OrderServiceError(Exception):
    pass

def create_order(customer_id: int, items: List[Dict]) -> Dict:
    try:
        return order_dao.create_order(customer_id, items)
    except Exception as e:
        raise OrderServiceError(str(e))

def get_order_details(order_id: int) -> Dict:
    try:
        return order_dao.get_order_details(order_id)
    except Exception as e:
        raise OrderServiceError(str(e))

def list_orders_of_customer(customer_id: int) -> List[Dict]:
    try:
        return order_dao.list_orders_of_customer(customer_id)
    except Exception as e:
        raise OrderServiceError(str(e))

def cancel_order(order_id: int) -> Dict:
    try:
        return order_dao.cancel_order(order_id)
    except Exception as e:
        raise OrderServiceError(str(e))

def complete_order(order_id: int) -> Dict:
    try:
        return order_dao.complete_order(order_id)
    except Exception as e:
        raise OrderServiceError(str(e))
