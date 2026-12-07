/*
  Lector Magico - Prototipo 1, version 2.4
  XIAO ESP32-C3 + PN5180 + motor de vibracion + Bluetooth LE

  Novedad v2: lee tags ISO 15693 (ICODE SLIX) y tambien ISO 14443A
  (MIFARE, NTAG, la mayoria de anillos y stickers NFC).
  v2.2: prioriza la bateria (busqueda cada 100 ms, CPU a 80 MHz, intervalo BLE por defecto).
  v2.3: boton en D7. Al pulsarlo envia "BTN1" por la caracteristica TAG, como si fuera un tag;
        la app decide la accion (play/pausa) y responde con la vibracion de siempre.
        Conexion: un lado del boton a D7 y el otro a GND (usa la resistencia interna, sin externas).
  v2.4: el boton se lee por interrupcion para no perder pulsaciones mientras se buscan tags.

  Que hace:
  - Alterna la busqueda entre ISO 15693 e ISO 14443A.
  - Cuando aparece un tag nuevo, envia su UID (texto hex) al telefono por BLE.
  - El telefono responde con un codigo y el lector vibra con un patron.

  Bluetooth (GATT):
  - Nombre:            "LectorM"
  - Servicio:          8f3e0001-6b2a-4c1d-9e5f-2a7b3c4d5e01
  - Caracteristica TAG 8f3e0002-...  (READ + NOTIFY)  -> UID del tag en hex
        ISO 15693: 16 caracteres (8 bytes), ej. "E004010012345678"
        ISO 14443A: 8 o 14 caracteres (4 o 7 bytes), ej. "04A1B2C3D4E5F6"
  - Caracteristica CMD 8f3e0003-...  (WRITE)          <- 1 byte:
        1 = cue OK (vibracion corta)
        2 = tag desconocido (dos cortas)
        3 = prueba de vibracion
    Acepta el byte 0x01 o el caracter '1'.

  Librerias (Arduino IDE):
  - Placa: "XIAO_ESP32C3" (paquete esp32 de Espressif). "USB CDC On Boot: Enabled".
  - NimBLE-Arduino (h2zero), version 2.x, desde el gestor de librerias.
  - PN5180-Library, fork de tueddy (incluye ISO 14443):
    https://github.com/tueddy/PN5180-Library  -> Code > Download ZIP,
    luego Programa > Incluir libreria > Anadir biblioteca .ZIP.
    Si instalaste antes la de ATrappmann, eliminala para que no choquen.
*/

#include <SPI.h>
#include <PN5180.h>
#include <PN5180ISO15693.h>
#include <PN5180ISO14443.h>
#include <NimBLEDevice.h>

// ---------- Pines (XIAO ESP32-C3) ----------
// SPI por defecto de la XIAO: SCK = D8 (GPIO8), MISO = D9 (GPIO9), MOSI = D10 (GPIO10)
#define PIN_NSS   5   // D3
#define PIN_BUSY  4   // D2
#define PIN_RST   3   // D1
#define PIN_VIBE  6   // D4 -> senal del modulo de vibracion
#define PIN_BTN1  20  // D7 -> boton a GND

// ---------- Bluetooth ----------
#define DEVICE_NAME  "LectorM"
#define SERVICE_UUID "8f3e0001-6b2a-4c1d-9e5f-2a7b3c4d5e01"
#define TAG_UUID     "8f3e0002-6b2a-4c1d-9e5f-2a7b3c4d5e01"
#define CMD_UUID     "8f3e0003-6b2a-4c1d-9e5f-2a7b3c4d5e01"

// ---------- Ajustes de lectura ----------
#define BTN_DEBOUNCE_MS   30    // el boton debe estar suelto al menos este tiempo antes de una presion
#define BTN_LOCKOUT_MS    200   // ignora presiones repetidas dentro de este tiempo
#define POLL_INTERVAL_MS  100   // pausa entre busquedas: mas alto = menos consumo, respuesta algo mas lenta
#define TAG_GONE_MS       800   // tiempo sin verlo para considerar que el tag se alejo
// Buscar solo el tipo de tag que usas hace cada ciclo casi el doble de rapido.
// Con los tags actuales (ISO 14443A) puedes poner READ_15693 en false.
#define READ_15693        true
#define READ_14443        true

PN5180ISO15693 nfc15693(PIN_NSS, PIN_BUSY, PIN_RST);
PN5180ISO14443 nfc14443(PIN_NSS, PIN_BUSY, PIN_RST);
NimBLECharacteristic* tagChar = nullptr;

