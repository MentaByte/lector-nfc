# PCB v1 del Lector Mágico

PCB portadora de **2 capas** (FR4 1.6 mm, HASL) de **47 × 75.5 mm** donde se sueldan los módulos:
XIAO ESP32-C3, cargador TP4056, elevador de 5 V, módulo de vibración y el lector PN5180 (por header). Sigue la
especificación de `../pcb-prompt.md` y las medidas de `../medidas-modulos.md`.

![Cara superior](imagenes/pcb_superior.png)

| Archivo | Para qué |
|---|---|
| `fabricacion/lector_magico_kicad_para_easyeda.zip` | Proyecto KiCad (esquemático + PCB) para **importar en EasyEDA Pro** y editarlo |
| `fabricacion/lector_magico_gerbers_jlcpcb.zip` | Gerbers y taladros, listos para subir a **JLCPCB** sin pasar por EasyEDA |
| `fabricacion/bom_jlcpcb.csv`, `cpl_jlcpcb.csv` | Lista de materiales y posiciones si JLCPCB monta los SMD pequeños (opcional) |
| `fabricacion/bom_completa.csv` | Todo lo que hay que comprar |
| `fabricacion/esquematico.pdf` | Esquemático |
| `fabricacion/drc.txt` | Reporte de reglas de diseño (0 errores, 0 pads sin conectar) |
| `lector_magico.kicad_*`, `lector_magico.pretty/` | Proyecto KiCad 7 (lo mismo que el zip) |
| `generador/` | Scripts que generan todo desde `generador/datos.py` |
| `imagenes/` | Vistas de la placa y del esquemático |

## Editar en EasyEDA Pro

1. EasyEDA Pro → **Archivo → Importar → KiCad**.
2. Elegir `fabricacion/lector_magico_kicad_para_easyeda.zip` (o los archivos `.kicad_sch` y `.kicad_pcb`).
3. Importa el esquemático, la PCB con las pistas y las huellas propias (XIAO, TP4056, elevador).
4. Después de editar, en la PCB: **Reconstruir zonas de cobre** (plano GND en las dos caras) y correr el **DRC**.

No pude probar la importación en EasyEDA desde aquí. Si algo no entra bien (por ejemplo el
esquemático), la PCB y los Gerbers siguen sirviendo, y KiCad 7 o superior abre el proyecto tal cual.

## Pedir en JLCPCB

Subir `lector_magico_gerbers_jlcpcb.zip` (o usar "Pedir PCB" desde EasyEDA) con:

| Opción | Valor |
|---|---|
| Capas | 2 |
| Dimensiones | 47 × 75.5 mm (las detecta del Gerber) |
| Espesor | 1.6 mm |
| Acabado | HASL (con o sin plomo) |
| Pista / separación mínima | 0.2 / 0.2 mm (de sobra para el proceso estándar) |
| Vías | 0.5 mm de taladro / 0.9 mm de diámetro (no hace falta elegir opción de vía especial) |

Pedir **solo la PCB, sin "PCB Assembly"**: todo se suelda a mano con cautín (lista de compra en
`../materiales.md`). `bom_jlcpcb.csv` y `cpl_jlcpcb.csv` quedan por si algún día conviene el montaje,
pero con tan pocas piezas el costo fijo (~US$45) no vale la pena.

## Distribución

| Zona | Qué hay |
|---|---|
| Borde superior | J2, header 1x13 del PN5180. El módulo sale hacia afuera: su antena no queda sobre la placa |
| Arriba | C1/C2 junto al pin 5V del PN5180, R1 (pull-up de NSS), U2 (elevador) |
| Borde izquierdo | SW1 (interruptor deslizante), D1, C3 |
| Centro | J3: módulo de vibración 24 × 26 mm acostado sobre la placa |
| Borde derecho | J1 (batería), J5 (botones de la caja: PLY, GND, BT2), Q1 + R4 (encendido) |
| Borde inferior | U1 (XIAO, USB-C "PROG") y U3 (TP4056, USB-C "CARGA"), los dos USB en el mismo borde |

- Pistas de potencia de 0.8 mm (VBAT, VOUT, VSYS, +5V, 5V_XIAO), 3V3 de 0.4 mm, señales de 0.25 mm.
- Plano de GND en las dos caras con vías de unión; la cara inferior queda casi entera de GND.
- Vías de 0.5 mm de taladro (0.9 mm de diámetro; 1.0 mm en potencia): cumplen la regla por defecto
  de EasyEDA (taladro ≥ 0.5 mm) y el proceso estándar de JLCPCB sin costo extra. Van tapadas por la máscara.
