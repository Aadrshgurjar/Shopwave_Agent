from .tool_utils import simulate_failure

def issue_refund(order_id, amount):
    simulate_failure()
    return {"status": "refund_done", "amount": amount}

def send_reply(ticket_id, message):
    simulate_failure()
    return {"status": "sent", "msg": message}

def escalate(ticket_id, summary, priority):
    return {"status": "escalated", "priority": priority}