// ---------- Vibracion sin bloquear ----------
const uint16_t PAT_OK[]      = {120};
const uint16_t PAT_UNKNOWN[] = {80, 100, 80};
const uint16_t PAT_TEST[]    = {200, 150, 200};
const uint16_t PAT_NOCONN[]  = {400, 150, 100};
const uint16_t PAT_CONNECT[] = {60, 80, 60, 80, 60};
const uint16_t PAT_DISCONN[] = {600};

enum VibeReq { V_NONE, V_OK, V_UNKNOWN, V_TEST, V_NOCONN, V_CONNECT, V_DISCONN };

volatile bool bleConnected = false;
volatile uint8_t pendingVibe = V_NONE;

const uint16_t* vibePat = nullptr;
uint8_t vibeLen = 0, vibeIdx = 0;
uint32_t vibeT0 = 0;

void startVibe(const uint16_t* p, uint8_t n) {
  vibePat = p; vibeLen = n; vibeIdx = 0; vibeT0 = millis();
  digitalWrite(PIN_VIBE, HIGH);
}

void requestVibe(uint8_t req) {
  switch (req) {
    case V_OK:       startVibe(PAT_OK,      sizeof(PAT_OK) / 2); break;
    case V_UNKNOWN:  startVibe(PAT_UNKNOWN, sizeof(PAT_UNKNOWN) / 2); break;
    case V_TEST:     startVibe(PAT_TEST,    sizeof(PAT_TEST) / 2); break;
    case V_NOCONN:   startVibe(PAT_NOCONN,  sizeof(PAT_NOCONN) / 2); break;
    case V_CONNECT:  startVibe(PAT_CONNECT, sizeof(PAT_CONNECT) / 2); break;
    case V_DISCONN:  startVibe(PAT_DISCONN, sizeof(PAT_DISCONN) / 2); break;
    default: break;
  }
}

void updateVibe() {
  if (!vibePat) return;
  if (millis() - vibeT0 >= vibePat[vibeIdx]) {
    vibeIdx++;
    vibeT0 = millis();
    if (vibeIdx >= vibeLen) {
      digitalWrite(PIN_VIBE, LOW);
      vibePat = nullptr;
      return;
    }
    digitalWrite(PIN_VIBE, (vibeIdx % 2 == 0) ? HIGH : LOW);
  }
}

// ---------- Callbacks BLE ----------
class ServerCB : public NimBLEServerCallbacks {
  void onConnect(NimBLEServer* s, NimBLEConnInfo& info) override {
    bleConnected = true;
    pendingVibe = V_CONNECT;
    Serial.println("BLE: telefono conectado");
  }
  void onDisconnect(NimBLEServer* s, NimBLEConnInfo& info, int reason) override {
    bleConnected = false;
    pendingVibe = V_DISCONN;
    Serial.printf("BLE: desconectado (motivo %d)\n", reason);
    NimBLEDevice::startAdvertising();
  }
};

class CmdCB : public NimBLECharacteristicCallbacks {
  void onWrite(NimBLECharacteristic* c, NimBLEConnInfo& info) override {
    NimBLEAttValue v = c->getValue();
    if (v.length() == 0) return;
    uint8_t b = v.data()[0];
    if (b >= '0' && b <= '9') b -= '0';
    Serial.printf("BLE: comando %u\n", b);
    if (b == 1) pendingVibe = V_OK;
    else if (b == 2) pendingVibe = V_UNKNOWN;
    else if (b == 3) pendingVibe = V_TEST;
  }
};

void setupBLE() {
  NimBLEDevice::init(DEVICE_NAME);
  NimBLEServer* server = NimBLEDevice::createServer();
  server->setCallbacks(new ServerCB());

  NimBLEService* svc = server->createService(SERVICE_UUID);
  tagChar = svc->createCharacteristic(TAG_UUID, NIMBLE_PROPERTY::READ | NIMBLE_PROPERTY::NOTIFY);
  tagChar->setValue("");
  NimBLECharacteristic* cmd = svc->createCharacteristic(
      CMD_UUID, NIMBLE_PROPERTY::WRITE | NIMBLE_PROPERTY::WRITE_NR);
  cmd->setCallbacks(new CmdCB());
  svc->start();

  NimBLEAdvertising* adv = NimBLEDevice::getAdvertising();
  adv->setName(DEVICE_NAME);
  adv->addServiceUUID(SERVICE_UUID);
  adv->start();
  Serial.println("BLE: anunciando como " DEVICE_NAME);
}

