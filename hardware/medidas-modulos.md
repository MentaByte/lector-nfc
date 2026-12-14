# Medidas de los módulos

Tomadas con pie de metro sobre los módulos reales (fotos en `hardware/fotos/`).
La posición de los pads se estimó de las fotos: el error puede ser de ±0.5 mm.
**Antes de fabricar, imprimir la PCB a escala 1:1 y poner los módulos encima.**

## Cargador TP4056 con protección y USB-C (U3) — `fotos/cargador-tp4056.jpg`

| Dato | Valor |
|---|---|
| Placa | ≈ 15 × 19.5 mm (sin contar el USB-C, que sobresale ~1 mm) |
| USB-C | Centrado en un lado corto |
| Junto al USB-C | Agujeros **IN−** (izquierda) e **IN+** (derecha), a ~3 mm del borde |
| Lado opuesto al USB-C | 4 pads en el borde, de izquierda a derecha (USB arriba, componentes a la vista): **OUT−, B−, B+, OUT+** |

En la huella: IN+/IN− quedan sin conexión (solo anclaje mecánico, para que el módulo no se mueva al
enchufar el cable). Pads OUT/B a ±3.6 y ±6.0 mm del centro, alargados hacia el borde del módulo.

## Elevador "Multi-function Mini Boost" 5/8/9/12 V (U2) — `fotos/elevador-5v.jpg`

| Dato | Valor |
|---|---|
| Placa | ≈ 11.4 × 22 mm |
| Extremo de entrada | **IN+** (esquina) e **IN−** (centro), junto a los pads de configuración A y B |
| Extremo de salida | **OUT−** (esquina izquierda) y **OUT+** (esquina derecha, marcado "+") |
| Configuración | Pads A y B **abiertos** = 5 V (de fábrica viene en 12 V) |

## Módulo de vibración (J3) — `fotos/vibracion.webp`

| Dato | Valor |
|---|---|
| Placa | ≈ 24 × 26 mm (26 a lo largo del header) |
| Conector | 4 pines, paso 2.54 mm, en un borde: **GND, LED, MOT, VCC** |
| Uso | GND → GND, MOT → D4 (VIBE), VCC → 3V3. **LED sin conectar** (igual que en el prototipo) |

Antes la especificación decía 3 pines (VCC, GND, IN): el módulo real tiene 4 y el header J3 de la PCB
ahora es 1x4 con el mismo orden.

## Lector PN5180 (J2) — `fotos/pn5180.webp`

| Dato | Valor |
|---|---|
| Placa | **40 × 71 mm** (medido con calibrador) |
| Agujeros cerca del header | 2, a ≈ 24.3 mm de la fila del header y ≈ 34.4 mm entre centros (≈ 2.6 mm de cada borde); Ø ≈ 3.2 mm (M3) |
| Agujeros de la antena | 2, a ≈ 62 mm del header y ≈ 25.5 mm entre centros; caen bajo la XIAO y el TP4056, no se usan |
| Header | 13 agujeros en fila, paso 2.54 mm, en un lado corto |
| Orden (de un extremo al otro) | **5V, 3.3V, RST, NSS, MOSI, MISO, SCK, BUSY, GND, GPIO, IRQ, AUX, REQ** |
| Antena | Bobina en el extremo opuesto al header, con 4 agujeros de montaje alrededor |

Con el módulo boca arriba y el header hacia la PCB, el pin 5V queda a la izquierda: coincide con J2
(pin 1 = 5V a la izquierda). El módulo va por la **cara de atrás** de la PCB, encima de ella; H1 y H2 de la PCB coinciden con sus
agujeros cercanos al header (medidas de foto: verificar con la impresión 1:1).

## Seeed XIAO ESP32-C3 (U1)

Huella tomada del footprint oficial de Seeed (`OPL_Kicad_Library`, XIAO-ESP32-C3-SMD):
21 × 17.8 mm, 2 filas de 7 pines castellados a paso 2.54 mm.
