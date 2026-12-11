# Prompt / especificación de la PCB v1

> **Diseño hecho:** ver `hardware/pcb/`. Las medidas pendientes se tomaron de los módulos reales
> (`hardware/medidas-modulos.md`). Cambios respecto a este texto: J3 es 1x4 (GND, LED, MOT, VCC),
> J1 es JST-PH vertical, no hay J4 (sin LED WS2812; D5 queda libre), la placa quedó de 38 × 72.5 mm con 3 agujeros
> y el PN5180 va en línea, saliendo de la placa. El módulo de vibración va montado sobre la placa; los botones
> no van en la placa sino en la caja, por cable a J5 (1x3: PLAY, GND, BTN2). SW1 no corta la corriente: maneja
> la compuerta de Q1 (FDN340P, canal P) con R4 de 100k, así que VOUT → Q1 → VSYS.
> Piezas para soldar a mano de Vistronica: D1 SS14 (SMA), R1 0603, R2/R3 100k, C1 6.3 mm, SW1 SK12F14-G4. Lista de compra: `hardware/materiales.md`.

Prompt autocontenido para la sesión de diseño de la PCB (EasyEDA o herramienta con IA).
Repositorio del proyecto: https://github.com/MentaByte/lector-nfc

```
CONTEXTO
Estoy diseñando la PCB de un "lector mágico": un lector NFC/RFID portátil y escondido para shows de magia.
Detecta tags (ISO 15693 e ISO 14443A) con un módulo PN5180, envía el UID por Bluetooth LE a una app
Android que reproduce música, y vibra como confirmación. El prototipo en protoboard ya funciona.
Lo voy a diseñar en EasyEDA Pro para fabricar en JLCPCB. Necesito una PCB portadora de 2 capas sobre la
que van montados módulos comerciales (no chips sueltos).

OBJETIVO
PCB de 2 capas (FR4, 1.6 mm, HASL), lo más compacta posible. Idealmente no más grande que la batería
(LiPo 1000–1100 mAh, formato plano tipo 503450: aprox. 34 x 50 x 5 mm) para montar la batería
pegada detrás de la placa y que todo quepa en una caja de bolsillo.

ARQUITECTURA DE ALIMENTACIÓN
- La batería LiPo (3.7 V, 1000–1100 mAh) va SIEMPRE conectada al módulo cargador U3
  (TP4056 con protección DW01 + MOSFET, USB-C, carga a ~0.8–1 A, adecuado para esta batería).
  El módulo protege contra sobredescarga, sobrecorriente y cortocircuito.
- SW1 (interruptor deslizante) corta la salida OUT+ del cargador hacia el resto del circuito.
  Con SW1 apagado el lector no consume nada y la batería carga normalmente por el USB-C de U3.
- Después de SW1, un módulo elevador de salida fija 5 V (U2) genera +5V para el PN5180 (parte de radio)
  y para la XIAO (por su pin 5V, a través del diodo Schottky D1). La XIAO genera +3V3 para la lógica
  del PN5180, el módulo de vibración y el LED.
- Los pads BAT+ / BAT− de la XIAO NO se usan.
- D1 evita que el elevador alimente el puerto USB del computador cuando se programa la XIAO con SW1
  encendido, y que el USB alimente el riel +5V. Así se puede usar el monitor serie con el lector leyendo.

COMPONENTES Y HUELLAS
- U1: Seeed Studio XIAO ESP32-C3. Huella SMD de pines castellados (21 x 17.8 mm).
  Su USB-C (programación) en un borde de la placa. Conector U.FL accesible
  (la antena flexible se pega aparte, lejos de la antena NFC).
- U3: módulo cargador TP4056 con protección y USB-C, montado como módulo (aprox. 17 x 11 mm).
  Pads: IN+, IN−, B+, B−, OUT+, OUT−. Su USB-C (carga) en un borde de la placa.
- U2: módulo elevador "Multi-function Mini Boost" (5/8/9/12 V por pads de soldadura, configurado en 5 V),
  montado como módulo, aprox. 22 x 12 mm, con 4 pads: IN+, IN−, OUT+, OUT−.
- J1: conector JST-PH 2.0 de 2 pines para la batería. Marcar + y − en serigrafía.
- SW1: interruptor deslizante SPDT de montaje lateral, en el borde, mínimo 1 A.
- D1: diodo Schottky SOD-123 (SS14, B5819W o similar), mínimo 1 A.
- J2: header hembra 1x13, paso 2.54 mm, para el módulo PN5180 (placa azul "PN5180-NFC"), en este orden:
  1 +5V, 2 +3.3V, 3 RST, 4 NSS, 5 MOSI, 6 MISO, 7 SCK, 8 BUSY, 9 GND, 10 GPIO, 11 IRQ, 12 AUX, 13 REQ.
- J3: header 1x3, paso 2.54 mm, para el módulo de vibración (VCC, GND, IN).
- J4 (opcional): header 1x3 para LED WS2812 (VCC, DATA, GND).
- SW2: pulsador táctil 6x6 mm (play/pausa). SW3 (opcional): pulsador táctil 6x6 mm.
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
- BTN1: U1 D7, SW2 (a GND)   (play/pausa)
- BTN2: U1 D6, SW3 (a GND)
- SPI_SCK: U1 D8, J2 pin 7
- SPI_MISO: U1 D9, J2 pin 6
- SPI_MOSI: U1 D10, J2 pin 5
- U3 IN+ / IN−: sin conectar (el módulo carga por su propio USB-C)
- J2 pines 10, 11, 12, 13: sin conectar

Notas del netlist:
- R2/R3 (470k + 470k) miden la batería después de SW1: no consumen nada con el equipo apagado.
- R1 mantiene el PN5180 inactivo al arrancar para que no interfiera con los pines de arranque.
- La asignación de pines de la XIAO es la misma del prototipo (el firmware actual sirve sin cambios).

REGLAS DE DISEÑO
- La antena del PN5180 es su propia bobina de cobre: ubicar J2 en un borde para que la zona de antena
  del módulo sobresalga fuera de la PCB. Si no es posible, zona de exclusión SIN cobre en ambas capas
  bajo toda el área de antena y al menos 10 mm alrededor.
- U2 (elevador conmutado) lo más lejos posible de la antena NFC y del conector de antena de la XIAO.
  Lazos de entrada y salida cortos. C5 junto a la entrada de U2.
- C1 y C2 lo más cerca posible del pin +5V de J2. C3 cerca del pin 3V3 de la XIAO.
- Los dos USB-C (XIAO = programar, U3 = cargar) en bordes de la placa, accesibles desde la caja.
- Pistas de potencia (VBAT, VOUT, VSYS, +5V, 5V_XIAO, GND) de al menos 0.8 mm (corrientes de hasta 1 A).
  Señales de 0.25 mm. Pistas SPI cortas y directas entre U1 y J2.
- No agregar resistencias de pull-down en D8 ni D9 (pines de arranque del ESP32-C3).
- Plano de tierra en la capa inferior (excepto la zona de exclusión de la antena NFC),
  con vías de unión entre capas.
- 4 agujeros de montaje M2 en las esquinas.
- Serigrafía: nombre de pines en los headers, polaridad de la batería, ON/OFF en SW1,
  "CARGA" junto al USB-C de U3, "PROG" junto al de la XIAO, y
  "U2: SOLO 5 V, verificar antes de conectar el PN5180".

MEDIDAS PENDIENTES (pídemelas antes de fijar las huellas de los módulos)
- Separación y posición de los pads de U2 (elevador) y U3 (cargador).
- Orden de pines del módulo de vibración.
- Medidas del módulo PN5180, posición de su header y de sus agujeros de montaje.
- Formato: PN5180 apilado sobre la PCB o en línea al lado (todo plano).
- Medidas exactas de la batería que compre.

ENTREGABLES
- Esquemático, lista de materiales (BOM) y archivos Gerber listos para JLCPCB.
- Antes de fabricar: DRC sin errores, revisión 3D e impresión 1:1 en papel para comprobar
  los módulos reales encima.
```

## Notas

- Con la batería de 1000–1100 mAh no hace falta cambiar la resistencia RPROG del cargador:
  su corriente de carga (~0.8–1 A) queda dentro de 1C.
- Si alguna vez se usa una batería más pequeña, la corriente se ajusta con RPROG (pata 2 del chip):
  corriente ≈ 1200 / R. En el módulo actual es la resistencia marcada "01B" (1 kΩ).
