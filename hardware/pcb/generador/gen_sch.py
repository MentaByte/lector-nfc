"""Genera lector_magico.kicad_sch (KiCad 7) desde datos.py.
Las conexiones se hacen con etiquetas de red en cada pin (mismo nombre = misma red).
Uso: python3 gen_sch.py <carpeta_proyecto>
"""
import os
import sys
import uuid

sys.path.insert(0, os.path.dirname(__file__))
from datos import COMP  # noqa: E402

P = 2.54
F = "(effects (font (size 1.27 1.27)))"
FH = "(effects (font (size 1.27 1.27)) hide)"
ROOT = str(uuid.uuid4())

# Posiciones en la hoja (mm, A4 apaisada); cuadricula de 2.54
POS = {
    "J1": (25.4, 45.72), "U3": (58.42, 45.72), "Q1": (93.98, 45.72), "SW1": (111.76, 30.48), "R4": (81.28, 35.56), "C5": (116.84, 45.72),
    "U2": (144.78, 45.72), "C1": (185.42, 45.72), "C2": (198.12, 45.72), "D1": (226.06, 45.72),
    "R2": (246.38, 45.72), "R3": (261.62, 45.72), "C4": (276.86, 45.72),
    "U1": (73.66, 127.0), "C3": (30.48, 127.0), "R1": (152.4, 106.68), "J2": (182.88, 129.54),
    "J3": (241.3, 116.84), "J5": (241.3, 147.32),
}


def u():
    return str(uuid.uuid4())


def pin(num, name, x, y, ang, length=P):
    return (f'      (pin passive line (at {x:.2f} {y:.2f} {ang}) (length {length})\n'
            f'        (name "{name}" {F}) (number "{num}" {F}))\n')


def libsym(nombre, cuerpo, pines, ocultar_nombres=False, ocultar_num=False, ref="U"):
    corto = nombre.split(":")[1]
    pn = " (pin_numbers hide)" if ocultar_num else ""
    pnames = "(pin_names (offset 0.508) hide)" if ocultar_nombres else "(pin_names (offset 0.508))"
    return (f'    (symbol "{nombre}"{pn} {pnames} (in_bom yes) (on_board yes)\n'
            f'      (property "Reference" "{ref}" (at 0 0 0) {F})\n'
            f'      (property "Value" "{corto}" (at 0 0 0) {F})\n'
            f'      (property "Footprint" "" (at 0 0 0) {FH})\n'
            f'      (property "Datasheet" "~" (at 0 0 0) {FH})\n'
            f'      (symbol "{corto}_0_1"\n{cuerpo}      )\n'
            f'      (symbol "{corto}_1_1"\n' + "".join(pines) + '      )\n    )\n')


def rect(x1, y1, x2, y2, fill="background"):
    return (f'        (rectangle (start {x1:.2f} {y1:.2f}) (end {x2:.2f} {y2:.2f}) '
            f'(stroke (width 0.254) (type default)) (fill (type {fill})))\n')


def poly(pts, w=0.254, fill="none"):
    xy = " ".join(f"(xy {x:.3f} {y:.3f})" for x, y in pts)
    return f'        (polyline (pts {xy}) (stroke (width {w}) (type default)) (fill (type {fill})))\n'


