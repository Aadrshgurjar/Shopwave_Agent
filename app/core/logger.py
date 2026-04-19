import json
import os
from datetime import datetime

LOG_DIR = "logs"
LOG_FILE = os.path.join(LOG_DIR, "logs.json")

def ensure_log_file():
    if not os.path.exists(LOG_DIR):
        os.makedirs(LOG_DIR)

    if not os.path.exists(LOG_FILE):
        with open(LOG_FILE, "w") as f:
            json.dump([], f)

def log(ticket_id, action, status, data=None):
    ensure_log_file()

    entry = {
        "timestamp": datetime.utcnow().isoformat(),
        "ticket_id": ticket_id,
        "action": action,
        "status": status,
        "data": data
    }

    with open(LOG_FILE, "r+") as f:
        logs = json.load(f)
        logs.append(entry)
        f.seek(0)
        json.dump(logs, f, indent=2)