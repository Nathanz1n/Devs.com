"""
Comunicação TCP com o ESP32.
Suporta movimentos simples e diagonais.

Comandos:
  'w' = frente
  's' = ré  
  'a' = esquerda
  'd' = direita
  'p' = parar
  'e' = frente + esquerda (diagonal)
  'r' = frente + direita  (diagonal)
  'z' = ré + esquerda     (diagonal)
  'x' = ré + direita      (diagonal)
"""

import socket

# Mapa de combinações de teclas para comandos
COMBO_MAP = {
    frozenset(['w', 'a']): 'e',  # frente + esquerda
    frozenset(['w', 'd']): 'r',  # frente + direita
    frozenset(['s', 'a']): 'z',  # ré + esquerda
    frozenset(['s', 'd']): 'x',  # ré + direita
}

KEY_COMMANDS = {
    "w":    {"cmd": "move", "dir": "forward"},
    "s":    {"cmd": "move", "dir": "backward"},
    "a":    {"cmd": "move", "dir": "left"},
    "d":    {"cmd": "move", "dir": "right"},
    "stop": {"cmd": "stop"},
}

CMD_TO_CHAR = {
    "forward":  "w",
    "backward": "s",
    "left":     "a",
    "right":    "d",
    "stop":     "p",
}


def run_command(ip: str, command: dict, port: int = 5000, timeout: float = 3.0) -> dict:
    """Envia comando para o ESP32 via TCP."""
    if command.get("cmd") == "stop":
        char = "p"
    elif command.get("cmd") == "move":
        char = CMD_TO_CHAR.get(command.get("dir", ""), "p")
    elif command.get("cmd") == "ping":
        char = "p"
    elif command.get("cmd") == "diagonal":
        char = command.get("char", "p")
    else:
        char = "p"

    return _send(ip, port, char, timeout)


def run_diagonal(ip: str, keys: set, port: int = 5000) -> dict:
    """Envia comando diagonal baseado nas teclas pressionadas simultaneamente."""
    combo = frozenset(keys)
    char  = COMBO_MAP.get(combo)
    if char:
        return _send(ip, port, char)
    # Se não é diagonal, usa a primeira tecla
    if 'w' in keys: return _send(ip, port, 'w')
    if 's' in keys: return _send(ip, port, 's')
    if 'a' in keys: return _send(ip, port, 'a')
    if 'd' in keys: return _send(ip, port, 'd')
    return _send(ip, port, 'p')


def ping_sync(ip: str, port: int = 5000) -> bool:
    result = _send(ip, port, 'p', timeout=2.0)
    return result["ok"]


def _send(ip: str, port: int, char: str, timeout: float = 3.0) -> dict:
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(timeout)
            s.connect((ip, port))
            s.sendall(char.encode())
            try:
                resp = s.recv(1024).decode().strip()
            except Exception:
                resp = '{"status":"ok"}'
        return {"ok": True, "response": resp, "msg": "OK"}
    except socket.timeout:
        return {"ok": False, "response": None, "msg": "Timeout"}
    except ConnectionRefusedError:
        return {"ok": False, "response": None, "msg": "Conexão recusada"}
    except Exception as e:
        return {"ok": False, "response": None, "msg": str(e)}
