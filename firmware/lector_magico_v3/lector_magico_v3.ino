/*
  Lector Magico - Prototipo 1, version 3
  XIAO ESP32-C3 + PN5180 + motor de vibracion + Bluetooth LE

  v2: lee tags ISO 15693 (ICODE SLIX) y tambien ISO 14443A
  (MIFARE, NTAG, la mayoria de anillos y stickers NFC).

  v3: usa el LED del modulo de vibracion para diagnostico con destellos
  muy cortos (el motor no alcanza a arrancar):
    - 1 destello cada 2 s     -> esperando conexion del telefono
    - 2 destellos cada 4 s    -> telefono conectado
    - 1 destello al leer tag  -> el PN5180 leyo un tag
    - destellos rapidos sin parar -> el PN5180 no responde (revisar cableado)
  Las vibraciones normales tambien encienden el LED.
  Para el show: poner DIAG_LED en false.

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

// ---------- Bluetooth ----------
#define DEVICE_NAME  "LectorM"
#define SERVICE_UUID "8f3e0001-6b2a-4c1d-9e5f-2a7b3c4d5e01"
#define TAG_UUID     "8f3e0002-6b2a-4c1d-9e5f-2a7b3c4d5e01"
#define CMD_UUID     "8f3e0003-6b2a-4c1d-9e5f-2a7b3c4d5e01"

// ---------- Ajustes de lectura ----------
#define POLL_INTERVAL_MS  30    // pausa entre ciclos de busqueda
#define TAG_GONE_MS       800   // tiempo sin verlo para considerar que el tag se alejo
#define READ_15693        true  // poner en false para buscar solo un tipo (mas rapido)
#define READ_14443        true

// ---------- Diagnostico con el LED del modulo de vibracion ----------
#define DIAG_LED          true  // false = sin destellos (modo show)
#define FLASH_MS          12    // duracion del destello; si el motor da "tics", bajar a 6-8
#define FLASH_GAP_MS      150   // pausa entre destellos de un mismo grupo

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

// ---------- Destellos de diagnostico (sin bloquear) ----------
uint8_t flashesLeft = 0;     // destellos pendientes del grupo actual
bool flashOn = false;
uint32_t flashT0 = 0;
bool nfcOk = true;           // false si el PN5180 no respondio al arrancar

void flash(uint8_t n) {
  if (!DIAG_LED || vibePat) return;   // no interrumpir una vibracion en curso
  flashesLeft = n;
  flashOn = false;
  flashT0 = millis() - FLASH_GAP_MS;  // empezar de inmediato
}

void updateFlash() {
  if (vibePat) {                      // una vibracion tiene prioridad
    flashesLeft = 0;
    flashOn = false;
    return;
  }
  uint32_t now = millis();
  if (flashOn) {
    if (now - flashT0 >= FLASH_MS) {
      digitalWrite(PIN_VIBE, LOW);
      flashOn = false;
      flashT0 = now;
    }
  } else if (flashesLeft > 0 && now - flashT0 >= FLASH_GAP_MS) {
    digitalWrite(PIN_VIBE, HIGH);
    flashOn = true;
    flashT0 = now;
    flashesLeft--;
  }
}

// Latido segun el estado: esperando, conectado o error del PN5180
uint32_t lastBeat = 0;
void heartbeat() {
  if (!DIAG_LED) return;
  uint32_t now = millis();
  if (!nfcOk) {
    if (now - lastBeat >= 300) { lastBeat = now; flash(1); }
  } else if (bleConnected) {
    if (now - lastBeat >= 4000) { lastBeat = now; flash(2); }
  } else {
    if (now - lastBeat >= 2000) { lastBeat = now; flash(1); }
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
  if (productVersion[1] == 0xFF || (productVersion[0] == 0 && productVersion[1] == 0)) {
    Serial.println("PN5180: no responde. Revisa cableado SPI, 3.3V, 5V y GND.");
    nfcOk = false;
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

// ---------- Programa principal ----------
String lastUid = "";
uint32_t lastSeen = 0;
uint32_t lastPoll = 0;

void setup() {
  Serial.begin(115200);
  delay(500);
  Serial.println("\n=== Lector Magico v3 (ISO 15693 + ISO 14443A, LED diagnostico) ===");

  pinMode(PIN_VIBE, OUTPUT);
  digitalWrite(PIN_VIBE, LOW);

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
  updateFlash();
  heartbeat();

  if (!nfcOk) return;   // sin PN5180 no tiene sentido buscar tags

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
  updateFlash();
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
    flash(1);              // confirma la lectura; la vibracion llega cuando responda el telefono
    lastBeat = millis();   // que el latido no se confunda con este destello
  } else {
    requestVibe(V_NOCONN);
  }
}
