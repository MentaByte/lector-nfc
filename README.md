# Lector Mágico

Sistema de cues para shows de magia inspirado en SOLO: un lector NFC/RFID inalámbrico y escondido
detecta tags en props, anillos o el escenario, y dispara música en un teléfono Android (por Bluetooth)
o efectos físicos en otras placas (por ESP-NOW).

## Estado actual (diciembre 2026)

- [x] Prototipo en protoboard funcionando: XIAO ESP32-C3 + PN5180 + vibración + botón
- [x] Alimentación: LiPo 1000–1100 mAh → cargador TP4056 con protección → interruptor → elevador fijo 5 V
- [x] Lectura de tags ISO 15693 e ISO 14443A
- [x] Envío del UID al teléfono por Bluetooth LE y vibración de confirmación según la respuesta
- [x] Botón de play/pausa en D7 (por interrupción)
- [x] App Android de prueba (APK propia, sin Google Play) con reproductor interno
- [ ] **PCB de 2 capas (EasyEDA)**: especificación lista en `hardware/pcb-prompt.md`, falta diseñarla
- [ ] Diodo Schottky entre el elevador y el pin 5V de la XIAO (para usar el monitor serie con el lector encendido)
- [ ] Medición de batería y aviso de batería baja (el divisor ya está en el diseño de la PCB, en D0)
- [ ] Placas de efecto por ESP-NOW
- [ ] Seguridad: firma HMAC en tags, ESP-NOW cifrado, BLE con emparejamiento
- [ ] LED RGB (D5)

## Para diseñar la PCB

Todo lo necesario está en **`hardware/pcb-prompt.md`**: arquitectura de alimentación, componentes,
netlist completo, reglas de diseño y medidas pendientes. Es autocontenido y se puede pegar tal cual
en otra sesión o herramienta. El cableado actual del prototipo está en `hardware/conexiones.md`.

## Estructura

| Carpeta | Contenido |
|---|---|
| `firmware/` | Sketches de Arduino, una carpeta por versión |
| `hardware/` | Especificación de la PCB, conexiones y lista de materiales |
| `docs/` | Protocolo Bluetooth y decisiones del proyecto |
| `app-android/` | App Android de prueba (se compila sola en GitHub Actions; la APK queda en Releases) |

## Firmware

| Versión | Qué hace |
|---|---|
| v1 | Lee solo ISO 15693, BLE y vibración |
| v2 | **Versión actual (2.4).** ISO 15693 + ISO 14443A, ahorro de batería, botón play/pausa en D7 por interrupción |
| v3 | Experimento: destellos de diagnóstico con el LED del módulo de vibración (en pausa, basado en v2.0) |

## App Android

Última versión: 0.7 (Releases del repositorio). Conecta con el lector, reproduce canciones elegidas del
teléfono y responde al lector para la vibración de confirmación.

| Tag / evento | Acción |
|---|---|
| 2BC68D5D | Play |
| 0BD8715D | Pausa |
| 0BD8725D | Siguiente |
| 802FC85C | Play / pausa (alterna) |
| BTN1 (botón en D7) | Play / pausa (alterna) |

## Cómo compilar el firmware

1. Arduino IDE con el paquete de placas **esp32** de Espressif, placa **XIAO_ESP32C3**,
   y **USB CDC On Boot: Enabled**.
2. Librerías:
   - **NimBLE-Arduino** (h2zero) 2.x, desde el gestor de librerías.
   - **PN5180-Library**, fork de tueddy: https://github.com/tueddy/PN5180-Library (instalar como .ZIP).
     No tener instalada a la vez la versión de ATrappmann.
3. Si falla la carga: mantener **BOOT**, pulsar **RESET**, soltar **BOOT** y volver a subir.
4. Mientras no esté el diodo Schottky, **apagar el interruptor antes de conectar el USB de la XIAO**.

Ver `hardware/conexiones.md` para el cableado y `docs/protocolo-ble.md` para el protocolo con el teléfono.
