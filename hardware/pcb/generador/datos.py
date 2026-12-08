"""Datos únicos del diseño: componentes, pines, redes y posiciones.
El esquemático y la PCB se generan desde aquí, así nunca quedan desalineados.

Coordenadas de PCB en mm con origen en la esquina superior izquierda de la placa
(se suma ORIGEN al escribir el archivo). Rotación en grados, sentido antihorario.
"""

ORIGEN = (100.0, 100.0)
ANCHO, ALTO = 38.0, 58.0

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
                     "4": ("D3", "PN_NSS"), "5": ("D4", "VIBE"), "6": ("D5", "LED"),
                     "7": ("D6", "BTN2"), "8": ("D7", "BTN1"), "9": ("D8", "SPI_SCK"),
                     "10": ("D9", "SPI_MISO"), "11": ("D10", "SPI_MOSI"), "12": ("3V3", "+3V3"),
                     "13": ("GND", "GND"), "14": ("5V", "5V_XIAO")},
               sch=(150, 100), pcb=(10.4, 47.5, 180)),
    "U3": dict(sym="mod", val="TP4056 USB-C", fp=f"{KL}:TP4056_USBC_MINI",
               desc="Modulo cargador TP4056 + proteccion DW01, USB-C (15 x 19.5 mm)",
               pins={"1": ("OUT+", "VOUT"), "2": ("B+", "VBAT"), "3": ("B-", "GND"),
                     "4": ("OUT-", "GND"), "5": ("IN+", None), "6": ("IN-", None)},
               sch=(45, 50), pcb=(29.0, 48.25, 180)),
    "U2": dict(sym="mod", val="Boost 5V", fp=f"{KL}:BOOST_MINI_5V",
               desc="Modulo elevador Multi-function Mini Boost configurado en 5 V (pads A y B abiertos)",
               pins={"1": ("IN+", "VSYS"), "2": ("IN-", "GND"), "3": ("OUT+", "+5V"), "4": ("OUT-", "GND")},
               sch=(125, 50), pcb=(23.8, 15.4, 270)),
    "J1": dict(sym="conn", val="BATERIA", fp="Connector_JST:JST_PH_B2B-PH-K_1x02_P2.00mm_Vertical",
               desc="Conector JST-PH 2.0 mm, 2 pines, vertical (bateria LiPo 1000-1100 mAh)",
               pins={"1": ("+", "VBAT"), "2": ("-", "GND")},
               sch=(20, 50), pcb=(27.3, 24.4, 0)),
    "SW1": dict(sym="spdt", val="ON/OFF", fp="Button_Switch_THT:SW_Slide_SPDT_Angled_CK_OS102011MA1Q",
                desc="Interruptor deslizante SPDT lateral, paso 2 mm (tipo SK12D07 / OS102011MA1Q)",
                pins={"1": ("ON", "VSYS"), "2": ("COM", "VOUT"), "3": ("OFF", None)},
                sch=(85, 50), pcb=(2.2, 22.6, 270)),
    "D1": dict(sym="diode", val="B5819W", fp="Diode_SMD:D_SOD-123", lcsc="C8598",
               desc="Diodo Schottky 40 V 1 A, SOD-123",
               pins={"1": ("K", "5V_XIAO"), "2": ("A", "+5V")},
               sch=(165, 50), pcb=(12.8, 35.3, 0)),
    "J2": dict(sym="mod", val="PN5180", fp="Connector_PinSocket_2.54mm:PinSocket_1x13_P2.54mm_Vertical",
               desc="Header hembra 1x13, 2.54 mm, para el modulo PN5180",
               pins={"1": ("+5V", "+5V"), "2": ("+3.3V", "+3V3"), "3": ("RST", "PN_RST"),
                     "4": ("NSS", "PN_NSS"), "5": ("MOSI", "SPI_MOSI"), "6": ("MISO", "SPI_MISO"),
                     "7": ("SCK", "SPI_SCK"), "8": ("BUSY", "PN_BUSY"), "9": ("GND", "GND"),
                     "10": ("GPIO", None), "11": ("IRQ", None), "12": ("AUX", None), "13": ("REQ", None)},
               sch=(225, 100), pcb=(3.76, 2.2, 90)),
    "J3": dict(sym="conn", val="VIBRACION", fp="Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical",
               desc="Header 1x4, 2.54 mm, modulo de vibracion (GND, LED, MOT, VCC)",
               pins={"1": ("GND", "GND"), "2": ("LED", None), "3": ("MOT", "VIBE"), "4": ("VCC", "+3V3")},
               sch=(225, 145), pcb=(7.0, 32.3, 90)),
    "J4": dict(sym="conn", val="LED WS2812", fp="Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical",
               desc="Header 1x3, 2.54 mm, LED WS2812 opcional (VCC, DATA, GND)",
               pins={"1": ("VCC", "+3V3"), "2": ("DATA", "LED"), "3": ("GND", "GND")},
               sch=(225, 170), pcb=(18.4, 32.3, 90)),
    "SW2": dict(sym="push", val="PLAY/PAUSA", fp="Button_Switch_THT:SW_PUSH_6mm",
                desc="Pulsador tactil 6x6 mm THT (play/pausa, D7)",
                pins={"1": ("1", "BTN1"), "2": ("2", "GND")},
                sch=(85, 150), pcb=(6.7, 23.0, 0)),
    "SW3": dict(sym="push", val="BTN2", fp="Button_Switch_THT:SW_PUSH_6mm",
                desc="Pulsador tactil 6x6 mm THT (opcional, D6)",
                pins={"1": ("1", "BTN2"), "2": ("2", "GND")},
                sch=(85, 170), pcb=(16.4, 23.0, 0)),
    "R1": dict(sym="res", val="10k", fp="Resistor_SMD:R_0805_2012Metric", lcsc="C17414",
               desc="Resistencia 10 kOhm 0805 (pull-up de NSS)",
               pins={"1": ("1", "+3V3"), "2": ("2", "PN_NSS")},
               sch=(195, 75), pcb=(14.5, 6.2, 0)),
    "R2": dict(sym="res", val="470k", fp="Resistor_SMD:R_0805_2012Metric", lcsc="C17709",
               desc="Resistencia 470 kOhm 0805 (divisor de bateria)",
               pins={"1": ("1", "VSYS"), "2": ("2", "VBAT_SENSE")},
               sch=(110, 140), pcb=(28.0, 32.0, 0)),
    "R3": dict(sym="res", val="470k", fp="Resistor_SMD:R_0805_2012Metric", lcsc="C17709",
               desc="Resistencia 470 kOhm 0805 (divisor de bateria)",
               pins={"1": ("1", "VBAT_SENSE"), "2": ("2", "GND")},
               sch=(110, 160), pcb=(28.0, 34.6, 0)),
    "C1": dict(sym="cpol", val="100uF 10V", fp="Capacitor_SMD:CP_Elec_5x5.4",
               desc="Condensador electrolitico 100 uF 10 V, 5x5.4 mm (picos del PN5180)",
               pins={"1": ("+", "+5V"), "2": ("-", "GND")},
               sch=(195, 50), pcb=(8.5, 10.6, 90)),
    "C2": dict(sym="cap", val="100nF", fp="Capacitor_SMD:C_0805_2012Metric", lcsc="C49678",
               desc="Condensador 100 nF 0805",
               pins={"1": ("1", "+5V"), "2": ("2", "GND")},
               sch=(210, 50), pcb=(6.9, 5.3, 0)),
    "C3": dict(sym="cap", val="10uF", fp="Capacitor_SMD:C_0805_2012Metric", lcsc="C15850",
               desc="Condensador 10 uF 0805 (desacople 3V3)",
               pins={"1": ("1", "+3V3"), "2": ("2", "GND")},
               sch=(180, 140), pcb=(7.0, 35.4, 0)),
    "C4": dict(sym="cap", val="100nF", fp="Capacitor_SMD:C_0805_2012Metric", lcsc="C49678",
               desc="Condensador 100 nF 0805 (filtro de VBAT_SENSE)",
               pins={"1": ("1", "VBAT_SENSE"), "2": ("2", "GND")},
               sch=(130, 160), pcb=(33.5, 33.3, 90)),
    "C5": dict(sym="cap", val="10uF", fp="Capacitor_SMD:C_0805_2012Metric", lcsc="C15850",
               desc="Condensador 10 uF 0805 (entrada del elevador)",
               pins={"1": ("1", "VSYS"), "2": ("2", "GND")},
               sch=(105, 50), pcb=(36.4, 12.0, 90)),
}

# Posición de las referencias en serigrafía (x, y, rot); None = ocultar
REFPOS = {
    "C2": (9.4, 5.3, 0), "SW1": (7.5, 19.0, 0), "C3": (4.5, 35.9, 0), "D1": (16.3, 35.2, 0),
    "J3": (4.9, 32.3, 0), "J4": (25.6, 32.3, 0), "R2": (30.6, 32.0, 0), "R3": (30.6, 34.6, 0),
    "C4": (35.4, 33.3, 90), "J1": (32.5, 23.0, 0), "C5": (36.4, 15.2, 90), "SW2": None, "SW3": None,
    "R1": (14.5, 8.0, 0), "C1": (4.5, 12.5, 90),
}

# Zonas sin vías de unión (bajo la XIAO y bajo los textos de la cara inferior)
SIN_COSTURAS = [(1.0, 36.5, 19.8, 58.0)] + [(3.0, y - 1.0, 35.0, y + 1.0) for y in (42.0, 44.2, 47.0, 48.5, 51.0, 52.5)]

# Piezas solo de PCB: agujeros de montaje M2
AGUJEROS = [(2.6, 6.8), (35.4, 6.8), (2.6, 33.9), (35.4, 25.4)]