def simbolo(ref, c):
    """Devuelve (nombre_lib, texto_lib, lista de pines [(num, x, y, ang)])."""
    t = c["sym"]
    pins = c["pins"]
    if t in ("res", "cap", "cpol", "push"):
        nombre = {"res": "lector:R", "cap": "lector:C", "cpol": "lector:C_Pol", "push": "lector:SW_Push"}[t]
        if t == "res":
            cuerpo = rect(-1.016, -2.54, 1.016, 2.54, "none")
        elif t in ("cap", "cpol"):
            cuerpo = poly([(-2.032, 0.762), (2.032, 0.762)], 0.508) + poly([(-2.032, -0.762), (2.032, -0.762)], 0.508)
            if t == "cpol":
                cuerpo += poly([(-1.778, 2.286), (-0.762, 2.286)]) + poly([(-1.27, 1.778), (-1.27, 2.794)])
        else:
            cuerpo = (poly([(0, 1.27), (0, 3.048)]) + poly([(-2.54, 1.27), (2.54, 1.27)])
                      + poly([(-1.27, -2.54), (1.524, 1.016)]))
            cuerpo += f'        (circle (center -1.27 -2.54) (radius 0.508) (stroke (width 0) (type default)) (fill (type none)))\n'
        lp = [("1", 0, 3.81, 270), ("2", 0, -3.81, 90)]
        txt = libsym(nombre, cuerpo, [pin(n, "~", x, y, a, 1.27 if t != "push" else 1.27) for n, x, y, a in lp],
                     True, t != "push", {"res": "R", "cap": "C", "cpol": "C", "push": "SW"}[t])
        return nombre, txt, lp
    if t == "diode":
        nombre = "lector:D_Schottky"
        cuerpo = (poly([(-1.27, 1.27), (-1.27, -1.27), (1.27, 0), (-1.27, 1.27)], fill="none")
                  + poly([(1.27, 1.27), (1.27, -1.27)]))
        lp = [("2", -3.81, 0, 0), ("1", 3.81, 0, 180)]  # A izquierda, K derecha
        txt = libsym(nombre, cuerpo, [pin(n, "~", x, y, a, 2.54) for n, x, y, a in lp], True, True, "D")
        return nombre, txt, lp
    if t == "pmos":
        nombre = "lector:PMOS_GSD"
        cuerpo = (poly([(-2.54, 0), (-1.27, 0), (-1.27, 1.778)]) + poly([(2.54, 0), (1.27, 0), (1.27, 1.778)])
                  + poly([(-1.778, 1.778), (1.778, 1.778)], 0.508) + poly([(-1.778, 2.794), (1.778, 2.794)])
                  + poly([(0, 2.794), (0, 5.08 - 2.54)]) + poly([(0, 1.778), (-0.508, 1.016), (0.508, 1.016), (0, 1.778)], fill="outline"))
        lp = [("2", -5.08, 0, 0), ("3", 5.08, 0, 180), ("1", 0, 5.08, 270)]
        txt = libsym(nombre, cuerpo, [pin(n, nm, x, y, a, 2.54) for (n, x, y, a), nm in zip(lp, ["S", "D", "G"])],
                     False, False, "Q")
        return nombre, txt, lp
    if t == "spdt":
        nombre = "lector:SW_SPDT"
        cuerpo = (f'        (circle (center -2.032 0) (radius 0.508) (stroke (width 0) (type default)) (fill (type none)))\n'
                  f'        (circle (center 2.032 2.54) (radius 0.508) (stroke (width 0) (type default)) (fill (type none)))\n'
                  f'        (circle (center 2.032 -2.54) (radius 0.508) (stroke (width 0) (type default)) (fill (type none)))\n'
                  + poly([(-1.524, 0.254), (1.778, 2.286)]))
        lp = [("2", -5.08, 0, 0), ("1", 5.08, 2.54, 180), ("3", 5.08, -2.54, 180)]
        txt = libsym(nombre, cuerpo, [pin(n, "~", x, y, a, 2.54) for n, x, y, a in lp], True, False, "SW")
        return nombre, txt, lp
    # Módulos y conectores: caja con pines a izquierda (y derecha si hay muchos)
    nums = list(pins.keys())
    if t == "conn" or len(nums) <= 6 and ref not in ("U2",):
        izq, der = nums, []
    elif ref == "J2":
        izq, der = nums, []
    elif ref == "U2":
        izq, der = ["1", "2"], ["3", "4"]
    else:
        h = (len(nums) + 1) // 2
        izq, der = nums[:h], nums[h:][::-1] if ref == "U1" else nums[h:]
    n = max(len(izq), len(der))
    alto = (n + 1) * P
    ancho = 12.7 if ref != "U1" else 17.78
    top = round((n - 1) / 2) * P
    lp, pt = [], []
    for k, num in enumerate(izq):
        y = top - k * P
        lp.append((num, -ancho / 2 - P, y, 0))
        pt.append(pin(num, pins[num][0], -ancho / 2 - P, y, 0))
    for k, num in enumerate(der):
        y = top - k * P
        lp.append((num, ancho / 2 + P, y, 180))
        pt.append(pin(num, pins[num][0], ancho / 2 + P, y, 180))
    y1 = top + P
    y2 = top - n * P
    cuerpo = rect(-ancho / 2, y1, ancho / 2, y2)
    nombre = "lector:" + c["fp"].split(":")[1] if ref != "J2" else "lector:PN5180_MODULO"
    if t == "conn":
        nombre = f"lector:CONN_{ref}_{c['val'].replace(' ', '_')}"
    txt = libsym(nombre, cuerpo, pt, False, False, ref.rstrip("0123456789"))
    return nombre, txt, lp


def etiqueta(net, x, y, ang_pin):
    a = (ang_pin + 180) % 360
    just = "right" if a in (180, 270) else "left"
    return (f'  (label "{net}" (at {x:.2f} {y:.2f} {a}) (fields_autoplaced)\n'
            f'    (effects (font (size 1.27 1.27)) (justify {just} bottom)) (uuid {u()}))\n')


def nota(txt, x, y, size=1.5):
    t = txt.replace('"', "'").replace("\n", "\\n")
    return f'  (text "{t}" (at {x:.2f} {y:.2f} 0) (effects (font (size {size} {size})) (justify left bottom)) (uuid {u()}))\n'


