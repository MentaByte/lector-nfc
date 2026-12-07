# Conexiones

Todos los pines con el mismo nombre de red van conectados entre sí.

## XIAO ESP32-C3 (U1)

| Pin | Red | Nota |
|---|---|---|
| D0 (A0) | VBAT_SENSE | Opcional: medición de batería |
| D1 | PN_RST | |
| D2 | PN_BUSY | |
| D3 | PN_NSS | |
| D4 | VIBE | |
| D5 | LED | Opcional: LED WS2812 |
| D6 | BTN1 | Opcional: botón a GND |
| D7 | BTN2 | Opcional: botón a GND |
| D8 | SPI_SCK | Pin de arranque: sin pull-down |
| D9 | SPI_MISO | Pin de arranque: sin pull-down |
| D10 | SPI_MOSI | |
| 3V3 | +3V3 | |
| GND | GND | |
| BAT+ (pad trasero) | VBAT_SW | |
| BAT− (pad trasero) | GND | |

La antena U.FL de la XIAO debe estar siempre conectada.

## PN5180 (J2, 13 pines)

Verificar el orden contra el módulo físico.

| Pin | Red |
|---|---|
| +5V | +5V |
| +3.3V | +3V3 |
| RST | PN_RST |
| NSS | PN_NSS |
| MOSI | SPI_MOSI |
| MISO | SPI_MISO |
| SCK | SPI_SCK |
| BUSY | PN_BUSY |
| GND | GND |
| GPIO, IRQ, AUX, REQ | Sin conectar |

El +5V alimenta la parte de radio (alcance) y el +3.3V la lógica. Van separados, nunca unidos.

## Elevador de voltaje (U2)

Módulo "Multi-function Mini Boost" (5/8/9/12 V por pads). **Viene de fábrica en 12 V.**
Para 5 V hay que dejar los pads **A y B abiertos** y medir la salida antes de conectar el PN5180.

| Pin | Red |
|---|---|
| IN+ | VBAT_SW |
| IN− | GND |
| OUT+ | +5V |
| OUT− | GND |

## Módulo de vibración (J3)

| Pin | Red |
|---|---|
| VCC | +3V3 |
| GND | GND |
| IN | VIBE |

## Batería y encendido

| Elemento | Conexión |
|---|---|
| J1 batería + | VBAT |
| J1 batería − | GND |
| SW1 interruptor | VBAT ↔ VBAT_SW |

Para cargar la batería por USB, el interruptor debe estar encendido.
Mientras se programa por USB, la batería debe estar conectada y encendida (el PN5180 recibe sus 5 V del elevador).

## Pasivos recomendados para la PCB

| Ref | Valor | Conexión | Para qué |
|---|---|---|---|
| R1 | 10 kΩ | PN_NSS → +3V3 | Mantiene el PN5180 inactivo al arrancar |
| C1 | 100 µF | +5V → GND | Picos de corriente del PN5180, junto a J2 |
| C2 | 100 nF | +5V → GND | Desacople, junto a J2 |
| C3 | 10 µF | +3V3 → GND | Desacople, junto a la XIAO |
| R2 | 100 kΩ | VBAT_SW → VBAT_SENSE | Opcional: divisor de batería |
| R3 | 100 kΩ | VBAT_SENSE → GND | Opcional: divisor de batería |
| C4 | 100 nF | VBAT_SENSE → GND | Opcional: filtra la lectura |

## Opcionales

| Ref | Conexión |
|---|---|
| J4 LED WS2812 | +3V3, LED, GND |
| SW2 botón | BTN1 → GND |
| SW3 botón | BTN2 → GND |
