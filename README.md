# 🤖 Devs.com — Controle de Carrinho ESP32

Dashboard em Streamlit para controle de carrinho robô ESP32 via Wi-Fi com WASD.

---

## 📁 Estrutura do Projeto

```
Devs.com/
├── app.py                  # Ponto de entrada — rode este arquivo
├── dashboard.py            # Dashboard (controle, carrinhos, logs)
├── auth.py                 # Cadastro, login e recuperação de senha
├── cart_manager.py         # CRUD de carrinhos
├── ws_client.py            # Comunicação TCP com o ESP32
├── logger.py               # Registro de logs
├── config.py               # Configurações de e-mail
├── controle.py             # Módulo auxiliar de controle
├── style.css               # Tema visual Cyberpunk
├── esp32_firmware.ino      # Código para gravar no ESP32
├── users.json              # Criado automaticamente
├── carts.json              # Criado automaticamente
└── logs.json               # Criado automaticamente
```

---

## ⚙️ Instalação

**1. Instalar dependências**
```bash
pip install streamlit bcrypt websockets
```

**2. Rodar o projeto**
```bash
python -m streamlit run app.py
```

Acesse no navegador: `http://localhost:8501`

**Para controlar pelo celular**, descubra o IP do computador:
```bash
ipconfig
```
E acesse no celular (mesma rede Wi-Fi): `http://SEU_IP:8501`

---

## 📧 Configurar recuperação de senha

Edite o arquivo `config.py`:

```python
EMAIL_SENDER   = "seu_email@gmail.com"
EMAIL_PASSWORD = "senha_de_app_google"
```

**Como gerar Senha de App do Gmail:**
1. Acesse myaccount.google.com → Segurança
2. Ative a verificação em duas etapas
3. Pesquise "Senhas de app" e crie uma para "Outro app"
4. Use a senha gerada em `EMAIL_PASSWORD`

---

## 🔌 Configurar o ESP32

1. Abra `esp32_firmware.ino` no **Arduino IDE**
2. Selecione a placa: `Ferramentas → Placa → DOIT ESP32 DEVKIT V1`
3. Edite as credenciais Wi-Fi:
```cpp
const char* ssid     = "SEU_WIFI";
const char* password = "SUA_SENHA";
```
4. Faça o upload via cabo USB
5. Após gravar, pode alimentar o ESP32 com bateria — ele conecta ao Wi-Fi automaticamente

---

## 🚗 Cadastrar o carrinho

1. Faça login no dashboard
2. Vá em **🚗 Carrinhos → Cadastrar Novo Carrinho**
3. Coloque o nome e o IP do ESP32
4. Vá em **🕹️ Controle** e clique em **📡 Ping** para verificar a conexão

---

## 🕹️ Controles

### Joystick (celular e PC)
Toque e arraste em qualquer direção — o carrinho obedece em tempo real. Solte para parar.

### Teclado (PC)
| Tecla | Ação |
|-------|------|
| W / ↑ | Frente |
| S / ↓ | Ré |
| A / ← | Esquerda |
| D / → | Direita |
| Espaço | Parar |

O joystick também detecta **8 direções** incluindo diagonais automaticamente.