def generar(proj):
    libs, cuerpo = {}, ""
    for ref, c in COMP.items():
        nombre, txt, lp = simbolo(ref, c)
        libs[nombre] = txt
        X, Y = POS[ref]
        props = (f'    (property "Reference" "{ref}" (at {X + 1.5:.2f} {Y - (len(lp) // 2 + 2) * P - 1:.2f} 0) (effects (font (size 1.27 1.27)) (justify left)))\n'
                 f'    (property "Value" "{c["val"]}" (at {X + 1.5:.2f} {Y - (len(lp) // 2 + 2) * P + 1:.2f} 0) (effects (font (size 1.27 1.27)) (justify left)))\n')
        if c["sym"] in ("res", "cap", "cpol", "push"):
            props = (f'    (property "Reference" "{ref}" (at {X + 2.6:.2f} {Y - 1:.2f} 0) (effects (font (size 1.27 1.27)) (justify left)))\n'
                     f'    (property "Value" "{c["val"]}" (at {X + 2.6:.2f} {Y + 1.3:.2f} 0) (effects (font (size 1.27 1.27)) (justify left)))\n')
        if c["sym"] in ("diode", "spdt", "pmos"):
            props = (f'    (property "Reference" "{ref}" (at {X:.2f} {Y - 5:.2f} 0) {F})\n'
                     f'    (property "Value" "{c["val"]}" (at {X:.2f} {Y + 5:.2f} 0) {F})\n')
        props += f'    (property "Footprint" "{c["fp"]}" (at {X:.2f} {Y:.2f} 0) {FH})\n'
        props += f'    (property "Datasheet" "~" (at {X:.2f} {Y:.2f} 0) {FH})\n'
        props += f'    (property "Descripcion" "{c["desc"]}" (at {X:.2f} {Y:.2f} 0) {FH})\n'
        if "lcsc" in c:
            props += f'    (property "LCSC" "{c["lcsc"]}" (at {X:.2f} {Y:.2f} 0) {FH})\n'
        pins_txt = "".join(f'    (pin "{n}" (uuid {u()}))\n' for n, *_ in lp)
        cuerpo += (f'  (symbol (lib_id "{nombre}") (at {X:.2f} {Y:.2f} 0) (unit 1)\n'
                   f'    (in_bom yes) (on_board yes) (dnp no) (uuid {u()})\n' + props + pins_txt
                   + f'    (instances (project "lector_magico" (path "/{ROOT}" (reference "{ref}") (unit 1))))\n  )\n')
        for num, px, py, ang in lp:
            ax, ay = X + px, Y - py
            net = c["pins"][num][1]
            if net:
                cuerpo += etiqueta(net, ax, ay, ang)
            else:
                cuerpo += f'  (no_connect (at {ax:.2f} {ay:.2f}) (uuid {u()}))\n'

    cuerpo += nota("ALIMENTACION: bateria siempre en el cargador (U3). Q1 corta la salida; SW1 solo maneja su compuerta.\n"
                   "U2 eleva a 5 V para el PN5180 y para la XIAO (via D1).", 20.32, 20.32)
    cuerpo += nota("U2 viene en 12 V de fabrica: dejar los pads A y B ABIERTOS (5 V) y medir antes de conectar.", 20.32, 68.58, 1.27)
    cuerpo += nota("R2/R3 miden la bateria despues de SW1 (no consumen apagado).", 220.98, 66.04, 1.27)
    cuerpo += nota("LOGICA: pines de la XIAO iguales al prototipo (firmware v2.4 sin cambios).\n"
                   "Sin pull-down en D8/D9 (pines de arranque). R1 mantiene el PN5180 inactivo al arrancar.", 20.32, 93.98)
    cuerpo += nota("J2: header 1x13 del modulo PN5180 (orden verificado en el modulo real).\n"
                   "+5V = radio, +3V3 = logica: nunca unidos.", 165.1, 168.91, 1.27)
    cuerpo += nota("J3: modulo de vibracion montado en la placa (GND, LED, MOT, VCC). El pin LED no se usa.\nJ5: botones de la caja, cada uno entre su pin y GND.", 213.36, 160.02, 1.27)

    sch = (f'(kicad_sch (version 20230121) (generator eeschema)\n'
           f'  (uuid {ROOT})\n  (paper "A4")\n'
           f'  (title_block (title "Lector Magico - PCB v1") (date "2026-12-08") (rev "1")\n'
           f'    (company "MentaByte / lector-nfc") (comment 1 "Generado por hardware/pcb/generador/gen_sch.py"))\n'
           f'  (lib_symbols\n' + "".join(libs.values()) + '  )\n' + cuerpo +
           f'  (sheet_instances (path "/" (page "1")))\n)\n')
    with open(os.path.join(proj, "lector_magico.kicad_sch"), "w") as f:
        f.write(sch)


if __name__ == "__main__":
    generar(sys.argv[1])
