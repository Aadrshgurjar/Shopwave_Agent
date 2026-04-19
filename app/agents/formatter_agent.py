"""
Formatter Agent - Clean console output formatting

Displays support ticket results in a professional, easy-to-read format.
"""


def print_clean_output(tid, context, decision, execution_time, reply=None):
    """
    Print formatted ticket result output.
    
    Args:
        tid: Ticket ID
        context: Customer context dict
        decision: Decision dict with action, confidence, reason
        execution_time: Execution time in seconds
        reply: Optional AI-generated reply message
    """
    customer = context.get("customer", {})
    order = context.get("order", {})

    # Extract data safely
    name = customer.get("name", "Unknown") if customer else "Unknown"
    order_id = order.get("order_id", "N/A") if order else "N/A"
    amount = order.get("amount", 0) if order else 0
    
    # Get decision details
    action = decision.get("action", "unknown")
    confidence = decision.get("confidence", 0.0)
    reason = decision.get("reason", "N/A")
    
    # Map action to display text
    action_map = {
        "refund": "💰 REFUND",
        "cancel": "❌ CANCEL",
        "warranty": "⚠️ WARRANTY",
        "exchange": "🔄 EXCHANGE",
        "clarify": "❓ CLARIFICATION",
        "already_refunded": "⏸️ ALREADY REFUNDED",
        "error": "💥 ERROR"
    }
    
    action_text = action_map.get(action, f"📌 {action.upper()}")
    
    # Print formatted header
    print("\n" + "━" * 60)
    print(f"🎫 Ticket ID: {tid}")
    print(f"📊 Action: {action_text}")
    print(f"🎯 Confidence: {confidence * 100:.0f}%")
    print(f"📝 Reason: {reason}")
    print()
    
    # Print order details if available
    if order:
        print(f"📦 Order ID: {order_id}")
        if amount > 0:
            print(f"💰 Amount: ${amount:.2f}")
    
    # Print customer name
    if customer:
        print(f"👤 Customer: {name}")
        if customer.get("tier") == "vip":
            print(f"⭐ Status: VIP Customer")
    
    print()
    
    # Print AI-generated reply if available
    if reply:
        print(f"📨 Response to Customer:")
        print(f"   \"{reply}\"")
        print()
    
    # Print execution time
    print(f"⏱️  Processed in {execution_time:.2f}s")
    print("━" * 60 + "\n")
