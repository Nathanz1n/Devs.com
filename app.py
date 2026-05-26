"""
RobotDash — Ponto de entrada principal
Execute com: streamlit run app.py
"""

import streamlit as st
import threading
import socket
import time
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from pathlib import Path
from auth import register_user, login_user, send_reset_code, verify_reset_code, reset_password

# ─── Proxy TCP com conexão persistente ───────────────────────
_connections = {}  # ip -> socket persistente
_conn_lock   = threading.Lock()

def _get_socket(ip, port=5000):
    """Retorna socket existente ou cria um novo."""
    key = f"{ip}:{port}"
    with _conn_lock:
        s = _connections.get(key)
        if s:
            return s, key
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(0.5)
            s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)  # desativa Nagle
            s.connect((ip, port))
            _connections[key] = s
            return s, key
        except Exception:
            return None, key

def _close_socket(key):
    with _conn_lock:
        s = _connections.pop(key, None)
        if s:
            try: s.close()
            except: pass

class _ProxyHandler(BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()

    def do_GET(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()

        params = parse_qs(urlparse(self.path).query)
        cmd = params.get("cmd", ["p"])[0]
        ip  = params.get("ip",  [""])[0]

        if not ip:
            self.wfile.write(b'{"ok":false}')
            return

        # Tenta enviar com socket persistente
        s, key = _get_socket(ip)
        if not s:
            self.wfile.write(b'{"ok":false,"msg":"conn_failed"}')
            return

        try:
            s.sendall(cmd.encode())
            try:
                s.recv(256)  # descarta resposta (não precisamos processar)
            except socket.timeout:
                pass  # timeout ok — comando foi enviado
            self.wfile.write(b'{"ok":true}')
        except Exception:
            # Socket morreu — fecha e tenta nova conexão
            _close_socket(key)
            try:
                s2 = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                s2.settimeout(0.5)
                s2.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
                s2.connect((ip, 5000))
                s2.sendall(cmd.encode())
                try: s2.recv(256)
                except: pass
                with _conn_lock:
                    _connections[key] = s2
                self.wfile.write(b'{"ok":true}')
            except Exception as e:
                self.wfile.write(f'{{"ok":false,"msg":"{e}"}}'.encode())

def _start_proxy():
    try:
        srv = HTTPServer(("localhost", 8765), _ProxyHandler)
        srv.serve_forever()
    except OSError:
        pass

if "proxy_started" not in st.session_state:
    t = threading.Thread(target=_start_proxy, daemon=True)
    t.start()
    st.session_state.proxy_started = True

# ─── Configuração da página ───────────────────────────────────
st.set_page_config(
    page_title="Devs.com",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Injeta tema escuro IMEDIATAMENTE para evitar flash branco
st.markdown("""
<style>
html, body, [data-testid="stAppViewContainer"], [data-testid="stApp"],
.stApp, section.main, .main, .block-container {
    background-color: #080b14 !important;
    color: #c8d8e8 !important;
}
[data-testid="stHeader"] { background-color: #080b14 !important; }
[data-testid="stSidebar"] { background-color: #0d1220 !important; }
</style>
""", unsafe_allow_html=True)

# ─── Injetar CSS ─────────────────────────────────────────────
css_path = Path(__file__).parent / "style.css"
with open(css_path, encoding="utf-8") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# ─── Estado da sessão ─────────────────────────────────────────
if "logged_in"      not in st.session_state: st.session_state.logged_in      = False
if "user"           not in st.session_state: st.session_state.user           = None
if "auth_page"      not in st.session_state: st.session_state.auth_page      = "login"
if "reset_email"    not in st.session_state: st.session_state.reset_email    = ""
if "reset_verified" not in st.session_state: st.session_state.reset_verified = False

if st.session_state.logged_in:
    from dashboard import show_dashboard
    show_dashboard()
    st.stop()

# ─── Header ──────────────────────────────────────────────────
st.markdown("""
<div style="text-align:center;padding:2rem 0 1rem;">
  <h1 style="font-family:'Orbitron',monospace;color:#00d4ff;font-size:2.8rem;
             letter-spacing:6px;margin:0;text-shadow:0 0 30px rgba(0,212,255,0.6);">
    DEVS<span style="color:#ff6b35;">.COM</span>
  </h1>
  <p style="font-family:'Share Tech Mono',monospace;color:#5a7a9a;
            letter-spacing:3px;font-size:0.75rem;margin-top:4px;">
    SISTEMA DE CONTROLE REMOTO ESP32
  </p>
</div>
""", unsafe_allow_html=True)
st.markdown("<hr>", unsafe_allow_html=True)

def page_login():
    st.markdown("<h3 style='font-family:Orbitron,monospace;color:#00d4ff;letter-spacing:3px;text-align:center;'>ACESSO</h3>", unsafe_allow_html=True)
    username = st.text_input("USUÁRIO", placeholder="seu_usuario", key="login_user")
    password = st.text_input("SENHA", type="password", placeholder="••••••••", key="login_pass")
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        login_btn = st.button("▶  ENTRAR", use_container_width=True)
    if login_btn:
        if not username or not password:
            st.error("Preencha todos os campos.")
        else:
            result = login_user(username, password)
            if result["ok"]:
                st.session_state.logged_in = True
                st.session_state.user = result["user"]
                st.rerun()
            else:
                st.error(result["msg"])
    st.markdown("<br>", unsafe_allow_html=True)
    col_a, col_b = st.columns(2)
    with col_a:
        if st.button("🔑 Esqueci a senha", use_container_width=True):
            st.session_state.auth_page = "forgot"; st.rerun()
    with col_b:
        if st.button("📝 Criar conta", use_container_width=True):
            st.session_state.auth_page = "register"; st.rerun()

def page_register():
    st.markdown("<h3 style='font-family:Orbitron,monospace;color:#00d4ff;letter-spacing:3px;text-align:center;'>CADASTRO</h3>", unsafe_allow_html=True)
    username = st.text_input("USUÁRIO", placeholder="escolha_um_nome", key="reg_user")
    email    = st.text_input("E-MAIL",  placeholder="seu@email.com",   key="reg_email")
    password = st.text_input("SENHA",   type="password", placeholder="min. 6 caracteres", key="reg_pass")
    confirm  = st.text_input("CONFIRMAR SENHA", type="password", placeholder="repita a senha", key="reg_confirm")
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        reg_btn = st.button("✅  CADASTRAR", use_container_width=True)
    if reg_btn:
        if not username or not email or not password or not confirm:
            st.error("Preencha todos os campos.")
        elif len(password) < 6:
            st.error("A senha deve ter ao menos 6 caracteres.")
        elif password != confirm:
            st.error("As senhas não coincidem.")
        else:
            result = register_user(username, email, password)
            if result["ok"]:
                st.success(result["msg"])
                st.session_state.auth_page = "login"; st.rerun()
            else:
                st.error(result["msg"])
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("← Voltar ao Login"):
        st.session_state.auth_page = "login"; st.rerun()

def page_forgot():
    st.markdown("<h3 style='font-family:Orbitron,monospace;color:#ff6b35;letter-spacing:3px;text-align:center;'>RECUPERAR SENHA</h3>", unsafe_allow_html=True)
    st.info("Informe seu e-mail cadastrado para receber o código.")
    email = st.text_input("E-MAIL CADASTRADO", placeholder="seu@email.com", key="forgot_email")
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        send_btn = st.button("📧  ENVIAR CÓDIGO", use_container_width=True)
    if send_btn:
        if not email:
            st.error("Digite seu e-mail.")
        else:
            result = send_reset_code(email)
            if result["ok"]:
                st.success(result["msg"])
                st.session_state.reset_email = email
                st.session_state.auth_page = "verify"; st.rerun()
            else:
                st.error(result["msg"])
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("← Voltar ao Login"):
        st.session_state.auth_page = "login"; st.rerun()

def page_verify():
    st.markdown("<h3 style='font-family:Orbitron,monospace;color:#ff6b35;letter-spacing:3px;text-align:center;'>VERIFICAR CÓDIGO</h3>", unsafe_allow_html=True)
    st.info(f"Código enviado para **{st.session_state.reset_email}**.")
    code = st.text_input("CÓDIGO DE 6 DÍGITOS", placeholder="000000", max_chars=6, key="verify_code")
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        verify_btn = st.button("🔓  VERIFICAR", use_container_width=True)
    if verify_btn:
        result = verify_reset_code(st.session_state.reset_email, code)
        if result["ok"]:
            st.session_state.reset_verified = True
            st.session_state.auth_page = "new_pass"; st.rerun()
        else:
            st.error(result["msg"])
    st.markdown("<br>", unsafe_allow_html=True)
    col_a, col_b = st.columns(2)
    with col_a:
        if st.button("📧 Reenviar"):
            result = send_reset_code(st.session_state.reset_email)
            st.success("Novo código enviado!") if result["ok"] else st.error(result["msg"])
    with col_b:
        if st.button("← Voltar"):
            st.session_state.auth_page = "login"; st.rerun()

def page_new_password():
    if not st.session_state.reset_verified:
        st.session_state.auth_page = "login"; st.rerun()
    st.markdown("<h3 style='font-family:Orbitron,monospace;color:#00ff88;letter-spacing:3px;text-align:center;'>NOVA SENHA</h3>", unsafe_allow_html=True)
    new_pass = st.text_input("NOVA SENHA", type="password", key="new_pass1")
    confirm  = st.text_input("CONFIRMAR",  type="password", key="new_pass2")
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        save_btn = st.button("💾  SALVAR", use_container_width=True)
    if save_btn:
        if not new_pass or not confirm:
            st.error("Preencha os dois campos.")
        elif len(new_pass) < 6:
            st.error("Mínimo 6 caracteres.")
        elif new_pass != confirm:
            st.error("Senhas não coincidem.")
        else:
            from auth import reset_password
            result = reset_password(st.session_state.reset_email, new_pass)
            if result["ok"]:
                st.success("Senha redefinida!")
                st.session_state.reset_verified = False
                st.session_state.auth_page = "login"; st.rerun()
            else:
                st.error(result["msg"])

page = st.session_state.auth_page
if   page == "login":    page_login()
elif page == "register": page_register()
elif page == "forgot":   page_forgot()
elif page == "verify":   page_verify()
elif page == "new_pass": page_new_password()
