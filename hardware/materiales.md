# Lista de materiales

Todo lo que hay que comprar para armar la PCB v1 (`pcb/`) de **38 × 72.5 mm**. Las medidas de cada
pieza son las que espera su huella: si se compra otra variante, comparar con la columna "Medida".
La lista por referencia también está en `pcb/fabricacion/bom_completa.csv`.

## Módulos (se sueldan a mano)

| Ref | Cant. | Qué comprar | Medida que exige la PCB | Notas |
|---|---|---|---|---|
| U1 | 1 | **Seeed Studio XIAO ESP32-C3** (la original, no clones "C3 Super Mini") | 21 × 17.8 mm, 14 pines castellados | Trae antena U.FL: conectarla siempre |
| U3 | 1 | **Cargador TP4056 con protección (DW01 + 8205A), USB-C, versión mini** | 15 × 19.5 mm; pads OUT−, B−, B+, OUT+ en el borde opuesto al USB | El de la foto `fotos/cargador-tp4056.jpg`. **No** sirve el de 26 × 17 mm (micro-USB, más largo) |
| U2 | 1 | **"Multi-function Mini Boost" 5/8/9/12 V** (placa con pads A y B) | 11.4 × 22 mm, 4 pads IN+/IN−/OUT+/OUT− | El de `fotos/elevador-5v.jpg`. Dejar A y B **abiertos** = 5 V. Medir antes de conectar el PN5180 |
| — | 1 | **Módulo PN5180** (placa azul "PN5180-NFC", 13 pines) | ~40 mm de ancho; pines 5V, 3.3V, RST, NSS, MOSI, MISO, SCK, BUSY, GND, GPIO, IRQ, AUX, REQ | Va en J2 y sobresale de la placa por arriba |
| J3 | 1 | **Módulo de motor de vibración** de 4 pines (GND, LED, MOT, VCC) | **24 × 26 mm** (26 a lo largo del header), header de 4 pines a 2.54 mm en un costado | El de `fotos/vibracion.webp`. Va acostado sobre la placa (ver Armado) |
| — | 1 | **Batería LiPo 3.7 V 1000–1100 mAh** (tipo 503450 o 603450) con conector **JST-PH 2.0 mm** | ~50 × 34 × 5 mm | Va pegada detrás de la placa. Revisar la polaridad del cable (ver J1) |

## Componentes de la placa

Todo se suelda a mano con cautín: la PCB se pide **sin montaje** (solo la placa, ~US$4 + envío).
Resistencias y condensadores en tamaño **1206** (3.2 × 1.6 mm) con pads alargados ("HandSolder");
C2 y C4 son de patitas. Todo está en stock en Vistronica (sin importación). Q1 es la única pieza
pequeña: Vistronica no tiene un MOSFET canal P más grande que encienda con los 3–4.2 V de la batería.
Con punta fina (≤ 1 mm), flux y estaño de 0.5–0.6 mm alcanza; una pinza ayuda con Q1.

Piezas elegidas en **Vistronica** (vistronica.com), revisadas en su sitio en diciembre de 2026. Las
resistencias y condensadores vienen en bolsas de 10: **una bolsa de cada uno alcanza para 3 placas**.
El stock cambia: si algo está agotado, la última columna dice qué otros valores sirven.

