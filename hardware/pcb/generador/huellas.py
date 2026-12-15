"""Huellas propias de los módulos (lector_magico.pretty).

Medidas tomadas de las fotos con pie de metro (ver hardware/medidas-modulos.md)
y, para la XIAO, del footprint oficial de Seeed (OPL_Kicad_Library, XIAO-ESP32-C3-SMD).
Origen de cada huella: centro del cuerpo del módulo. Eje +y hacia abajo (convención KiCad).
"""
import os
import uuid

LIB = "lector_magico"


def u():
    return str(uuid.uuid4())


def line(x1, y1, x2, y2, layer, w=0.12):
    return (f'  (fp_line (start {x1:.3f} {y1:.3f}) (end {x2:.3f} {y2:.3f}) '
            f'(stroke (width {w}) (type solid)) (layer "{layer}") (tstamp {u()}))\n')


def rect(x1, y1, x2, y2, layer, w=0.12):
    return (f'  (fp_rect (start {x1:.3f} {y1:.3f}) (end {x2:.3f} {y2:.3f}) '
            f'(stroke (width {w}) (type solid)) (fill none) (layer "{layer}") (tstamp {u()}))\n')


def text(kind, txt, x, y, layer, size=1.0, hide=False):
    h = " hide" if hide else ""
    return (f'  (fp_text {kind} "{txt}" (at {x:.3f} {y:.3f}) (layer "{layer}"){h} (tstamp {u()})\n'
            f'    (effects (font (size {size} {size}) (thickness {min(0.16, size / 6):.3f}))))\n')


def pad_tht(num, x, y, sx, sy, drill, shape="oval", offset=None):
    off = f" (offset {offset[0]:.3f} {offset[1]:.3f})" if offset else ""
    if shape == "rect":
        shp = "rect"
    elif shape == "circle":
        shp = "circle"
    else:
        shp = "oval"
    return (f'  (pad "{num}" thru_hole {shp} (at {x:.3f} {y:.3f}) (size {sx} {sy}) '
            f'(drill {drill}{off}) (layers "*.Cu" "*.Mask") (tstamp {u()}))\n')


def pad_smd(num, x, y, sx, sy):
    return (f'  (pad "{num}" smd roundrect (at {x:.3f} {y:.3f}) (size {sx} {sy}) '
            f'(layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.25) (tstamp {u()}))\n')


def footprint(name, descr, body, attr="through_hole"):
    return (f'(footprint "{name}" (version 20221018) (generator pcbnew)\n'
            f'  (layer "F.Cu")\n  (descr "{descr}")\n  (attr {attr})\n'
            + body + ')\n')


def xiao():
    """Seeed XIAO ESP32-C3, montaje SMD por pines castellados. USB-C hacia -y."""
    b = ""
    b += text("reference", "REF**", 0, -1.5, "F.Fab")
    b += text("value", "XIAO_ESP32C3", 0, 0.5, "F.Fab", 0.8)
    W, H = 17.8, 21.0
    # Pads: Seeed XIAO-ESP32-C3-SMD trasladado al centro (x-8.9, y+10.5)
    names_l = ["D0", "D1", "D2", "D3", "D4", "D5", "D6"]
    names_r = ["D7", "D8", "D9", "D10", "3V3", "GND", "5V"]
    for i in range(7):
        y = -7.62 + 2.54 * i
        b += pad_smd(str(i + 1), -8.065, y, 2.75, 2.0)
        b += text("user", names_l[i], -5.6, y, "F.Fab", 0.7)
    for i in range(7):
        y = 7.62 - 2.54 * i
        b += pad_smd(str(i + 8), 8.1, y, 2.75, 2.0)
        b += text("user", names_r[i], 5.6, y, "F.Fab", 0.7)
    b += rect(-W / 2, -H / 2, W / 2, H / 2, "F.Fab", 0.1)
    b += rect(-W / 2 - 0.5, -H / 2 - 1.8, W / 2 + 0.5, H / 2 + 0.5, "F.CrtYd", 0.05)
    # Serigrafía: contorno entre pads y marca del USB-C
    b += line(-7.0, H / 2, 7.0, H / 2, "F.SilkS")
    # (el borde del USB-C queda en el borde de la placa: sin serigrafía ahí)
    b += text("user", "USB", 0, -H / 2 + 1.5, "F.Fab", 0.8)
    return footprint("XIAO_ESP32C3_SMD", "Seeed XIAO ESP32-C3 soldada por pines castellados (geometria de Seeed OPL_Kicad_Library)", b, "smd")


