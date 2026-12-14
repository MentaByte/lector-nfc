"""Datos únicos del diseño: componentes, pines, redes y posiciones.
El esquemático y la PCB se generan desde aquí, así nunca quedan desalineados.

Coordenadas de PCB en mm con origen en la esquina superior izquierda de la placa
(se suma ORIGEN al escribir el archivo). Rotación en grados, sentido antihorario.
"""

ORIGEN = (100.0, 100.0)
ANCHO, ALTO = 47.0, 75.5

# Redes de potencia (pistas anchas)
POTENCIA = ["VBAT", "VOUT", "VSYS", "+5V", "5V_XIAO", "GND"]

KL = "lector_magico"  # biblioteca propia

# ref: dict(
#   sym  = tipo de símbolo en el esquemático
#   val  = valor
#   fp   = huella "biblioteca:nombre"
#   pins = {numero: (nombre, red | None)}
#   sch  = (x, y) en el esquemático (mm)
#   pcb  = (x, y, rot)
#   lcsc = código LCSC sugerido (opcional)
#   desc = descripción para la BOM
# )
COMP = {
    "U1": dict(sym="mod", val="XIAO ESP32-C3", fp=f"{KL}:XIAO_ESP32C3_SMD",
               desc="Seeed Studio XIAO ESP32-C3 (pines castellados)",
               pins={"1": ("D0", "VBAT_SENSE"), "2": ("D1", "PN_RST"), "3": ("D2", "PN_BUSY"),
                     "4": ("D3", "PN_NSS"), "5": ("D4", "VIBE"), "6": ("D5", None),
                     "7": ("D6", "BTN2"), "8": ("D7", "BTN1"), "9": ("D8", "SPI_SCK"),
                     "10": ("D9", "SPI_MISO"), "11": ("D10", "SPI_MOSI"), "12": ("3V3", "+3V3"),
                     "13": ("GND", "GND"), "14": ("5V", "5V_XIAO")},
               sch=(150, 100), pcb=(10.4, 65, 180)),
    "U3": dict(sym="mod", val="TP4056 USB-C", fp=f"{KL}:TP4056_USBC_MINI",
               desc="Modulo cargador TP4056 + proteccion DW01, USB-C (15 x 19.5 mm)",
               pins={"1": ("OUT+", "VOUT"), "2": ("B+", "VBAT"), "3": ("B-", "GND"),
                     "4": ("OUT-", "GND"), "5": ("IN+", None), "6": ("IN-", None)},
               sch=(45, 50), pcb=(32.0, 65.75, 180)),
    "U2": dict(sym="mod", val="Boost 5V", fp=f"{KL}:BOOST_MINI_5V",
               desc="Modulo elevador Multi-function Mini Boost configurado en 5 V (pads A y B abiertos)",
               pins={"1": ("IN+", "VSYS"), "2": ("IN-", "GND"), "3": ("OUT+", "+5V"), "4": ("OUT-", "GND")},
               sch=(125, 50), pcb=(26.8, 17.4, 270)),
    "J1": dict(sym="conn", val="BATERIA", fp="Connector_JST:JST_PH_B2B-PH-K_1x02_P2.00mm_Vertical",
               desc="Conector JST-PH 2.0 mm, 2 pines, vertical (bateria LiPo 1000-1100 mAh)",
               pins={"1": ("+", "VBAT"), "2": ("-", "GND")},
               sch=(20, 50), pcb=(37.6, 34.0, 90)),
    "SW1": dict(sym="spdt", val="SK12F14-G4", fp=f"{KL}:SW_SK12F14_G4",
                desc="Interruptor deslizante SPDT lateral THT SK12F14-G4 (3 pines a 3 mm); solo maneja la compuerta de Q1",
                pins={"1": ("ON", "GND"), "2": ("COM", "GATE"), "3": ("OFF", None)},
                sch=(85, 50), pcb=(2.85, 14.8, 90)),
    "Q1": dict(sym="pmos", val="FDN340P", fp="Package_TO_SOT_SMD:SOT-23",
               desc="MOSFET canal P 20 V 2 A, SuperSOT-3/SOT-23 (FDN340P; sirve AO3401A) (interruptor de encendido)",
               pins={"1": ("G", "GATE"), "2": ("S", "VOUT"), "3": ("D", "VSYS")},
               sch=(96, 70), pcb=(35.8, 49.0, 0)),
    "R4": dict(sym="res", val="150k", fp="Resistor_SMD:R_1206_3216Metric_Pad1.30x1.75mm_HandSolder",
               desc="Resistencia 150 kOhm 1206 (mantiene Q1 apagado)",
               pins={"1": ("1", "VOUT"), "2": ("2", "GATE")},
               sch=(80, 75), pcb=(39.5, 49.0, 90)),
    "D1": dict(sym="diode", val="SS14", fp="Diode_SMD:D_SMA",
               desc="Diodo Schottky 40 V 1 A, SMA / DO-214AC (SS14)",
               pins={"1": ("K", "5V_XIAO"), "2": ("A", "+5V")},
               sch=(165, 50), pcb=(2.6, 33.5, 90)),
    "J2": dict(sym="mod", val="PN5180", fp="Connector_PinSocket_2.54mm:PinSocket_1x13_P2.54mm_Vertical",
               desc="Header hembra 1x13, 2.54 mm, para el modulo PN5180",
               pins={"1": ("+5V", "+5V"), "2": ("+3.3V", "+3V3"), "3": ("RST", "PN_RST"),
                     "4": ("NSS", "PN_NSS"), "5": ("MOSI", "SPI_MOSI"), "6": ("MISO", "SPI_MISO"),
                     "7": ("SCK", "SPI_SCK"), "8": ("BUSY", "PN_BUSY"), "9": ("GND", "GND"),
                     "10": ("GPIO", None), "11": ("IRQ", None), "12": ("AUX", None), "13": ("REQ", None)},
               sch=(225, 100), pcb=(6.26, 2.2, 90)),
    "J3": dict(sym="conn", val="VIBRACION", fp=f"{KL}:VIBRACION_MODULO",
               desc="Modulo de vibracion 24x26 mm montado plano con header 1x4 (GND, LED, MOT, VCC)",
               pins={"1": ("GND", "GND"), "2": ("LED", None), "3": ("MOT", "VIBE"), "4": ("VCC", "+3V3")},
               sch=(225, 145), pcb=(21.2, 38, 0)),
    "J5": dict(sym="conn", val="BOTONES", fp="Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical",
               desc="Header 1x3, 2.54 mm, botones de la caja (PLAY a GND, BTN2 a GND)",
               pins={"1": ("PLAY", "BTN1"), "2": ("GND", "GND"), "3": ("BTN2", "BTN2")},
               sch=(225, 170), pcb=(36.0, 38.4, 0)),

    "R1": dict(sym="res", val="20k", fp="Resistor_SMD:R_1206_3216Metric_Pad1.30x1.75mm_HandSolder",
               desc="Resistencia 20 kOhm 1206 (pull-up de NSS)",
               pins={"1": ("1", "+3V3"), "2": ("2", "PN_NSS")},
               sch=(195, 75), pcb=(22.0, 9.2, 0)),
    "R2": dict(sym="res", val="150k", fp="Resistor_SMD:R_1206_3216Metric_Pad1.30x1.75mm_HandSolder",
               desc="Resistencia 150 kOhm 1206 (divisor de bateria)",
               pins={"1": ("1", "VSYS"), "2": ("2", "VBAT_SENSE")},
               sch=(110, 140), pcb=(27.6, 10.1, 0)),
    "R3": dict(sym="res", val="150k", fp="Resistor_SMD:R_1206_3216Metric_Pad1.30x1.75mm_HandSolder",
               desc="Resistencia 150 kOhm 1206 (divisor de bateria)",
               pins={"1": ("1", "VBAT_SENSE"), "2": ("2", "GND")},
               sch=(110, 160), pcb=(32.6, 10.1, 0)),
    "C1": dict(sym="cpol", val="100uF 16V", fp="Capacitor_SMD:CP_Elec_6.3x5.4",
               desc="Condensador electrolitico SMD 100 uF 16 V, 6.3 x 5.4 mm (picos del PN5180)",
               pins={"1": ("+", "+5V"), "2": ("-", "GND")},
               sch=(195, 50), pcb=(11.7, 15, 90)),
    "C2": dict(sym="cap", val="100nF", fp="Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm",
               desc="Condensador ceramico 100 nF (104) de patitas, paso 5 mm",
               pins={"1": ("1", "+5V"), "2": ("2", "GND")},
               sch=(210, 50), pcb=(8.2, 8.6, 0)),
    "C3": dict(sym="cpol", val="4.7uF 16V", fp="Capacitor_Tantalum_SMD:CP_EIA-3216-18_Kemet-A_Pad1.58x1.35mm_HandSolder",
               desc="Tantalio 4.7 uF 16 V, 1206 / caso A (desacople 3V3)",
               pins={"1": ("+", "+3V3"), "2": ("-", "GND")},
               sch=(180, 140), pcb=(3.0, 44, 90)),
    "C4": dict(sym="cap", val="100nF", fp="Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm",
               desc="Condensador ceramico 100 nF (104) de patitas, paso 5 mm (filtro de VBAT_SENSE)",
               pins={"1": ("1", "VBAT_SENSE"), "2": ("2", "GND")},
               sch=(130, 160), pcb=(3.0, 52.7, 90)),
    "C5": dict(sym="cpol", val="4.7uF 16V", fp="Capacitor_Tantalum_SMD:CP_EIA-3216-18_Kemet-A_Pad1.58x1.35mm_HandSolder",
               desc="Tantalio 4.7 uF 16 V, 1206 / caso A (entrada del elevador)",
               pins={"1": ("+", "VSYS"), "2": ("-", "GND")},
               sch=(105, 50), pcb=(39.4, 15, 90)),
}