| Ref | Por placa | Pieza | Encapsulado | Vistronica | Reemplazos que calzan |
|---|---|---|---|---|---|
| Q1 | 1 | MOSFET canal P **FDN340P** (20 V, 2 A) | SuperSOT-3 (= SOT-23) | VIS2885 | AO3401A, SI2301, IRLML6402 (SOT-23, canal P) |
| D1 | 1 | Diodo Schottky **SS14** (40 V, 1 A) | SMA / DO-214AC | VIS3899 | SS12–SS16, SS24 (SMA) |
| R1 | 1 | Resistencia 20 kΩ 1/4 W | **1206** | VIS4101 | 10k (VIS3232) o cualquier valor de 4.7k a 47k |
| R2, R3, R4 | 3 | Resistencia 150 kΩ 1/4 W | **1206** | VIS2941 | R2 = R3 cualquier par igual de 100k–1M; R4 47k–1M (680k VIS2926, 1M VIS2925) |
| C2, C4 | 2 | Condensador cerámico **104** (100 nF 50 V) **de patitas** | THT, paso 5 mm (si las patas vienen a 2.5 mm, se abren) | VIS3078 | Cualquier 100 nF de patitas |
| C3, C5 | 2 | Condensador de **tantalio** 4.7 µF 16 V | **1206 / caso A** (3216) | VIS4516 | 4.7 µF 25 V caso A (VIS4522), o 10 µF 1206 de ≥ 10 V |
| C1 | 1 | Electrolítico SMD **100 µF 16 V** | **6.3 × 5.4 mm** | VIS2993 | 47–220 µF ≥ 10 V, de 6.3 o 5 mm |
| SW1 | 1 | Interruptor deslizante lateral **SK12F14-G4** | 3 pines a **3.0 mm** + 2 patas | (ficha Vistronica) | Otro lateral de 3 pines a 3 mm |
| J1 | 1 | Conector **JST-PH 2.0 mm** 2 pines vertical, o los cables de la batería soldados directo | THT | — | — |
| J2 | 1 | Header **hembra** 1x13, paso 2.54 mm | THT | — | — |
| — | 1 | Header **macho** 1x13, 2.54 mm (para el PN5180, si no lo trae) | THT | — | — |
| J3 | 1 | Header **macho** 1x4, 2.54 mm, recto (suele venir con el módulo) | THT | — | — |
| J5 | — | Nada: se sueldan los cables de los botones directo en los agujeros | — | — | Header 1x3 si se prefiere |

### Polaridad

- **D1 (SS14):** la franja es el cátodo y va **hacia abajo**, del lado del interruptor.
- **C1:** el "+" de la serigrafía va en el pad de abajo. El electrolítico marca el **negativo** (franja oscura en la tapa).
- **C3 y C5 (tantalio):** al revés que el electrolítico, la franja del tantalio marca el **positivo**.
  En los dos el positivo va **abajo** (lado marcado en la serigrafía). Al revés se dañan.
- **Q1:** la pata que está sola va a la derecha. Confirmar en la hoja de datos del FDN340P: 1 compuerta, 2 fuente, 3 drenador.

### Sobre SW1

Huella propia (`SW_SK12F14_G4`) hecha con la ficha de Vistronica: 3 pines a 3.0 mm y 2 patas de
fijación a ±6.3 mm (agujeros ovalados con margen). **Comprobar con la impresión 1:1 antes de pedir**;
si las patas no calzan, se cortan: los 3 pines bastan para sujetarlo.

SW1 no lleva la corriente del lector: solo prende y apaga **Q1**, que es el que deja pasar la
batería al elevador. Por SW1 circulan unos pocos µA.

## Para la caja (no van en la placa)

| Cant. | Qué comprar | Para qué |
|---|---|---|
| 1 o 2 | Pulsador momentáneo normalmente abierto, de panel (12 mm o 16 mm) o táctil 6×6 / 12×12 mm | PLAY (obligatorio) y BTN2 (opcional) |
| 1 | Cable Dupont hembra de 3 vías (o 3 cables hembra–hembra de 10–15 cm) | Unir J5 con los pulsadores |
| 3 | Tornillos M2 × 5 mm + 3 separadores M2 (o tuercas) | Los 3 agujeros de montaje de 2.2 mm |
| — | Cinta doble faz de espuma (~1 mm) | Pegar el módulo de vibración a la placa |
| — | Cinta kapton o espuma fina | Entre la batería y la parte trasera de la placa |

Conexión de los botones en **J5** (marcado PLY / GND / BT2 en la placa):

```
J5 pin 1 PLY ──[pulsador PLAY]── J5 pin 2 GND ──[pulsador BTN2]── J5 pin 3 BT2
```

Cada pulsador va entre su pin y GND (el del medio). No necesitan resistencias: la XIAO usa sus pull-up internos.

## Tags NFC

| Componente | Nota |
|---|---|
| Tags ISO 15693 (ICODE SLIX / SLIX2) | Recomendados por alcance; lo más grandes posible |
| Tags ISO 14443A (NTAG / MIFARE) | Los que vienen con el módulo; menor alcance |

## Futuro

| Componente | Para qué |
|---|---|
| XIAO ESP32-C3 adicional | Placa de efectos por ESP-NOW |
| Servos, solenoides, relés, LEDs | Actuadores para efectos de magia |
| Anillos / pulseras NFC | Disparar cues con la mano |