def tp4056():
    """Cargador TP4056 mini con protección y USB-C (aprox. 15 x 19.5 mm).
    USB-C hacia -y. Fila de pads del lado opuesto: OUT-, B-, B+, OUT+ (vista de componentes).
    """
    W, H = 15.0, 19.5
    b = ""
    b += text("reference", "REF**", 0, -2.5, "F.Fab")
    b += text("value", "TP4056_USBC", 0, -1.0, "F.Fab", 0.8)
    yb = H / 2 - 1.0   # fila B/OUT, ~1 mm del borde
    pads = [("1", "OUT+", 6.0), ("2", "B+", 3.6), ("3", "B-", -3.6), ("4", "OUT-", -6.0)]
    for num, nm, x in pads:
        # Pad alargado hacia afuera del módulo para soldar el medio agujero o un pin
        b += pad_tht(num, x, yb, 1.8, 3.0, 1.0, offset=(0, 0.5))
        b += text("user", nm, x, yb - 2.6, "F.Fab", 0.6)
    # IN+ / IN- (agujeros junto al USB): solo anclaje mecánico, sin conexión
    b += pad_tht("5", 6.3, -H / 2 + 3.0, 1.7, 1.7, 0.9, "circle")
    b += pad_tht("6", -6.3, -H / 2 + 3.0, 1.7, 1.7, 0.9, "circle")
    b += text("user", "IN+", 6.3, -H / 2 + 4.6, "F.Fab", 0.6)
    b += text("user", "IN-", -6.3, -H / 2 + 4.6, "F.Fab", 0.6)
    b += rect(-W / 2, -H / 2, W / 2, H / 2, "F.Fab", 0.1)
    b += rect(-4.5, -H / 2 - 1.2, 4.5, -H / 2 + 6.0, "F.Fab", 0.1)  # USB-C
    b += rect(-W / 2 - 0.4, -H / 2 - 1.6, W / 2 + 0.4, H / 2 + 1.0, "F.CrtYd", 0.05)
    # Serigrafía lateral (el lado del USB-C queda en el borde de la placa)
    s = 0.15
    b += line(-W / 2 - s, -H / 2 + 1.0, -W / 2 - s, H / 2 - 2.6, "F.SilkS")
    b += line(W / 2 + s, -H / 2 + 1.0, W / 2 + s, H / 2 - 2.6, "F.SilkS")
    b += line(-2.2, H / 2 + s, 2.2, H / 2 + s, "F.SilkS")
    return footprint("TP4056_USBC_MINI", "Modulo cargador TP4056 + DW01 con USB-C, 15 x 19.5 mm (medido)", b)


def boost():
    """Elevador 'Multi-function Mini Boost' 5/8/9/12 V, 11.4 x 22 mm.
    Entrada hacia -y (IN+, IN-), salida hacia +y (OUT-, OUT+).
    """
    W, H = 11.4, 22.0
    b = ""
    b += text("reference", "REF**", 0, -1.0, "F.Fab")
    b += text("value", "BOOST_5V", 0, 0.5, "F.Fab", 0.8)
    yi, yo = -H / 2 + 1.8, H / 2 - 1.8
    for num, nm, x, y in [("1", "IN+", -4.0, yi), ("2", "IN-", -0.6, yi),
                          ("3", "OUT+", 4.0, yo), ("4", "OUT-", -4.0, yo)]:
        b += pad_tht(num, x, y, 2.0, 2.0, 1.0, "circle")
        b += text("user", nm, x, y + (1.9 if y < 0 else -1.9), "F.Fab", 0.6)
    b += rect(-W / 2, -H / 2, W / 2, H / 2, "F.Fab", 0.1)
    b += rect(-W / 2 - 0.4, -H / 2 - 0.4, W / 2 + 0.4, H / 2 + 0.4, "F.CrtYd", 0.05)
    b += rect(-W / 2 - 0.15, -H / 2 - 0.15, W / 2 + 0.15, H / 2 + 0.15, "F.SilkS")
    return footprint("BOOST_MINI_5V", "Modulo elevador Multi-function Mini Boost (5 V), 11.4 x 22 mm (medido)", b)


