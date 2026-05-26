from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import socket
import threading

ESP_PORT    = 5000
PROXY_PORT  = 8765   # porta que o controle.html vai chamar


class ProxyHandler(BaseHTTPRequestHandler):

    def log_message(self, format, *args):
        pass  # silencia logs do servidor

    def do_GET(self):
        # CORS — permite o browser chamar este proxy
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Content-Type', 'application/json')
        self.end_headers()

        params = parse_qs(urlparse(self.path).query)
        cmd    = params.get('cmd', ['p'])[0]
        ip     = params.get('ip',  [''])[0]

        if not ip or len(cmd) != 1:
            self.wfile.write(b'{"status":"error","msg":"parametros invalidos"}')
            return

        result = self._send_tcp(ip, ESP_PORT, cmd)
        self.wfile.write(result.encode())

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, OPTIONS')
        self.end_headers()

    def _send_tcp(self, ip, port, char):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(2.0)
                s.connect((ip, port))
                s.sendall(char.encode())
                try:
                    resp = s.recv(1024).decode().strip()
                    return resp if resp else '{"status":"ok"}'
                except Exception:
                    return '{"status":"ok"}'
        except socket.timeout:
            return '{"status":"error","msg":"timeout"}'
        except Exception as e:
            return f'{{"status":"error","msg":"{str(e)}"}}'


if __name__ == '__main__':
    server = HTTPServer(('localhost', PROXY_PORT), ProxyHandler)
    print(f"✅ Proxy rodando em http://localhost:{PROXY_PORT}")
    print(f"   Aguardando comandos para repassar ao ESP32...")
    print(f"   Pressione Ctrl+C para parar.\n")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nProxy encerrado.")
