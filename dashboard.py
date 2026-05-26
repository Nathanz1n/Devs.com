import streamlit as st
import streamlit.components.v1 as components
from pathlib import Path
from datetime import datetime
from cart_manager import get_user_carts, add_cart, delete_cart, update_cart_status
from ws_client import ping_sync
from logger import add_log, get_logs

CYBER_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700;900&family=Share+Tech+Mono&family=Rajdhani:wght@300;400;600&display=swap');

html, body, [class*="css"], .stApp {
    background-color: #080b14 !important;
    color: #c8d8e8 !important;
    font-family: 'Rajdhani', sans-serif !important;
}
#MainMenu, footer, header {visibility: hidden;}
[data-testid="collapsedControl"] {display: none !important;}
[data-testid="stSidebarNav"] {display: none !important;}
section[data-testid="stSidebar"] > div:first-child {padding-top: 0 !important;}
.block-container {padding-top: 1rem !important; max-width: 1200px;}

input[type="text"], input[type="password"], input[type="email"], .stTextInput input {
    background: #111827 !important;
    border: 1px solid rgba(0,212,255,0.25) !important;
    color: #00d4ff !important;
    font-family: 'Share Tech Mono', monospace !important;
    border-radius: 6px !important;
}
.stButton > button {
    background: transparent !important;
    border: 1px solid #00d4ff !important;
    color: #00d4ff !important;
    font-family: 'Orbitron', monospace !important;
    font-size: 0.7rem !important;
    letter-spacing: 2px !important;
    border-radius: 4px !important;
    transition: all 0.2s ease;
}
.stButton > button:hover {
    background: #00d4ff !important;
    color: #080b14 !important;
    box-shadow: 0 0 20px rgba(0,212,255,0.4);
}
[data-testid="stSidebar"] {
    background: #0d1220 !important;
    border-right: 1px solid rgba(0,212,255,0.2) !important;
}
[data-testid="stSidebar"] * {color: #c8d8e8 !important;}
[data-testid="stSidebar"] .stButton > button {
    width: 100%; text-align: left;
    border-color: rgba(0,212,255,0.2) !important;
    color: #c8d8e8 !important;
    margin-bottom: 4px;
}
[data-testid="stSidebar"] .stButton > button:hover {
    border-color: #00d4ff !important;
    color: #00d4ff !important;
    background: rgba(0,212,255,0.08) !important;
}
[data-baseweb="select"] > div {
    background: #111827 !important;
    border-color: rgba(0,212,255,0.25) !important;
    color: #00d4ff !important;
}
[data-testid="metric-container"] {
    background: #0d1220; border: 1px solid rgba(0,212,255,0.2);
    border-radius: 8px; padding: 16px;
}
[data-testid="metric-container"] label {
    font-family: 'Share Tech Mono', monospace !important;
    color: #5a7a9a !important; font-size: 0.65rem !important; letter-spacing: 2px;
}
[data-testid="stMetricValue"] {
    font-family: 'Orbitron', monospace !important; color: #00d4ff !important;
}
.stSuccess {background: rgba(0,255,136,0.1) !important; color: #00ff88 !important;}
.stError   {background: rgba(255,51,102,0.1) !important; color: #ff3366 !important;}
.stInfo    {background: rgba(0,212,255,0.08) !important; color: #00d4ff !important;}
details {background: #0d1220 !important; border: 1px solid rgba(0,212,255,0.2) !important; border-radius: 8px !important;}
summary {color: #00d4ff !important; font-family: 'Share Tech Mono', monospace !important;}
hr {border-color: rgba(0,212,255,0.15) !important;}
</style>
"""


def _controle_html(ip: str, port: int = 5000) -> str:
    return f"""
<!DOCTYPE html>
<html>
<head>
<link href="https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700&family=Share+Tech+Mono&display=swap" rel="stylesheet">
<style>
*{{margin:0;padding:0;box-sizing:border-box;}}
body{{background:#080b14;color:#c8d8e8;font-family:'Share Tech Mono',monospace;padding:12px;}}
.status-bar{{display:flex;align-items:center;gap:10px;margin-bottom:12px;background:#0d1220;border:1px solid rgba(0,212,255,0.2);border-radius:8px;padding:10px 14px;}}
.dot{{width:10px;height:10px;border-radius:50%;background:#ff3366;box-shadow:0 0 8px #ff3366;transition:all .3s;flex-shrink:0;}}
.dot.on{{background:#00ff88;box-shadow:0 0 8px #00ff88;}}
.status-txt{{font-size:.7rem;letter-spacing:2px;}}
.ip-txt{{font-size:.65rem;color:#ff6b35;margin-left:auto;}}
.cmd-txt{{font-family:'Orbitron',monospace;font-size:.7rem;letter-spacing:2px;color:#00d4ff;}}

.wasd{{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin-bottom:12px;}}
.key{{background:#0d1220;border:1px solid rgba(0,212,255,0.2);border-radius:8px;padding:14px 8px;text-align:center;cursor:pointer;transition:all .1s;user-select:none;}}
.key .ar{{font-size:1.2rem;display:block;}}
.key .lb{{font-family:'Orbitron',monospace;font-size:.55rem;letter-spacing:1px;color:rgba(0,212,255,0.5);display:block;margin-top:3px;}}
.key:hover,.key.active{{border-color:#00d4ff;background:rgba(0,212,255,0.1);box-shadow:0 0 16px rgba(0,212,255,0.4);}}
.key:hover .lb,.key.active .lb{{color:#00d4ff;}}
.key.diag{{border-color:rgba(255,107,53,0.25);}}
.key.diag .lb{{color:rgba(255,107,53,0.5);}}
.key.diag:hover,.key.diag.active{{border-color:#ff6b35;background:rgba(255,107,53,0.1);box-shadow:0 0 16px rgba(255,107,53,0.4);}}
.key.diag:hover .lb,.key.diag.active .lb{{color:#ff6b35;}}
.key.stop{{border-color:rgba(255,51,102,0.25);}}
.key.stop .lb{{color:rgba(255,51,102,0.5);}}
.key.stop:hover,.key.stop.active{{border-color:#ff3366;background:rgba(255,51,102,0.1);box-shadow:0 0 16px rgba(255,51,102,0.4);}}
.key.stop:hover .lb,.key.stop.active .lb{{color:#ff3366;}}
.key.empty{{background:transparent;border:none;cursor:default;}}
.key.empty:hover{{box-shadow:none;}}

.hint{{font-size:.58rem;letter-spacing:1px;color:rgba(0,212,255,0.35);text-align:center;margin-top:4px;}}
.ping-row{{display:flex;gap:8px;align-items:center;margin-top:8px;}}
.ping-val{{font-family:'Orbitron',monospace;font-size:.7rem;color:#00ff88;}}
</style>
</head>
<body>

<div class="status-bar">
  <div class="dot" id="dot"></div>
  <span class="status-txt" id="stxt">CONECTANDO...</span>
  <span class="ip-txt">{ip}:{port}</span>
  <span class="cmd-txt" id="cmdtxt">—</span>
</div>

<div class="wasd">
  <div class="key diag" id="k-wa" onmousedown="pb('wa')" onmouseup="rb('wa')" onmouseleave="rb('wa')"><span class="ar">↖</span><span class="lb">W+A</span></div>
  <div class="key"      id="k-w"  onmousedown="pb('w')"  onmouseup="rb('w')"  onmouseleave="rb('w')"><span class="ar">▲</span><span class="lb">W</span></div>
  <div class="key diag" id="k-wd" onmousedown="pb('wd')" onmouseup="rb('wd')" onmouseleave="rb('wd')"><span class="ar">↗</span><span class="lb">W+D</span></div>

  <div class="key"  id="k-a"    onmousedown="pb('a')"    onmouseup="rb('a')"    onmouseleave="rb('a')"><span class="ar">◀</span><span class="lb">A</span></div>
  <div class="key stop" id="k-stop" onmousedown="pb('stop')" onmouseup="rb('stop')" onmouseleave="rb('stop')"><span class="ar">⏹</span><span class="lb">STOP</span></div>
  <div class="key"  id="k-d"    onmousedown="pb('d')"    onmouseup="rb('d')"    onmouseleave="rb('d')"><span class="ar">▶</span><span class="lb">D</span></div>

  <div class="key diag" id="k-sa" onmousedown="pb('sa')" onmouseup="rb('sa')" onmouseleave="rb('sa')"><span class="ar">↙</span><span class="lb">S+A</span></div>
  <div class="key"      id="k-s"  onmousedown="pb('s')"  onmouseup="rb('s')"  onmouseleave="rb('s')"><span class="ar">▼</span><span class="lb">S</span></div>
  <div class="key diag" id="k-sd" onmousedown="pb('sd')" onmouseup="rb('sd')" onmouseleave="rb('sd')"><span class="ar">↘</span><span class="lb">S+D</span></div>
</div>

<div class="hint">Segure as teclas — W+A W+D S+A S+D = diagonais &nbsp;|&nbsp; ESPAÇO = parar</div>
<div class="ping-row">
  <span style="font-size:.58rem;color:rgba(0,212,255,.4);letter-spacing:2px;">LATÊNCIA:</span>
  <span class="ping-val" id="ping-val">—</span>
  <span style="font-size:.58rem;color:rgba(0,212,255,.4);letter-spacing:2px;margin-left:12px;">CMDS:</span>
  <span class="ping-val" id="cmd-count" style="color:#ff6b35;">0</span>
</div>

<script>
const IP   = '{ip}';
const PORT = {port};
const PROXY= 'http://localhost:8765';

const COMBO = {{'wa':'e','aw':'e','wd':'r','dw':'r','sa':'z','as':'z','sd':'x','ds':'x'}};
const SINGLE= {{w:'w',s:'s',a:'a',d:'d',stop:'p'}};
const NAMES = {{w:'FRENTE',s:'RÉ',a:'ESQUERDA',d:'DIREITA',stop:'PARAR',
               wa:'↖ DIAG ESQ',wd:'↗ DIAG DIR',sa:'↙ RÉ ESQ',sd:'↘ RÉ DIR'}};

let pressed = new Set();
let loop    = null;
let cmdCount= 0;
let connected=false;

function setStatus(on, txt) {{
  connected = on;
  document.getElementById('dot').className  = 'dot' + (on?' on':'');
  document.getElementById('stxt').textContent = txt;
}}

function send(char) {{
  const t0 = Date.now();
  fetch(`${{PROXY}}/?cmd=${{char}}&ip=${{IP}}`)
    .then(r=>r.json())
    .then(()=>{{
      const ms = Date.now()-t0;
      document.getElementById('ping-val').textContent = ms+'ms';
      if(!connected) setStatus(true,'ONLINE');
    }})
    .catch(()=>{{ if(connected) setStatus(false,'SEM PROXY — rode python proxy.py'); }});
}}

function resolveCmd() {{
  const keys = Array.from(pressed);
  if(keys.length===0) {{
    stopLoop();
    document.getElementById('cmdtxt').textContent = '— PARADO —';
    send('p');
    return;
  }}
  let char, name;
  if(keys.length>=2) {{
    const combo = keys.slice(0,2).sort().join('');
    char = COMBO[combo];
    if(char) {{
      name = NAMES[keys[0]+keys[1]] || NAMES[keys[1]+keys[0]] || 'DIAGONAL';
      // highlight botão diagonal
      const dk = document.getElementById('k-'+keys.sort().join(''));
      if(dk) dk.classList.add('active');
    }}
  }}
  if(!char) {{
    char = SINGLE[keys[0]] || 'p';
    name = NAMES[keys[0]] || keys[0].toUpperCase();
  }}
  document.getElementById('cmdtxt').textContent = '▶ '+name;
  startLoop(char);
}}

function startLoop(char) {{
  stopLoop();
  doSend(char);
  loop = setInterval(()=>doSend(char), 50);
}}

function stopLoop() {{
  if(loop){{ clearInterval(loop); loop=null; }}
}}

function doSend(char) {{
  cmdCount++;
  document.getElementById('cmd-count').textContent = cmdCount;
  send(char);
}}

// Botões
function pb(combo) {{
  if(combo.length===2){{ pressed.add(combo[0]); pressed.add(combo[1]); }}
  else pressed.add(combo);
  const el = document.getElementById('k-'+combo);
  if(el) el.classList.add('active');
  resolveCmd();
}}
function rb(combo) {{
  if(combo.length===2){{ pressed.delete(combo[0]); pressed.delete(combo[1]); }}
  else pressed.delete(combo);
  const el = document.getElementById('k-'+combo);
  if(el) el.classList.remove('active');
  // remove diagonal highlight
  ['wa','wd','sa','sd'].forEach(d=>{{
    const dk=document.getElementById('k-'+d);
    if(dk) dk.classList.remove('active');
  }});
  resolveCmd();
}}

// Teclado
const KM = {{w:'w',arrowup:'w',s:'s',arrowdown:'s',a:'a',arrowleft:'a',d:'d',arrowright:'d',' ':'stop'}};
document.addEventListener('keydown', e=>{{
  const k=KM[e.key.toLowerCase()]; if(!k||pressed.has(k)) return;
  e.preventDefault(); pressed.add(k);
  const el=document.getElementById('k-'+k); if(el) el.classList.add('active');
  resolveCmd();
}});
document.addEventListener('keyup', e=>{{
  const k=KM[e.key.toLowerCase()]; if(!k) return;
  e.preventDefault(); pressed.delete(k);
  const el=document.getElementById('k-'+k); if(el) el.classList.remove('active');
  ['wa','wd','sa','sd'].forEach(d=>{{
    const dk=document.getElementById('k-'+d); if(dk) dk.classList.remove('active');
  }});
  resolveCmd();
}});

// Ping inicial
setTimeout(()=>{{ send('p'); }}, 500);
setStatus(false,'CONECTANDO...');
</script>
</body>
</html>
"""


def show_dashboard():
    st.markdown(CYBER_CSS, unsafe_allow_html=True)

    user     = st.session_state.user
    username = user["username"]

    if "dashboard_tab" not in st.session_state:
        st.session_state.dashboard_tab = "controle"

    # ── Sidebar ──────────────────────────────────────────────
    with st.sidebar:
        st.markdown(f"""
        <div style='text-align:center;padding:0.5rem 0 1rem;'>
          <div style='font-family:Orbitron,monospace;font-size:1.2rem;color:#00d4ff;letter-spacing:4px;'>
            DEVS<span style='color:#ff6b35;'>.COM</span>
          </div>
          <div style='font-family:Share Tech Mono,monospace;color:#5a7a9a;font-size:0.65rem;letter-spacing:2px;margin-top:4px;'>v1.0.0</div>
        </div>
        <div style='background:#111827;border:1px solid rgba(0,212,255,0.2);border-radius:8px;padding:12px;margin-bottom:1rem;'>
          <div style='font-family:Share Tech Mono,monospace;color:#5a7a9a;font-size:0.6rem;letter-spacing:2px;'>OPERADOR</div>
          <div style='font-family:Orbitron,monospace;color:#00d4ff;font-size:0.9rem;margin-top:4px;'>👤 {username}</div>
          <div style='font-family:Share Tech Mono,monospace;color:#5a7a9a;font-size:0.6rem;margin-top:5px;'>📧 {user['email']}</div>
        </div>
        <div style='font-family:Share Tech Mono,monospace;color:#5a7a9a;font-size:0.6rem;letter-spacing:2px;margin-bottom:6px;'>NAVEGAÇÃO</div>
        """, unsafe_allow_html=True)

        if st.button("🕹️  Controle",  key="nav_controle"):
            st.session_state.dashboard_tab = "controle";  st.rerun()
        if st.button("🚗  Carrinhos", key="nav_carrinhos"):
            st.session_state.dashboard_tab = "carrinhos"; st.rerun()
        if st.button("📋  Logs",      key="nav_logs"):
            st.session_state.dashboard_tab = "logs";      st.rerun()

        st.markdown("<br><br>", unsafe_allow_html=True)
        if st.button("🚪  Sair", key="nav_sair"):
            st.session_state.logged_in = False
            st.session_state.user = None
            st.rerun()

    # ── Header ───────────────────────────────────────────────
    tab_titles = {"controle":"🕹️  CONTROLE","carrinhos":"🚗  CARRINHOS","logs":"📋  LOGS"}
    st.markdown(f"""
    <div style='display:flex;justify-content:space-between;align-items:center;
                border-bottom:1px solid rgba(0,212,255,0.15);padding-bottom:1rem;margin-bottom:1.5rem;'>
      <h2 style='font-family:Orbitron,monospace;color:#00d4ff;letter-spacing:4px;margin:0;font-size:1.1rem;'>
        {tab_titles.get(st.session_state.dashboard_tab,"DASHBOARD")}
      </h2>
      <div style='font-family:Share Tech Mono,monospace;color:#5a7a9a;font-size:0.65rem;'>
        {datetime.now().strftime('%d/%m/%Y  %H:%M:%S')}
      </div>
    </div>
    """, unsafe_allow_html=True)

    tab = st.session_state.dashboard_tab
    if   tab == "controle":  _tab_controle(username)
    elif tab == "carrinhos": _tab_carrinhos(username)
    elif tab == "logs":      _tab_logs(username)


# ════════════════════════════════════════════════════════════════
# ABA: CONTROLE
# ════════════════════════════════════════════════════════════════
def _tab_controle(username):
    carts = get_user_carts(username)

    if not carts:
        st.info("Nenhum carrinho cadastrado. Clique em **🚗 Carrinhos** para adicionar.")
        return

    cart_names    = [c["name"] for c in carts]
    selected_name = st.selectbox("SELECIONAR CARRINHO", cart_names)
    cart = next(c for c in carts if c["name"] == selected_name)

    col_info, col_ping = st.columns([3, 1])
    with col_info:
        sc  = "#00ff88" if cart.get("connected") else "#ff3366"
        stx = "ONLINE"  if cart.get("connected") else "OFFLINE"
        st.markdown(f"""
        <div style='background:#0d1220;border:1px solid rgba(0,212,255,0.2);border-radius:8px;padding:14px;'>
          <div style='display:flex;gap:24px;flex-wrap:wrap;'>
            <div><div style='font-family:Share Tech Mono,monospace;color:#5a7a9a;font-size:.58rem;letter-spacing:2px;'>NOME</div>
                 <div style='font-family:Orbitron,monospace;color:#00d4ff;'>{cart['name']}</div></div>
            <div><div style='font-family:Share Tech Mono,monospace;color:#5a7a9a;font-size:.58rem;letter-spacing:2px;'>IP</div>
                 <div style='font-family:Share Tech Mono,monospace;color:#ff6b35;'>{cart['ip']}</div></div>
            <div><div style='font-family:Share Tech Mono,monospace;color:#5a7a9a;font-size:.58rem;letter-spacing:2px;'>STATUS</div>
                 <div style='background:{sc}22;color:{sc};border:1px solid {sc}55;border-radius:4px;
                             padding:2px 10px;font-size:.6rem;font-family:Share Tech Mono,monospace;
                             letter-spacing:2px;display:inline-block;margin-top:3px;'>{stx}</div></div>
          </div>
        </div>""", unsafe_allow_html=True)

    with col_ping:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("📡 PING", use_container_width=True):
            with st.spinner("Verificando..."):
                ok = ping_sync(cart["ip"])
            update_cart_status(cart["id"], ok)
            add_log(username, cart["name"], "ping", {"result": "ok" if ok else "fail"})
            st.success("Online!") if ok else st.error("Offline!")
            st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("<div style='font-family:Share Tech Mono,monospace;color:#5a7a9a;font-size:.6rem;letter-spacing:2px;margin-bottom:8px;'>CONTROLE EM TEMPO REAL</div>", unsafe_allow_html=True)

    # ── Componente HTML embutido ─────────────────────────────
    components.html(
        _controle_html(cart["ip"], 5000),
        height=420,
        scrolling=False
    )

    st.markdown("""
    <div style='background:#0d1220;border:1px solid rgba(0,212,255,0.15);border-radius:8px;
                padding:12px 16px;margin-top:8px;'>
      <div style='font-family:Share Tech Mono,monospace;color:#5a7a9a;font-size:.62rem;'>
        💡 Para o controle funcionar, rode em outro terminal:
        <span style='color:#00d4ff;'>&nbsp; python proxy.py</span>
      </div>
    </div>
    """, unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════
# ABA: CARRINHOS
# ════════════════════════════════════════════════════════════════
def _tab_carrinhos(username):
    carts     = get_user_carts(username)
    total     = len(carts)
    connected = sum(1 for c in carts if c.get("connected"))

    c1, c2, c3 = st.columns(3)
    c1.metric("Total Cadastrados", total)
    c2.metric("Conectados",        connected)
    c3.metric("Offline",           total - connected)

    st.markdown("<br>", unsafe_allow_html=True)

    with st.expander("➕  CADASTRAR NOVO CARRINHO", expanded=not carts):
        name = st.text_input("NOME DO CARRINHO", placeholder="MeuRobo01", key="new_cart_name")
        ip   = st.text_input("ENDEREÇO IP (ESP32)", placeholder="192.168.15.5", key="new_cart_ip")
        if st.button("💾  SALVAR CARRINHO"):
            if not name or not ip:
                st.error("Preencha nome e IP.")
            else:
                from cart_manager import add_cart
                result = add_cart(name, ip, username)
                if result["ok"]:
                    st.success(result["msg"])
                    add_log(username, name, "register", {"ip": ip})
                    st.rerun()
                else:
                    st.error(result["msg"])

    if not carts:
        st.info("Nenhum carrinho cadastrado ainda.")
        return

    st.markdown("<div style='font-family:Share Tech Mono,monospace;color:#5a7a9a;font-size:.6rem;letter-spacing:2px;margin:1rem 0 8px;'>CARRINHOS CADASTRADOS</div>", unsafe_allow_html=True)

    for cart in carts:
        sc  = "#00ff88" if cart.get("connected") else "#ff3366"
        stx = "ONLINE"  if cart.get("connected") else "OFFLINE"
        last = cart.get("last_seen", "—")
        if last and last != "—":
            try: last = datetime.fromisoformat(last).strftime("%d/%m %H:%M")
            except: pass

        st.markdown(f"""
        <div style='background:#0d1220;border:1px solid rgba(0,212,255,0.2);border-radius:8px;
                    padding:14px 16px;margin-bottom:4px;'>
          <div style='display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;'>
            <div>
              <span style='font-family:Orbitron,monospace;color:#00d4ff;font-size:.95rem;'>{cart['name']}</span>
              &nbsp;&nbsp;
              <span style='background:{sc}22;color:{sc};border:1px solid {sc}55;border-radius:4px;
                           padding:1px 8px;font-size:.6rem;font-family:Share Tech Mono,monospace;letter-spacing:2px;'>{stx}</span>
            </div>
            <div style='text-align:right;'>
              <div style='font-family:Share Tech Mono,monospace;color:#ff6b35;font-size:.8rem;'>🌐 {cart['ip']}</div>
              <div style='font-family:Share Tech Mono,monospace;color:#5a7a9a;font-size:.6rem;'>Último: {last}</div>
            </div>
          </div>
        </div>""", unsafe_allow_html=True)

        cp, cd = st.columns([3, 1])
        with cp:
            if st.button("📡 Ping", key=f"ping_{cart['id']}"):
                with st.spinner("Verificando..."):
                    ok = ping_sync(cart["ip"])
                update_cart_status(cart["id"], ok)
                add_log(username, cart["name"], "ping", {"result": "ok" if ok else "fail"})
                st.success("Online!") if ok else st.error("Offline!")
                st.rerun()
        with cd:
            if st.button("🗑 Remover", key=f"del_{cart['id']}"):
                from cart_manager import delete_cart
                delete_cart(cart["id"], username)
                add_log(username, cart["name"], "delete", {})
                st.success("Removido!")
                st.rerun()


# ════════════════════════════════════════════════════════════════
# ABA: LOGS
# ════════════════════════════════════════════════════════════════
def _tab_logs(username):
    carts      = get_user_carts(username)
    cart_names = ["Todos"] + [c["name"] for c in carts]

    cf, cl = st.columns([2, 1])
    with cf: selected = st.selectbox("FILTRAR", cart_names)
    with cl: limit    = st.selectbox("LIMITE",  [50, 100, 200])

    cart_filter = None if selected == "Todos" else selected
    logs = get_logs(username=username, cart_name=cart_filter, limit=limit)

    st.markdown(f"<div style='font-family:Share Tech Mono,monospace;color:#5a7a9a;font-size:.65rem;margin-bottom:10px;'>{len(logs)} registros</div>", unsafe_allow_html=True)

    if not logs:
        st.info("Nenhum log ainda.")
        return

    for log in logs:
        ac = {"ping":"#00d4ff","register":"#00ff88","delete":"#ff3366"}.get(log["action"].split(":")[0],"#ff6b35")
        ts = log["timestamp"]
        try: ts = datetime.fromisoformat(ts).strftime("%d/%m/%Y %H:%M:%S")
        except: pass
        st.markdown(f"""
        <div style='background:#0d1220;border-left:3px solid {ac};border-radius:0 6px 6px 0;
                    padding:10px 14px;margin-bottom:6px;'>
          <div style='display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;'>
            <div>
              <span style='background:{ac}22;color:{ac};border:1px solid {ac}44;border-radius:3px;
                           padding:1px 8px;font-size:.6rem;font-family:Share Tech Mono,monospace;letter-spacing:2px;'>
                {log['action'].upper()}</span>
              &nbsp;<span style='font-family:Orbitron,monospace;color:#00d4ff;font-size:.75rem;'>{log['cart']}</span>
            </div>
            <div style='font-family:Share Tech Mono,monospace;color:#5a7a9a;font-size:.6rem;'>{ts}</div>
          </div>
        </div>""", unsafe_allow_html=True)
