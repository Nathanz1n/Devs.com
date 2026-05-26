import json
from datetime import datetime
from pathlib import Path

CARTS_FILE = Path(__file__).parent / "carts.json"

if not CARTS_FILE.exists():
    CARTS_FILE.write_text('{"carts": []}', encoding="utf-8")


def _load():
    with open(CARTS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def _save(data):
    with open(CARTS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def get_all_carts():
    return _load()["carts"]


def get_user_carts(username: str):
    return [c for c in get_all_carts() if c["owner"] == username]


def add_cart(name: str, ip: str, owner: str) -> dict:
    data = _load()
    for c in data["carts"]:
        if c["name"].lower() == name.lower() and c["owner"] == owner:
            return {"ok": False, "msg": "Já existe um carrinho com esse nome."}
    cart = {
        "id": len(data["carts"]) + 1,
        "name": name,
        "ip": ip,
        "owner": owner,
        "connected": False,
        "created_at": datetime.now().isoformat(),
        "last_seen": None,
        "telemetry": {},
    }
    data["carts"].append(cart)
    _save(data)
    return {"ok": True, "msg": "Carrinho cadastrado!", "cart": cart}


def update_cart_status(cart_id: int, connected: bool, telemetry: dict = None):
    data = _load()
    for c in data["carts"]:
        if c["id"] == cart_id:
            c["connected"] = connected
            c["last_seen"] = datetime.now().isoformat()
            if telemetry:
                c["telemetry"] = telemetry
            break
    _save(data)


def delete_cart(cart_id: int, owner: str) -> dict:
    data = _load()
    before = len(data["carts"])
    data["carts"] = [c for c in data["carts"] if not (c["id"] == cart_id and c["owner"] == owner)]
    if len(data["carts"]) < before:
        _save(data)
        return {"ok": True, "msg": "Carrinho removido."}
    return {"ok": False, "msg": "Carrinho não encontrado."}
