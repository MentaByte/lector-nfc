# Guía de diseño de la PCB (2 capas, EasyEDA)

FR4, 1.6 mm, HASL. Lo más compacta posible para una caja de bolsillo.
La especificación completa de la PCB v1 (netlist, interruptor DPDT y reposo profundo) está en `pcb-prompt.md`.
`conexiones.md` describe el cableado del prototipo en protoboard.

## Huellas

- **U1** XIAO ESP32-C3: huella SMD castellada (21 x 17.8 mm), con pads bajo el módulo para BAT+ y BAT−.
  USB-C en el borde. Conector U.FL accesible; la antena flexible va pegada lejos del lector NFC.
- **J2** header hembra 1x13, 2.54 mm, para el PN5180 (verificar orden de pines con el módulo).
- **U2** elevador: 4 pads (IN+, IN−, OUT+, OUT−) con medidas tomadas del módulo real.
- **J1** JST-PH 2.0, 2 pines, con + y − marcados en serigrafía.
- **SW1** interruptor deslizante lateral, en el borde.
- **J3** header 1x3 para el módulo de vibración. **J4** header 1x3 para LED WS2812 (opcional).
- **SW2, SW3** pulsadores 6x6 mm (opcionales).
- Pasivos 0805 (ver `conexiones.md`).

## Reglas

- La antena del PN5180 debe sobresalir de la PCB. Si no es posible: zona sin cobre en ambas capas
  bajo toda la antena y al menos 10 mm alrededor.
- El elevador lejos de la antena NFC y del conector de antena de la XIAO. Lazos cortos.
- C1 y C2 pegados al pin +5V de J2. C3 junto al 3V3 de la XIAO.
- Pistas de potencia ≥ 0.5 mm (VBAT, VBAT_SW, +5V, GND). Señales 0.25 mm. SPI corto y directo.
- Sin pull-downs en D8 y D9.
- Plano de tierra en la capa inferior (excepto la zona de antena), con vías de unión.
- 4 agujeros M2.
- Serigrafía: nombres de pines, polaridad de batería, ON/OFF y
  "U2: SOLO 5 V, verificar antes de conectar el PN5180".

## Antes de fabricar

1. Correr DRC.
2. Revisar la vista 3D.
3. Imprimir a escala 1:1 en papel y poner encima los módulos reales.

## Datos pendientes de medir

- Separación de los pads del elevador.
- Orden de pines del módulo de vibración.
- Medidas y agujeros del módulo PN5180.
- Formato: apilado o en línea.
