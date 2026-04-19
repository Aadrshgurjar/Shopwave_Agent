import json
from .tool_utils import simulate_failure

customers = json.load(open("app/data/customers.json"))
orders = json.load(open("app/data/orders.json"))
products = json.load(open("app/data/products.json"))

def get_customer(email):
    simulate_failure()
    return next((c for c in customers if c["email"] == email), None)

def get_order(order_id):
    simulate_failure()
    return next((o for o in orders if order_id in o["order_id"]), None)

def get_product(product_id):
    simulate_failure()
    return next((p for p in products if p["product_id"] == product_id), None)

def check_refund_eligibility(order_id):
    simulate_failure()
    return {"eligible": True, "reason": "Within window"}

def search_knowledge_base(query):
    simulate_failure()
    return {"result": "Matched policy"}