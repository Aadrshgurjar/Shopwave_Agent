from datetime import datetime

def decide(context):
    order = context.get("order")

    # ✅ Safety
    if not order:
        return {"action": "clarify", "reason": "Missing order ID"}

    today = datetime.now().date()

    # handle missing deadline safely
    if order.get("return_deadline"):
        deadline = datetime.strptime(order["return_deadline"], "%Y-%m-%d").date()
    else:
        deadline = None

    notes = order.get("notes", "").lower()
    status = order.get("status")

    # ✅ 1. Already refunded
    if order.get("refund_status") == "refunded":
        return {"action": "clarify", "reason": "Already refunded"}

    # ✅ 2. Not delivered
    if status != "delivered":
        return {"action": "clarify", "reason": "Order not delivered"}

    # ✅ 3. Damaged / Wrong item
    if "damaged" in notes or "wrong" in notes:
        return {"action": "refund", "reason": "Damaged or wrong item"}

    # ✅ 4. Exchange request
    if "exchange" in notes:
        return {"action": "exchange", "reason": "Customer requested exchange"}

    # ✅ 5. Inside return window
    if deadline and today <= deadline:
        return {"action": "refund", "reason": "Within return window"}

    # ✅ 6. Warranty (outside window + defect)
    if deadline and today > deadline and "defect" in notes:
        return {"action": "warranty", "reason": "Defective outside return window"}

    # ✅ Default
    return {"action": "clarify", "reason": "Unclear request"}