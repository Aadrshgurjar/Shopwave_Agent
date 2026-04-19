import json
import os

DLQ_FILE = "logs/failed_tickets.json"

def push_to_dlq(ticket, reason):
    if not os.path.exists("logs"):
        os.makedirs("logs")

    if not os.path.exists(DLQ_FILE):
        with open(DLQ_FILE, "w") as f:
            json.dump([], f)

    with open(DLQ_FILE, "r+") as f:
        data = json.load(f)
        data.append({
            "ticket": ticket,
            "reason": reason
        })
        f.seek(0)
        json.dump(data, f, indent=2)