import json
import bcrypt
import random
import string
from datetime import datetime, timedelta
from pathlib import Path
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import config

USERS_FILE = Path(__file__).parent / "users.json"

# Cria arquivo se não existir
if not USERS_FILE.exists():
    USERS_FILE.write_text('{"users": []}', encoding="utf-8")


# ─── JSON helpers ────────────────────────────────────────────
def _load_users():
    with open(USERS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def _save_users(data):
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


# ─── Cadastro ────────────────────────────────────────────────
def register_user(username: str, email: str, password: str) -> dict:
    """Cadastra novo usuário. Retorna {'ok': bool, 'msg': str}."""
    data = _load_users()

    # Validações
    for u in data["users"]:
        if u["username"].lower() == username.lower():
            return {"ok": False, "msg": "Nome de usuário já cadastrado."}
        if u["email"].lower() == email.lower():
            return {"ok": False, "msg": "E-mail já cadastrado."}

    hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    new_user = {
        "id": len(data["users"]) + 1,
        "username": username,
        "email": email,
        "password_hash": hashed,
        "created_at": datetime.now().isoformat(),
        "reset_code": None,
        "reset_expiry": None,
    }
    data["users"].append(new_user)
    _save_users(data)
    return {"ok": True, "msg": "Usuário cadastrado com sucesso!"}


# ─── Login ───────────────────────────────────────────────────
def login_user(username: str, password: str) -> dict:
    """Autentica usuário. Retorna {'ok': bool, 'msg': str, 'user': dict|None}."""
    data = _load_users()
    for u in data["users"]:
        if u["username"].lower() == username.lower():
            if bcrypt.checkpw(password.encode(), u["password_hash"].encode()):
                return {"ok": True, "msg": "Login realizado!", "user": u}
            else:
                return {"ok": False, "msg": "Senha incorreta.", "user": None}
    return {"ok": False, "msg": "Usuário não encontrado.", "user": None}


# ─── Recuperação de senha ─────────────────────────────────────
def _generate_code(length=6) -> str:
    return "".join(random.choices(string.digits, k=length))


def send_reset_code(email: str) -> dict:
    """Gera código e envia por e-mail. Retorna {'ok': bool, 'msg': str}."""
    data = _load_users()
    user = next((u for u in data["users"] if u["email"].lower() == email.lower()), None)
    if not user:
        return {"ok": False, "msg": "E-mail não encontrado."}

    code = _generate_code()
    expiry = (datetime.now() + timedelta(minutes=config.RESET_CODE_EXPIRY_MINUTES)).isoformat()
    user["reset_code"] = code
    user["reset_expiry"] = expiry
    _save_users(data)

    # Envio do e-mail
    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = f"[{config.APP_NAME}] Código de recuperação de senha"
        msg["From"] = config.EMAIL_SENDER
        msg["To"] = email

        html_body = f"""
        <html><body style="font-family:Arial,sans-serif;background:#0f0f1a;color:#e0e0e0;padding:30px;">
          <div style="max-width:480px;margin:auto;background:#1a1a2e;border-radius:12px;padding:32px;border:1px solid #00d4ff33;">
            <h2 style="color:#00d4ff;margin-top:0;">🔐 Recuperação de Senha</h2>
            <p>Olá, <strong>{user['username']}</strong>!</p>
            <p>Seu código de recuperação é:</p>
            <div style="background:#0d0d1a;border:2px dashed #00d4ff;border-radius:8px;padding:20px;text-align:center;margin:20px 0;">
              <span style="font-size:36px;font-weight:bold;letter-spacing:8px;color:#00d4ff;">{code}</span>
            </div>
            <p style="color:#888;font-size:13px;">Este código expira em <strong>{config.RESET_CODE_EXPIRY_MINUTES} minutos</strong>.</p>
            <p style="color:#888;font-size:13px;">Se você não solicitou isso, ignore este e-mail.</p>
          </div>
        </body></html>
        """
        msg.attach(MIMEText(html_body, "html"))

        with smtplib.SMTP(config.SMTP_SERVER, config.SMTP_PORT) as server:
            server.starttls()
            server.login(config.EMAIL_SENDER, config.EMAIL_PASSWORD)
            server.sendmail(config.EMAIL_SENDER, email, msg.as_string())

        return {"ok": True, "msg": f"Código enviado para {email}"}
    except Exception as e:
        return {"ok": False, "msg": f"Erro ao enviar e-mail: {e}"}


def verify_reset_code(email: str, code: str) -> dict:
    data = _load_users()
    user = next((u for u in data["users"] if u["email"].lower() == email.lower()), None)
    if not user:
        return {"ok": False, "msg": "E-mail não encontrado."}
    if user.get("reset_code") != code:
        return {"ok": False, "msg": "Código inválido."}
    if datetime.now() > datetime.fromisoformat(user["reset_expiry"]):
        return {"ok": False, "msg": "Código expirado. Solicite um novo."}
    return {"ok": True, "msg": "Código válido!"}


def reset_password(email: str, new_password: str) -> dict:
    data = _load_users()
    user = next((u for u in data["users"] if u["email"].lower() == email.lower()), None)
    if not user:
        return {"ok": False, "msg": "Usuário não encontrado."}
    user["password_hash"] = bcrypt.hashpw(new_password.encode(), bcrypt.gensalt()).decode()
    user["reset_code"] = None
    user["reset_expiry"] = None
    _save_users(data)
    return {"ok": True, "msg": "Senha redefinida com sucesso!"}
