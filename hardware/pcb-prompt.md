# Prompt / especificación de la PCB v1

Usar como guía de diseño en EasyEDA (o como prompt en una herramienta con IA).

```
Diseña una PCB portadora de 2 capas (FR4, 1.6 mm, HASL) para un lector NFC portátil con batería.
La placa debe ser lo más compacta posible y caber en una caja pequeña de bolsillo.

ARQUITECTURA DE ALIMENTACIÓN
- La batería LiPo (3.7 V, 500 mAh) va SIEMPRE conectada a un módulo cargador TP4056 con protección
  (U3), que se carga por su propio USB-C.
- SW1 (interruptor deslizante) corta la salida del cargador hacia el resto del circuito.
  Con SW1 apagado el lector no consume nada y la batería carga normalmente.
- Después de SW1, un módulo elevador fijo de 5 V (U2) genera +5V para el PN5180 y para la XIAO
  (por su pin 5V, a través del diodo D1). La XIAO genera +3V3 para la lógica.
- Los pads BAT+ / BAT− de la XIAO NO se usan (su cargador interno queda sin batería).
- D1 (Schottky) evita que el elevador alimente el puerto USB del computador cuando se programa la
  XIAO con SW1 encendido, y que el USB alimente el riel +5V.

COMPONENTES Y HUELLAS
- U1: Seeed Studio XIAO ESP32-C3. Huella SMD de pines castellados (21 x 17.8 mm).
  USB-C en el borde de la placa y accesible. Conector U.FL accesible
  (la antena flexible se pega aparte, lejos del lector NFC).
- U3: módulo cargador TP4056 con protección y USB-C (aprox. 17 x 11 mm), montado como módulo.
  Pads: IN+, IN−, B+, B−, OUT+, OUT−. USB-C en el borde de la placa.
  Medidas de pads como parámetro ajustable a mi módulo.
- U2: módulo elevador de voltaje de salida fija 5 V, montado como módulo, con 4 pads:
  IN+, IN−, OUT+, OUT−. Medidas de pads como parámetro ajustable a mi módulo.
- J1: conector JST-PH 2.0 de 2 pines para la batería. Marcar + y − en serigrafía.
- SW1: interruptor deslizante SPDT de montaje lateral, en el borde, mínimo 1 A.
- D1: diodo Schottky SOD-123 (SS14, B5819W o similar), mínimo 1 A.
- J2: header hembra 1x13, paso 2.54 mm, para el módulo PN5180, en este orden:
  1 +5V, 2 +3.3V, 3 RST, 4 NSS, 5 MOSI, 6 MISO, 7 SCK, 8 BUSY, 9 GND, 10 GPIO, 11 IRQ, 12 AUX, 13 REQ.
  (Verificar el orden con el módulo físico.)
- J3: header 1x3, paso 2.54 mm, para módulo de vibración (VCC, GND, IN).
- J4 (opcional): header 1x3 para LED WS2812 (VCC, DATA, GND).
- SW2, SW3 (opcionales): pulsadores táctiles 6x6 mm.
- Pasivos 0805:
  R1 10k, R2 470k, R3 470k,
  C2 100nF, C3 10µF, C4 100nF, C5 10µF,
  C1 100µF 10 V (electrolítico SMD pequeño o tantalio).

NETLIST
- VBAT: J1 pin +, U3 B+
- GND: J1 pin −, U3 B−, U3 OUT−, U2 IN−, U2 OUT−, U1 GND, J2 pin 9, J3 GND, J4 GND,
       C1, C2, C3, C4, C5, R3, SW2, SW3
- VOUT: U3 OUT+, SW1 común
- VSYS: SW1 salida (posición ON), U2 IN+, C5, R2
- +5V: U2 OUT+, J2 pin 1, D1 ánodo, C1, C2
- 5V_XIAO: D1 cátodo, U1 pin 5V
- +3V3: U1 3V3, J2 pin 2, J3 VCC, J4 VCC, R1, C3
- VBAT_SENSE: unión de R2 y R3, C4, U1 D0
- PN_RST: U1 D1, J2 pin 3
- PN_BUSY: U1 D2, J2 pin 8
- PN_NSS: U1 D3, J2 pin 4, R1 (pull-up a +3V3)
- VIBE: U1 D4, J3 IN
- LED: U1 D5, J4 DATA
- BTN1: U1 D6, SW2 (a GND)
- BTN2: U1 D7, SW3 (a GND)
- SPI_SCK: U1 D8, J2 pin 7
- SPI_MISO: U1 D9, J2 pin 6
- SPI_MOSI: U1 D10, J2 pin 5
- U3 IN+ / IN−: sin conectar en la PCB (el módulo carga por su propio USB-C)
- J2 pines 10, 11, 12, 13: sin conectar

Notas del netlist:
- R2/R3 (470k + 470k) miden la batería después de SW1, así no consumen nada con el equipo apagado.
- La asignación de pines de la XIAO es la misma del prototipo en protoboard.

REGLAS DE DISEÑO
- La antena del módulo PN5180 es su propia bobina: ubicar J2 en un borde para que la zona de antena
  sobresalga fuera de la PCB. Si no es posible, zona de exclusión SIN cobre en ambas capas bajo toda
  el área de antena y al menos 10 mm alrededor.
- U2 (elevador conmutado) lo más lejos posible de la antena NFC y del conector de antena de la XIAO.
  Lazos de entrada y salida del elevador cortos. C5 junto a la entrada de U2.
- C1 y C2 lo más cerca posible del pin +5V de J2. C3 cerca del pin 3V3 de la XIAO.
- Los dos USB-C (XIAO para programar, U3 para cargar) en bordes de la placa, accesibles desde la caja.
- Pistas de potencia (VBAT, VOUT, VSYS, +5V, 5V_XIAO, GND) de al menos 0.6 mm.
  Señales de 0.25 mm. Pistas SPI cortas y directas entre U1 y J2.
- No agregar resistencias de pull-down en D8 ni D9 (pines de arranque del ESP32-C3).
- Plano de tierra en la capa inferior (excepto la zona de exclusión de la antena NFC),
  con vías de unión entre capas.
- 4 agujeros de montaje M2 en las esquinas.
- Serigrafía: nombre de pines en los headers, polaridad de la batería, ON/OFF en SW1,
  "CARGA" junto al USB-C de U3, "PROG" junto al de la XIAO, y la advertencia
  "U2: SOLO 5 V, verificar antes de conectar el PN5180".

ENTREGABLES
- Esquemático, lista de materiales (BOM) y archivos Gerber listos para JLCPCB o PCBWay.
```

## Notas

- **Corriente de carga del TP4056:** se fija con la resistencia RPROG del módulo (pin 2 del chip):
  corriente ≈ 1200 / R. Muchos módulos vienen con 1.2 kΩ (1 A). Para la batería de 500 mAh usar
  2.7–3 kΩ (unos 400–450 mA).
- Esta versión reemplaza al diseño anterior con interruptor DPDT y reposo profundo: el cargador
  separa la carga del lector, así que ya no hace falta.
