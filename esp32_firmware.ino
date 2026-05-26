#include <WiFi.h>

const char* ssid     = "CASA-2.4G";
const char* password = "Casaisa2020";

WiFiServer server(5000);

#define IN1 26
#define IN2 27
#define IN3 19
#define IN4 18

// ── Movimentos inline para máxima velocidade ──────────────────
inline void parar()    { digitalWrite(IN1,LOW);  digitalWrite(IN2,LOW);  digitalWrite(IN3,LOW);  digitalWrite(IN4,LOW);  }
inline void frente()   { digitalWrite(IN1,LOW);  digitalWrite(IN2,HIGH); digitalWrite(IN3,HIGH); digitalWrite(IN4,LOW);  }
inline void tras()     { digitalWrite(IN1,HIGH); digitalWrite(IN2,LOW);  digitalWrite(IN3,LOW);  digitalWrite(IN4,HIGH); }
inline void esquerda() { digitalWrite(IN1,HIGH); digitalWrite(IN2,LOW);  digitalWrite(IN3,HIGH); digitalWrite(IN4,LOW);  }
inline void direita()  { digitalWrite(IN1,LOW);  digitalWrite(IN2,HIGH); digitalWrite(IN3,LOW);  digitalWrite(IN4,HIGH); }
inline void frenteEsq(){ digitalWrite(IN1,LOW);  digitalWrite(IN2,LOW);  digitalWrite(IN3,HIGH); digitalWrite(IN4,LOW);  }
inline void frenteDir(){ digitalWrite(IN1,LOW);  digitalWrite(IN2,HIGH); digitalWrite(IN3,LOW);  digitalWrite(IN4,LOW);  }
inline void trasEsq()  { digitalWrite(IN1,LOW);  digitalWrite(IN2,LOW);  digitalWrite(IN3,LOW);  digitalWrite(IN4,HIGH); }
inline void trasDir()  { digitalWrite(IN1,HIGH); digitalWrite(IN2,LOW);  digitalWrite(IN3,LOW);  digitalWrite(IN4,LOW);  }

void setup() {
  // Sem Serial — elimina overhead de print
  pinMode(IN1,OUTPUT); pinMode(IN2,OUTPUT);
  pinMode(IN3,OUTPUT); pinMode(IN4,OUTPUT);
  parar();

  WiFi.setSleep(false);          // Wi-Fi sem sleep = menos latência
  WiFi.begin(ssid, password);
  while (WiFi.status() != WL_CONNECTED) delay(200);

  server.begin();
  server.setNoDelay(true);       // TCP sem buffer = resposta imediata
}

void loop() {
  WiFiClient client = server.available();
  if (!client) return;

  client.setNoDelay(true);       // TCP_NODELAY no cliente também

  while (client.connected()) {
    if (client.available()) {
      char c = client.read();
      // Switch é mais rápido que if/else em cadeia
      switch(c) {
        case 'w': frente();   break;
        case 's': tras();     break;
        case 'a': esquerda(); break;
        case 'd': direita();  break;
        case 'e': frenteEsq();break;
        case 'r': frenteDir();break;
        case 'z': trasEsq();  break;
        case 'x': trasDir();  break;
        case 'p': parar();    break;
      }
      client.write('k'); // resposta mínima (1 byte)
    }
  }
  parar();
  client.stop();
}