def vibracion():
    """Módulo de vibración de 24 x 26 mm (26 a lo largo del header) montado plano sobre la placa.
    Header de 4 pines en el borde izquierdo (vista de arriba): GND, LED, MOT, VCC.
    """
    W, H = 24.0, 26.0
    b = ""
    b += text("reference", "REF**", 2.0, -2.0, "F.Fab")
    b += text("value", "VIBRACION", 2.0, 2.0, "F.Fab", 0.8)
    x0, y0 = -W / 2 + 2.3, -H / 2 + 8.5
    for k, nm in enumerate(["GND", "LED", "MOT", "VCC"]):
        y = y0 + 2.54 * k
        b += pad_tht(str(k + 1), x0, y, 1.7, 1.7, 1.0, "rect" if k == 0 else "circle")
        b += text("user", nm, x0 + 4.6, y, "F.SilkS", 2.0)
    b += rect(-W / 2, -H / 2, W / 2, H / 2, "F.Fab", 0.1)
    b += rect(-W / 2 - 0.25, -H / 2 - 0.25, W / 2 + 0.25, H / 2 + 0.25, "F.CrtYd", 0.05)
    b += rect(-W / 2, -H / 2, W / 2, H / 2, "F.SilkS")
    b += text("user", "MODULO", 1.0, 6.5, "F.SilkS", 2.0)
    b += text("user", "VIBRACION", 1.0, 9.5, "F.SilkS", 2.0)
    return footprint("VIBRACION_MODULO", "Modulo de vibracion 24 x 26 mm con header 1x4 2.54 mm (GND, LED, MOT, VCC)", b)


def sk12f14():
    """Interruptor deslizante SK12F14-G4 (lateral): 3 pines a 3.0 mm y 2 patas de fijación.
    Cuerpo 13 x 5.7 mm; la palanca sale por -y (frente). Pin 1 en -x.
    Medidas de la ficha de Vistronica: verificar con impresión 1:1.
    """
    b = ""
    b += text("reference", "REF**", 0, 4.4, "F.Fab")
    b += text("value", "SK12F14", 0, 0, "F.Fab", 0.8)
    for k in range(3):
        b += pad_tht(str(k + 1), -3.0 + 3.0 * k, 0, 1.8, 1.8, 1.1, "rect" if k == 0 else "circle")
    for x in (-6.3, 6.3):
        b += (f'  (pad "" thru_hole oval (at {x:.3f} 0) (size 2.4 1.9) (drill oval 1.8 1.3) '
              f'(layers "*.Cu" "*.Mask") (tstamp {u()}))\n')
    b += rect(-6.5, -2.85, 6.5, 2.85, "F.Fab", 0.1)
    b += rect(-1.5, -6.0, 1.5, -2.85, "F.Fab", 0.1)
    b += line(-6.6, -2.95, 6.6, -2.95, "F.SilkS")
    b += rect(-7.75, -6.25, 7.75, 3.1, "F.CrtYd", 0.05)
    return footprint("SW_SK12F14_G4", "Interruptor deslizante lateral SK12F14-G4, 3 pines paso 3.0 mm (ficha Vistronica)", b)


def agujero_m3():
    """Agujero sin metalizar de 3.5 mm para un tornillo M3 (o M2.5) que atraviesa la PCB y el PN5180.
    Patio de 6 mm: cabeza M3 de 5.5 mm. (MountingHole_3.5mm de KiCad reserva 7.5 mm.)"""
    def circ(r, layer, w):
        return (f'  (fp_circle (center 0 0) (end {r} 0) (stroke (width {w}) (type solid)) (fill none) '
                f'(layer "{layer}") (tstamp {u()}))\n')
    b = text("reference", "REF**", 0, -4.0, "F.Fab")
    b += text("value", "M3", 0, 4.0, "F.Fab")
    b += (f'  (pad "" np_thru_hole circle (at 0 0) (size 3.5 3.5) (drill 3.5) '
          f'(layers "*.Cu" "*.Mask") (tstamp {u()}))\n')
    b += circ(2.75, "F.Fab", 0.1)
    b += circ(3.0, "F.CrtYd", 0.05)
    return footprint("AGUJERO_M3_PN5180", "Agujero 3.5 mm alineado con el PN5180, patio para cabeza M3", b,
                     attr="exclude_from_pos_files exclude_from_bom")


def escribir(dirpath):
    os.makedirs(dirpath, exist_ok=True)
    for fn, txt in [("XIAO_ESP32C3_SMD", xiao()), ("TP4056_USBC_MINI", tp4056()),
                    ("BOOST_MINI_5V", boost()), ("VIBRACION_MODULO", vibracion()),
                    ("SW_SK12F14_G4", sk12f14()), ("AGUJERO_M3_PN5180", agujero_m3())]:
        with open(os.path.join(dirpath, fn + ".kicad_mod"), "w") as f:
            f.write(txt)


if __name__ == "__main__":
    import sys
    escribir(sys.argv[1])
