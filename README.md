# Lector Mágico

Sistema de cues para shows de magia inspirado en SOLO: un lector NFC/RFID inalámbrico y escondido
detecta tags en props, anillos o el escenario, y dispara música en un teléfono Android (por Bluetooth)
o efectos físicos en otras placas (por ESP-NOW).

## Estado actual

- [x] Prototipo en protoboard funcionando (XIAO ESP32-C3 + PN5180 + vibración + LiPo)
- [x] Lectura de tags ISO 15693 e ISO 14443A
- [x] Envío del UID al teléfono por Bluetooth LE (probado con nRF Connect)
- [x] Retroalimentación por vibración según la respuesta del teléfono
- [ ] Diseño de PCB de 2 capas (EasyEDA)
- [ ] App Android (APK propia, sin Google Play) — versión de prueba en `app-android/`
- [ ] Placas de efecto por ESP-NOW
- [ ] Seguridad: firma HMAC en tags, ESP-NOW cifrado, BLE con emparejamiento
- [ ] LED RGB, botones y medición de batería

## Estructura

| Carpeta | Contenido |
|---|---|
| `firmware/` | Sketches de Arduino, una carpeta por versión |
| `hardware/` | Conexiones, lista de materiales y diseño de PCB |
| `docs/` | Protocolo Bluetooth, decisiones y notas del proyecto |
| `app-android/` | App Android de prueba (se compila sola en GitHub Actions) |

## Versiones del firmware

| Versión | Qué hace |
|---|---|
| v1 | Lee solo ISO 15693, BLE y vibración |
| v2 | **Versión actual (2.2).** Lee ISO 15693 e ISO 14443A; ajustada para ahorrar batería |
| v3 | v2 + destellos de diagnóstico con el LED del módulo de vibración (en pausa) |

## Cómo compilar

1. Arduino IDE con el paquete de placas **esp32** de Espressif, placa **XIAO_ESP32C3**,
   y **USB CDC On Boot: Enabled**.
2. Librerías:
   - **NimBLE-Arduino** (h2zero) 2.x, desde el gestor de librerías.
   - **PN5180-Library**, fork de tueddy: https://github.com/tueddy/PN5180-Library (instalar como .ZIP).
     No tener instalada a la vez la versión de ATrappmann.
3. Si falla la carga: mantener **BOOT**, pulsar **RESET**, soltar **BOOT** y volver a subir.

Ver `hardware/conexiones.md` para el cableado y `docs/protocolo-ble.md` para probar con el teléfono.
