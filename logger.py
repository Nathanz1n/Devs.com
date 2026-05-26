import json
from datetime import datetime
from pathlib import Path

LOGS_FILE = Path(__file__).parent / "logs.json"

if not LOGS_FILE.exists():
    LOGS_FILE.write_text('{"logs": []}', encoding="utf-8")


def _load():
    with open(LOGS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def _save(data):
    with open(LOGS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def add_log(username: str, cart_name: str, action: str, data: dict = None):
    logs = _load()
    entry = {
        "timestamp": datetime.now().isoformat(),
        "username": username,
        "cart": cart_name,
        "action": action,
        "data": data or {},
    }
    logs["logs"].append(entry)
    _save(logs)


def get_logs(username: str = None, cart_name: str = None, limit: int = 100):
    logs = _load()["logs"]
    if username:
        logs = [l for l in logs if l["username"] == username]
    if cart_name:
        logs = [l for l in logs if l["cart"] == cart_name]
    return list(reversed(logs))[:limit]