- 4 agujeros de montaje. **H1 y H2 (3.5 mm)** coinciden con los 2 agujeros del PN5180 más cercanos a
  su header: un tornillo M3 (o M2.5, con más holgura) y un separador unen lector y placa. **H3 y H4
  (M2)** van en la franja derecha, fuera del lector. Las posiciones de H1/H2 salen de una foto con
  calibrador: comprobar con la impresión 1:1 poniendo el lector encima antes de pedir.
- Serigrafía con letra de **2 mm de alto y trazo de 0.16 mm** (reglas de JLCPCB: alto ≥ 1 mm, trazo
  ≥ 0.15 mm y 0.15 mm de separación a los pads; aquí se dejan ≥ 0.2 mm). JLCPCB sugiere proporción
  trazo:alto 1:6 (0.33 mm para 2 mm); se eligió 0.16 mm por preferencia: más fino, sobre el mínimo. Arriba:
  referencias de las piezas sueltas (C1–C5, R1–R4, D1, Q1, U1, U3), pines de los headers, polaridad de
  la batería y ON/OFF; ningún texto queda debajo de un módulo. Atrás: PROG y CARGA junto a los USB,
  aviso "U2: SOLO 5V", pads A/B del elevador y cortar los pines THT. `generador/rotulos.py` los coloca.

## Antes de fabricar

1. **Imprimir a escala 1:1** (`imagenes/pcb_ensamble.png` muestra contornos y pads) y poner encima el
   TP4056, el elevador, el módulo de vibración, SW1 y la XIAO. Las medidas de los módulos salen de fotos
   (±0.5 mm): si un pad no calza, moverlo en la huella de EasyEDA.
2. Confirmar la polaridad del conector de la batería: J1 tiene **+ a la izquierda** (marcado en la placa).
   Hay baterías con el cable al revés.
3. Configurar el elevador en 5 V (pads A y B abiertos) y **medirlo antes** de conectar el PN5180.

## Armado

- La batería va pegada atrás: **cortar al ras los pines THT** y poner cinta kapton o espuma entre la
  placa y la batería.
- Orden sugerido: primero los SMD (Q1, D1, R1–R4 y C2–C5 en 1206), después C1, SW1, J1 y los headers,
  y al final los módulos. Con flux: estañar un pad, fijar la pieza, soldar el otro lado y repasar el primero.
- Polaridad: **D1** con la franja (cátodo) hacia abajo, del lado de SW1/C3; **C1** con el "+" de la
  serigrafía en el pad de abajo (el electrolítico tiene marcado el **negativo**); **C3 y C5** (tantalio) con la franja, que en el
  tantalio marca el **positivo**, hacia abajo; **Q1** con el pin solo a la derecha.
- XIAO: soldar por los pines castellados (pads alargados hacia afuera).
- TP4056 y elevador: un trozo de pin (o alambre) por cada agujero del módulo y de la placa.
- PN5180: header macho en el módulo y hembra en J2, o soldado directo con pines para que quede más bajo.
- Módulo de vibración: acostado sobre su contorno en la placa, con el header 1x4 recto soldado en J3
  (doblado 90° o con el módulo apoyado de lado) y cinta doble faz de espuma debajo. El motor queda hacia arriba.
- Botones: van en la caja, con cable a J5. Cada pulsador entre su pin (PLY o BT2) y GND.
- SW1: SK12F14-G4 lateral, 3 pines a 3 mm. Solo maneja la compuerta de Q1 (FDN340P), que es el que
  conmuta la batería: por SW1 pasan unos µA. Su huella sale de la ficha de Vistronica: comprobar con la impresión 1:1.
- D1 permite usar el monitor serie con el lector encendido: ya no hace falta apagar SW1 para programar.

## Regenerar el diseño

Todo sale de `generador/datos.py` (componentes, redes y posiciones). Con KiCad 7 y un Python con
numpy y scipy:

```bash
PY_ROUTER=python3 ./generador/construir.sh
```

```bash
./generador/fabricar.sh
```

`construir.sh` genera huellas, esquemático y PCB, rutea con `generador/router.py` (un ruteador A* de
2 capas escrito para esta placa), rellena los planos y corre el DRC. `fabricar.sh` exporta Gerbers,
taladros, BOM, CPL, el PDF del esquemático y el zip para EasyEDA.

Las pistas son de ruteo automático: funcionan y pasan el DRC, pero se pueden ordenar a mano en EasyEDA.