// ---------- PN5180 ----------
void setupNFC() {
  nfc15693.begin();
  nfc15693.reset();

  uint8_t productVersion[2] = {0, 0};
  nfc15693.readEEprom(PRODUCT_VERSION, productVersion, sizeof(productVersion));
  Serial.printf("PN5180: version de producto %u.%u\n", productVersion[1], productVersion[0]);
  if (productVersion[1] == 0xFF) {
    Serial.println("PN5180: no responde. Revisa cableado SPI, 3.3V, 5V y GND.");
  }
}

String bytesToHex(const uint8_t* b, uint8_t len, bool reverse) {
  String s;
  char buf[3];
  for (uint8_t i = 0; i < len; i++) {
    sprintf(buf, "%02X", reverse ? b[len - 1 - i] : b[i]);
    s += buf;
  }
  return s;
}

// Devuelve el UID en hex o "" si no hay tag.
String pollISO15693() {
  nfc15693.reset();
  nfc15693.setupRF();
  uint8_t uid[8];
  if (nfc15693.getInventory(uid) == ISO15693_EC_OK) {
    return bytesToHex(uid, 8, true);   // la libreria lo entrega al reves
  }
  return "";
}

String pollISO14443() {
  nfc14443.reset();
  nfc14443.setupRF();
  uint8_t uid[10];
  int8_t len = nfc14443.readCardSerial(uid);
  if (len >= 4) {
    return bytesToHex(uid, len, false);
  }
  return "";
}

// ---------- Boton (por interrupcion: no se pierden pulsaciones aunque el lector este ocupado) ----------
volatile bool btnPressed = false;     // lo marca la interrupcion; se atiende en loop()
volatile uint32_t btnLastPress = 0;
volatile uint32_t btnLastRelease = 0;

void IRAM_ATTR onButtonChange() {
  uint32_t now = millis();
  if (digitalRead(PIN_BTN1) == LOW) {
    // Presion valida: el boton estaba suelto y estable, y no hubo otra presion muy reciente
    if (now - btnLastRelease >= BTN_DEBOUNCE_MS && now - btnLastPress >= BTN_LOCKOUT_MS) {
      btnPressed = true;
      btnLastPress = now;
    }
  } else {
    btnLastRelease = now;   // los rebotes al soltar quedan filtrados por este tiempo
  }
}

// Envia un evento al telefono por la misma via que los tags.
void sendEvent(const char* id) {
  Serial.printf("Evento: %s\n", id);
  if (bleConnected && tagChar) {
    tagChar->setValue(id);
    tagChar->notify();
  } else {
    requestVibe(V_NOCONN);
  }
}

void checkButton() {
  if (btnPressed) {
    btnPressed = false;
    sendEvent("BTN1");
  }
}

// ---------- Programa principal ----------
String lastUid = "";
uint32_t lastSeen = 0;
uint32_t lastPoll = 0;

void setup() {
  setCpuFrequencyMhz(80);   // ahorro de bateria: 80 MHz sobra para leer tags y BLE
  Serial.begin(115200);
  delay(500);
  Serial.println("\n=== Lector Magico v2.4 (ISO 15693 + ISO 14443A) ===");

  pinMode(PIN_VIBE, OUTPUT);
  digitalWrite(PIN_VIBE, LOW);
  pinMode(PIN_BTN1, INPUT_PULLUP);
  attachInterrupt(digitalPinToInterrupt(PIN_BTN1), onButtonChange, CHANGE);

  setupNFC();
  setupBLE();
  requestVibe(V_TEST);
}

void loop() {
  if (pendingVibe != V_NONE) {
    uint8_t req = pendingVibe;
    pendingVibe = V_NONE;
    requestVibe(req);
  }
  updateVibe();
  checkButton();

  if (lastUid.length() && millis() - lastSeen > TAG_GONE_MS) {
    Serial.println("Tag retirado: " + lastUid);
    lastUid = "";
  }

  if (millis() - lastPoll < POLL_INTERVAL_MS) return;
  lastPoll = millis();

  String hex = "";
  const char* tipo = "";
  if (READ_15693) {
    hex = pollISO15693();
    tipo = "ISO15693";
  }
  updateVibe();
  checkButton();
  if (hex.length() == 0 && READ_14443) {
    hex = pollISO14443();
    tipo = "ISO14443A";
  }
  if (hex.length() == 0) return;

  lastSeen = millis();
  if (hex == lastUid) return;
  lastUid = hex;

  Serial.printf("Tag detectado (%s): %s\n", tipo, hex.c_str());
  if (bleConnected && tagChar) {
    tagChar->setValue(hex.c_str());
    tagChar->notify();
  } else {
    requestVibe(V_NOCONN);
  }
}
