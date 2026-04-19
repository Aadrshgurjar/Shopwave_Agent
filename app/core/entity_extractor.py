import re

def extract_entities(ticket):
    text = (ticket.get("body","") + " " + ticket.get("subject","")).lower()

    # Match ord-1001 OR just 1001
    match = re.findall(r'ord-\d+|\b\d{3,}\b', text)

    order_id = None

    if match:
        val = match[0]

        # FIX: normalize correctly
        if val.startswith("ord-"):
            val = val.upper()        # ord-1001 → ORD-1001
        else:
            val = f"ORD-{val}"       # 1001 → ORD-1001

        order_id = val

    return {
        "order_id": order_id,
        "needs_clarification": order_id is None
    }