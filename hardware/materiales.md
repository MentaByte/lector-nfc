# Lista de materiales

Todo lo que hay que comprar para armar la PCB v1 (`pcb/`) de **38 × 68 mm**. Las medidas de cada
pieza son las que espera su huella: si se compra otra variante, comparar con la columna "Medida".
La lista por referencia también está en `pcb/fabricacion/bom_completa.csv`.

Los códigos LCSC son los que usa `bom_jlcpcb.csv`. Revisar stock y que la ficha coincida antes de pedir.

## Módulos (se sueldan a mano)

| Ref | Cant. | Qué comprar | Medida que exige la PCB | Notas |
|---|---|---|---|---|
| U1 | 1 | **Seeed Studio XIAO ESP32-C3** (la original, no clones "C3 Super Mini") | 21 × 17.8 mm, 14 pines castellados | Trae antena U.FL: conectarla siempre |
| U3 | 1 | **Cargador TP4056 con protección (DW01 + 8205A), USB-C, versión mini** | 15 × 19.5 mm; pads OUT−, B−, B+, OUT+ en el borde opuesto al USB | El de la foto `fotos/cargador-tp4056.jpg`. **No** sirve el de 26 × 17 mm (micro-USB, más largo) |
| U2 | 1 | **"Multi-function Mini Boost" 5/8/9/12 V** (placa con pads A y B) | 11.4 × 22 mm, 4 pads IN+/IN−/OUT+/OUT− | El de `fotos/elevador-5v.jpg`. Dejar A y B **abiertos** = 5 V. Medir antes de conectar el PN5180 |
| — | 1 | **Módulo PN5180** (placa azul "PN5180-NFC", 13 pines) | ~40 mm de ancho; pines 5V, 3.3V, RST, NSS, MOSI, MISO, SCK, BUSY, GND, GPIO, IRQ, AUX, REQ | Va en J2 y sobresale de la placa por arriba |
| J3 | 1 | **Módulo de motor de vibración** de 4 pines (GND, LED, MOT, VCC) | 24 × 24 mm, header de 4 pines a 2.54 mm en un costado | El de `fotos/vibracion.webp`. Va acostado sobre la placa (ver Armado) |
| — | 1 | **Batería LiPo 3.7 V 1000–1100 mAh** (tipo 503450 o 603450) con conector **JST-PH 2.0 mm** | ~50 × 34 × 5 mm | Va pegada detrás de la placa. Revisar la polaridad del cable (ver J1) |

## Componentes de la placa

Todo se suelda a mano con cautín: la PCB se pide **sin montaje** (solo la placa, ~US$4 + envío).
Las resistencias y condensadores 0805 tienen pads alargados ("HandSolder") para que sea fácil.
Con punta fina (≤ 1 mm), flux y estaño de 0.5–0.6 mm alcanza; una pinza ayuda con Q1 y los 0805.

Los códigos LCSC sirven para comprar en lcsc.com (mínimos de 10–100 unidades, cuestan centavos).
En AliExpress o en una tienda local sirve cualquier pieza con el mismo valor y encapsulado:
un kit de resistencias 0805 y otro de condensadores 0805 cubre R1–R4 y C2–C5.

| Ref | Cant. | Valor / pieza exacta | Encapsulado / medida | LCSC |
|---|---|---|---|---|
| Q1 | 1 | MOSFET canal P **AO3401A** (30 V, 4 A) | SOT-23 | C15127 |
| R4 | 1 | Resistencia 100 kΩ 1 % | 0805 | C149504 |
| R1 | 1 | Resistencia 10 kΩ 1 % | 0805 | C17414 |
| R2, R3 | 2 | Resistencia 470 kΩ 1 % (divisor de batería, opcional) | 0805 | C17709 |
| C2, C4 | 2 | Condensador 100 nF 50 V X7R | 0805 | C49678 |
| C3, C5 | 2 | Condensador 10 µF 25 V X5R | 0805 | C15850 |
| D1 | 1 | Diodo Schottky **B5819W** (40 V, 1 A) | SOD-123 | C8598 |
| C1 | 1 | Electrolítico SMD **100 µF 10 V** (o 16 V) | **5 × 5.4 mm** (diámetro 5 mm, alto 5.4 mm) | C2891567 (verificar 5 × 5.4 mm) |
| SW1 | 1 | Interruptor deslizante **SHOU HAN SK12D07VG4** (SPDT, lateral, THT) | 3 pines a **2.0 mm** + 2 patas de fijación | C393937 |
| J1 | 1 | Conector **JST-PH B2B-PH-K-S** (2 pines, vertical, paso 2.0 mm) | THT | C131337 |
| J2 | 1 | Header **hembra** 1x13, paso 2.54 mm, recto | THT | — |
| — | 1 | Header **macho** 1x13, paso 2.54 mm, recto (para el PN5180, si no lo trae soldado) | THT | — |
| J3 | 1 | Header **macho** 1x4, paso 2.54 mm, **recto** (normalmente viene con el módulo) | THT | — |
| J5 | 1 | Header **macho** 1x3, paso 2.54 mm, recto | THT | — |

### Sobre SW1

La huella es la de KiCad `SW_Slide_SPDT_Angled_CK_OS102011MA1Q` (3 pines a 2.0 mm, palanca hacia el
borde). El SK12D07VG4 tiene el mismo paso; cualquier interruptor "SK12D07" o "OS102011MA1Q" lateral
de 3 pines a 2 mm también calza. Antes de pedir, comparar sus patas de fijación con la huella
(en LCSC "Footprint" o con la impresión 1:1).

Ya **no** necesita aguantar la corriente del lector: SW1 solo prende y apaga **Q1** (AO3401A), que es
el que deja pasar la batería al elevador. Por SW1 circulan unos pocos µA, así que cualquier
interruptor de este tamaño sirve.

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