# Posición de las referencias en serigrafía (x, y, rot); None = ocultar
REFPOS = {
    "C2": (8.7, 5.6, 0), "SW1": None, "C3": (5.3, 41.0, 90), "D1": (2.6, 9.8, 0),
    "J3": (8.5, 46.6, 0), "R2": (19.9, 7.9, 0), "R3": (32.3, 7.9, 0), "C4": (5.3, 47.2, 90), "J1": None,
    "C5": (36.4, 16.1, 90), "J5": None, "Q1": (32.8, 45.9, 0), "R4": (36.5, 40.1, 90),
    "R1": (15.0, 8.3, 0), "C1": (4.4, 10.4, 90),
}

# Zonas sin vías de unión (bajo la XIAO y bajo los textos de la cara inferior)
SIN_COSTURAS = [(1.0, 54.0, 19.8, 75.5)]

# Piezas solo de PCB: agujeros de montaje M2
AGUJEROS = [  # (x, y, huella)
    # H1, H2: coinciden con los 2 agujeros del PN5180 cercanos al header (medidos en foto,
    # 24.3 mm del header y 34.4 mm entre sí); 3.5 mm para que un M3 pase con algo de holgura
    (4.6, 26.5, f"{KL}:AGUJERO_M3_PN5180"), (39.0, 26.5, f"{KL}:AGUJERO_M3_PN5180"),
    # H3, H4: franja derecha, fuera del lector
    (44.4, 9.8, "MountingHole_2.2mm_M2"), (44.4, 72.9, "MountingHole_2.2mm_M2")]

# Referencias que no se imprimen (los rótulos de la placa ya las identifican)
REF_OCULTAS = {"J1", "J2", "J3", "J5", "SW1", "U2"}
