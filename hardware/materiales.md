# Lista de materiales (prototipo)

| Cantidad | Componente | Nota |
|---|---|---|
| 1 | Seeed Studio XIAO ESP32-C3 | Incluye antena U.FL |
| 1 | Módulo PN5180 (placa azul "PN5180-NFC") | Lee ISO 15693 e ISO 14443 |
| 1 | Cargador TP4056 con protección y USB-C | Ajustar corriente de carga a la batería |
| 1 | Elevador "Multi-function Mini Boost" 5/8/9/12 V | Configurar en 5 V (pads A y B abiertos) |
| 1 | Módulo de motor de vibración | Ya trae transistor y diodo; tiene LED |
| 1 | Batería LiPo 3.7 V, 1000–1100 mAh (tipo 503450) | Revisar polaridad del conector |
| 1 | Interruptor deslizante | |
| — | Tags ISO 15693 (ICODE SLIX / SLIX2) | Recomendados por alcance; lo más grandes posible |
| — | Tags ISO 14443A (NTAG / MIFARE) | Los que vienen con el módulo; menor alcance |

## Para la PCB

Lista completa con referencias y códigos LCSC: `pcb/fabricacion/bom_completa.csv`.

| Cantidad | Componente |
|---|---|
| 1 | Conector JST-PH 2.0, 2 pines, vertical (B2B-PH-K) |
| 1 | Header hembra 1x13, 2.54 mm |
| 1 | Header 1x4, 2.54 mm (vibración) |
| 1 | Header 1x3, 2.54 mm (LED WS2812, opcional) |
| 1 | Resistencia 10 kΩ 0805 |
| 2 | Resistencia 470 kΩ 0805 (opcional) |
| 1 | Diodo Schottky SS14 / B5819W (SOD-123) |
| 2 | Condensador 100 nF 0805 |
| 2 | Condensador 10 µF 0805 |
| 1 | Condensador 100 µF 10 V, electrolítico SMD 5 × 5.4 mm |
| 1 | Interruptor deslizante lateral SPDT, 3 pines a 2 mm (tipo SK12D07), ≥ 0.5 A |
| 4 | Tornillos M2 (opcional) |
| 2 | Pulsador táctil 6x6 mm (opcional) |
| 1 | LED WS2812B pequeño (opcional) |

## Futuro

| Componente | Para qué |
|---|---|
| XIAO ESP32-C3 adicional | Placa de efectos por ESP-NOW |
| Servos, solenoides, relés, LEDs | Actuadores para efectos de magia |
| Anillos / pulseras NFC | Disparar cues con la mano |
