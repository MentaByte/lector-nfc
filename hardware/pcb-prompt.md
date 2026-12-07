# Prompt / especificación de la PCB v1

Usar como guía de diseño en EasyEDA (o como prompt en una herramienta con IA).

```
Diseña una PCB portadora de 2 capas (FR4, 1.6 mm, HASL) para un lector NFC portátil con batería.
La placa debe ser lo más compacta posible y caber en una caja pequeña de bolsillo.

COMPORTAMIENTO DE ENCENDIDO
- La batería queda SIEMPRE conectada al cargador de la XIAO (pads BAT+ / BAT−), para poder cargar
  con el equipo apagado y que el LED de carga de la XIAO indique bien cuándo termina.
- SW1 es un interruptor deslizante DPDT:
  - Polo A: conecta VBAT → VBAT_SW (entrada del elevador de 5 V del PN5180).
  - Polo B: conecta +3V3 → 3V3_SW (lógica del PN5180, módulo de vibración y LED).
- Con SW1 apagado: el elevador, el PN5180, la vibración y el LED quedan sin energía.
  La XIAO detecta 3V3_SW en bajo por D1 y entra en reposo profundo (deep sleep);
  despierta cuando D1 vuelve a alto.

COMPONENTES Y HUELLAS
- U1: Seeed Studio XIAO ESP32-C3. Huella SMD de pines castellados (21 x 17.8 mm),
  con pads bajo el módulo para sus pads traseros BAT+ y BAT−.
  USB-C en el borde de la placa y accesible. Conector U.FL accesible
  (la antena flexible se pega aparte, lejos del lector NFC).
- J2: header hembra 1x13, paso 2.54 mm, para el módulo PN5180, en este orden:
  1 +5V, 2 +3.3V, 3 RST, 4 NSS, 5 MOSI, 6 MISO, 7 SCK, 8 BUSY, 9 GND, 10 GPIO, 11 IRQ, 12 AUX, 13 REQ.
  (Verificar el orden con el módulo físico.)
- U2: módulo elevador de voltaje de salida fija 5 V, montado como módulo, con 4 pads:
  IN+, IN−, OUT+, OUT−. Medidas de pads como parámetro ajustable a mi módulo.
- J1: conector JST-PH 2.0 de 2 pines para batería LiPo 3.7 V. Marcar + y − en serigrafía.
- SW1: interruptor deslizante DPDT (6 pines), montaje lateral en el borde, mínimo 0.5 A.
- J3: header 1x3, paso 2.54 mm, para módulo de vibración (VCC, GND, IN).
- J4 (opcional): header 1x3 para LED WS2812 (VCC, DATA, GND).
- SW2 (opcional): pulsador táctil 6x6 mm.
- Pasivos 0805:
  R1 10k, R2 470k, R3 470k, R4 100k, R5 1k,
  C2 100nF, C3 10µF, C4 100nF,
  C1 100µF 10 V (electrolítico SMD pequeño o tantalio).

NETLIST
- VBAT: J1 pin +, U1 BAT+, SW1 polo A común, R2
- VBAT_SW: SW1 polo A salida, U2 IN+
- +5V: U2 OUT+, J2 pin 1, C1, C2
- +3V3: U1 3V3, SW1 polo B común, C3
- 3V3_SW: SW1 polo B salida, J2 pin 2, J3 VCC, J4 VCC, R1, R4, R5
- SW_SENSE: R5 (otro extremo), U1 D1
- VBAT_SENSE: unión de R2 y R3, C4, U1 D2
- GND: J1 pin −, U1 GND, U1 BAT−, U2 IN−, U2 OUT−, J2 pin 9, J3 GND, J4 GND,
       C1, C2, C3, C4, R3, R4, SW2
- PN_NSS: U1 D3, J2 pin 4, R1 (pull-up a 3V3_SW, NO a +3V3)
- PN_RST: U1 D6, J2 pin 3
- PN_BUSY: U1 D7, J2 pin 8
- VIBE: U1 D4, J3 IN
- LED: U1 D5, J4 DATA
- BTN1: U1 D0, SW2 (a GND)
- SPI_SCK: U1 D8, J2 pin 7
- SPI_MISO: U1 D9, J2 pin 6
- SPI_MOSI: U1 D10, J2 pin 5
- J2 pines 10, 11, 12, 13: sin conectar

Notas del netlist:
- R4 (100k) descarga 3V3_SW a GND cuando SW1 está apagado, para que D1 lea bajo.
- R5 (1k) protege D1.
- R1 va a 3V3_SW para no alimentar el PN5180 por su pin NSS cuando está apagado.
- R2/R3 de 470k para que el divisor de batería consuma poco en reposo.
- D1 y D2 son de los pocos pines del ESP32-C3 que permiten despertar del deep sleep y leer voltaje.

REGLAS DE DISEÑO
- La antena del módulo PN5180 es su propia bobina: ubicar J2 en un borde para que la zona de antena
  sobresalga fuera de la PCB. Si no es posible, zona de exclusión SIN cobre en ambas capas bajo toda
  el área de antena y al menos 10 mm alrededor.
- U2 (elevador conmutado) lo más lejos posible de la antena NFC y del conector de antena de la XIAO.
  Lazos de entrada y salida del elevador cortos.
- C1 y C2 lo más cerca posible del pin +5V de J2. C3 cerca del pin 3V3 de la XIAO.
- Pistas de potencia (VBAT, VBAT_SW, +5V, +3V3, 3V3_SW, GND) de al menos 0.5 mm. Señales de 0.25 mm.
- Pistas SPI cortas y directas entre U1 y J2.
- No agregar resistencias de pull-down en D8 ni D9 (pines de arranque del ESP32-C3).
- Plano de tierra en la capa inferior (excepto la zona de exclusión de la antena NFC),
  con vías de unión entre capas.
- 4 agujeros de montaje M2 en las esquinas.
- Serigrafía: nombre de pines en los headers, polaridad de la batería, ON/OFF en SW1 y la advertencia
  "U2: SOLO 5 V, verificar antes de conectar el PN5180".

ENTREGABLES
- Esquemático, lista de materiales (BOM) y archivos Gerber listos para JLCPCB o PCBWay.
```

## Diferencias con el prototipo en protoboard

| Señal | Protoboard | PCB v1 |
|---|---|---|
| PN_RST | D1 | D6 |
| PN_BUSY | D2 | D7 |
| Detección del interruptor | — | D1 |
| Medición de batería | (D0, opcional) | D2 |
| Botón | (D6/D7, opcional) | D0 |
| Interruptor | SPST en la batería | DPDT: corta el lector, no el cargador |

El firmware tendrá un ajuste para elegir entre los pines del protoboard y los de la PCB,
y la lógica de reposo profundo al apagar el interruptor.
