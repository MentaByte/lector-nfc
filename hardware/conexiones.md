# Conexiones

Todos los pines con el mismo nombre de red van conectados entre sí.

## XIAO ESP32-C3 (U1)

| Pin | Red | Nota |
|---|---|---|
| D0 (A0) | VBAT_SENSE | Opcional: medición de batería |
| D1 | PN_RST | |
| D2 | PN_BUSY | |
| D3 | PN_NSS | |
| D4 | VIBE | Pin MOT del módulo de vibración |
| D5 | — | Libre (sin LED WS2812) |
| D6 | BTN2 | Opcional: botón a GND |
| D7 | BTN1 | Botón play/pausa: a GND |
| D8 | SPI_SCK | Pin de arranque: sin pull-down |
| D9 | SPI_MISO | Pin de arranque: sin pull-down |
| D10 | SPI_MOSI | |
| 3V3 | +3V3 | |
| GND | GND | |
| 5V | +5V (salida del elevador) | |
| BAT+ / BAT− | Sin conectar | |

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

## Alimentación (cargador TP4056 + elevador)

```
Batería + ──► B+  [Cargador TP4056]  OUT+ ──► Interruptor ──► IN+  [Elevador 5 V]  OUT+ ──┬──► 5V (VBUS) de la XIAO
Batería − ──► B−                     OUT− ──────────────────► IN−                  OUT− ──┤
                                                                                         └──► +5V del PN5180
Todas las tierras (−) unidas.
```

| Elemento | Conexión |
|---|---|
| Batería + / − | B+ / B− del cargador (siempre conectada) |
| Cargador OUT+ | Q1 (FDN340P, controlado por el interruptor) → IN+ del elevador |
| Cargador OUT− | GND |
| Elevador OUT+ | Pin 5V de la XIAO y +5V del PN5180 |
| Elevador OUT− | GND |
| Pads BAT+ / BAT− de la XIAO | Sin conectar |

El elevador viene de fábrica en 12 V: dejar los pads **A y B abiertos** (5 V) y medir antes de conectar.

- **Cargar**: con el interruptor apagado, por el USB-C del cargador. LED rojo cargando, verde lleno.
- **Programar**: apagar el interruptor antes de conectar el USB de la XIAO. Si no, el elevador y el
  USB del computador quedan unidos por el pin 5V. (En la PCB lo evita un diodo Schottky.)
- **Corriente de carga**: el TP4056 carga a ~0.8–1 A, adecuado para la batería de 1000–1100 mAh.
  Con una batería más pequeña habría que bajarla cambiando la resistencia RPROG (ver `pcb-prompt.md`).

## Pasivos recomendados para la PCB

| Ref | Valor | Conexión | Para qué |
|---|---|---|---|
| R1 | 20 kΩ | PN_NSS → +3V3 | Mantiene el PN5180 inactivo al arrancar |
| C1 | 100 µF | +5V → GND | Picos de corriente del PN5180, junto a J2 |
| C2 | 100 nF | +5V → GND | Desacople, junto a J2 |
| C3 | 4.7 µF tantalio | +3V3 → GND | Desacople, junto a la XIAO |
| R2 | 150 kΩ | Salida del interruptor → VBAT_SENSE | Opcional: divisor de batería |
| R3 | 150 kΩ | VBAT_SENSE → GND | Opcional: divisor de batería |
| C4 | 100 nF | VBAT_SENSE → GND | Opcional: filtra la lectura |

## Opcionales

| Ref | Conexión |
|---|---|
| J3 vibración (1x4) | GND, LED (sin conectar), MOT = VIBE, VCC = +3V3 |
| J5 botones (1x3) | PLY = BTN1 (D7), GND, BT2 = BTN2 (D6); cada pulsador de la caja entre su pin y GND |
| Q1 FDN340P + R4 150k | Interruptor de encendido: fuente = OUT+ del cargador, drenador = IN+ del elevador. SW1 une la compuerta a GND (encendido); R4 la sube a OUT+ (apagado) |
