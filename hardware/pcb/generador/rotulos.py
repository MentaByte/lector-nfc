"""Coloca la serigrafía (textos y referencias) con letra de 2 mm.

Reglas de JLCPCB (pcb-capabilities, sección Legend): trazo >= 0.15 mm, alto >= 1.0 mm,
proporción ancho:alto 1:6 y 0.15 mm entre serigrafía y pads. Aquí: alto 2.0 mm y trazo 0.16 mm
(preferencia del usuario: más fino que la proporción 1:6 sugerida, pero sobre el mínimo de 0.15 mm).

Cada texto se prueba en posiciones candidatas y se queda en la primera que no toca pads,
agujeros, bordes, contornos de serigrafía de las huellas ni otros textos.
Uso: python3 rotulos.py <pcb>
"""
import math
import sys
import pcbnew

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from datos import ORIGEN, ANCHO, ALTO, REF_OCULTAS  # noqa: E402

ALTO_TXT = 2.0
TRAZO = 0.16          # >= 0.15 de JLCPCB
SEP_PAD = 0.2         # >= 0.15 de JLCPCB (las cajas de texto son del trazo real)
SEP_TXT = 0.1           # entre textos (no es regla de JLCPCB); deja leer filas a 2.54
SEP_BORDE = 0.5
MODULOS = {"U1", "U2", "U3", "J3", "J2"}
PREFERIDO = {"C1": [(15.3, 9.6, 0), (15.2, 9.6, 0)],      # se colocan primero, en este orden
             "R1": [(18.35, 9.2, 90), (18.3, 9.2, 90)],
             "R2": [(27.6, 7.85, 0), (27.6, 7.8, 0)],
             "R3": [(32.6, 7.85, 0), (32.6, 7.8, 0)]}


def mm(v):
    return pcbnew.FromMM(v)


def P(x, y):
    return pcbnew.VECTOR2I(mm(ORIGEN[0] + x), mm(ORIGEN[1] + y))


def caja(item):
    """Caja en mm. Para textos usa el trazo real (GetBoundingBox agrega ~0.5 mm de aire)."""
    if item.GetClass() in ("PCB_TEXT", "FP_TEXT"):
        bb = item.GetEffectiveTextShape().BBox()
    else:
        bb = item.GetBoundingBox()
    return (pcbnew.ToMM(bb.GetLeft()) - ORIGEN[0], pcbnew.ToMM(bb.GetTop()) - ORIGEN[1],
            pcbnew.ToMM(bb.GetRight()) - ORIGEN[0], pcbnew.ToMM(bb.GetBottom()) - ORIGEN[1])


def crece(c, d):
    return (c[0] - d, c[1] - d, c[2] + d, c[3] + d)


def choca(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def cajas_silk(g):
    """Un rectángulo o polígono de serigrafía es un contorno, no un bloque: una caja por lado."""
    if g.GetClass() not in ("FP_TEXT", "PCB_TEXT") and g.GetShape() in (pcbnew.SHAPE_T_RECT, pcbnew.SHAPE_T_POLY):
        if g.GetShape() == pcbnew.SHAPE_T_RECT:
            pts = [g.GetStart(), pcbnew.VECTOR2I(g.GetEnd().x, g.GetStart().y), g.GetEnd(),
                   pcbnew.VECTOR2I(g.GetStart().x, g.GetEnd().y)]
        else:
            o = g.GetPolyShape().Outline(0)
            pts = [o.CPoint(i) for i in range(o.PointCount())]
        w = pcbnew.ToMM(g.GetWidth()) / 2
        out = []
        for a, b in zip(pts, pts[1:] + pts[:1]):
            xs = sorted((pcbnew.ToMM(a.x) - ORIGEN[0], pcbnew.ToMM(b.x) - ORIGEN[0]))
            ys = sorted((pcbnew.ToMM(a.y) - ORIGEN[1], pcbnew.ToMM(b.y) - ORIGEN[1]))
            out.append((xs[0] - w, ys[0] - w, xs[1] + w, ys[1] + w))
        return out
    return [caja(g)]


class Mapa:
    def __init__(self, board):
        self.obs = {"F": [], "B": []}     # (caja, etiqueta)
        self.patios = []                  # (caja, ref) patios de huellas
        for f in board.GetFootprints():
            ref = f.GetReference()
            for p in f.Pads():
                c = crece(caja(p), SEP_PAD)
                if p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH):
                    lados = "FB"
                else:
                    lados = "F" if p.IsOnLayer(pcbnew.F_Cu) else "B"
                for s in lados:
                    self.obs[s].append((c, f"pad {ref}.{p.GetNumber()}"))
            for g in f.GraphicalItems():
                L = g.GetLayer()
                if L in (pcbnew.F_SilkS, pcbnew.B_SilkS):
                    if g.GetClass() in ("FP_TEXT", "PCB_TEXT") and not g.IsVisible():
                        continue
                    s = "F" if L == pcbnew.F_SilkS else "B"
                    for c in cajas_silk(g):
                        self.obs[s].append((crece(c, 0.1), f"silk {ref}"))
            cy = f.GetCourtyard(pcbnew.F_Cu)
            if cy.OutlineCount():
                bb = cy.BBox()
                self.patios.append(((pcbnew.ToMM(bb.GetLeft()) - ORIGEN[0], pcbnew.ToMM(bb.GetTop()) - ORIGEN[1],
                                     pcbnew.ToMM(bb.GetRight()) - ORIGEN[0], pcbnew.ToMM(bb.GetBottom()) - ORIGEN[1]), ref))

    def libre(self, c, lado, ref=None, evitar_patios=False):
        if c[0] < SEP_BORDE or c[1] < SEP_BORDE or c[2] > ANCHO - SEP_BORDE or c[3] > ALTO - SEP_BORDE:
            return False
        for o, _ in self.obs[lado]:
            if choca(c, o):
                return False
        if evitar_patios:
            for o, r in self.patios:
                if r != ref and choca(c, o):
                    return False
        return True

    def ocupar(self, c, lado, que):
        self.obs[lado].append((crece(c, SEP_TXT), que))


def estilo(t):
    t.SetTextSize(pcbnew.VECTOR2I(mm(ALTO_TXT), mm(ALTO_TXT)))
    t.SetTextThickness(mm(TRAZO))
    t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER)
    t.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)


def espiral(x, y, radio, paso=0.25, solo=None):
    yield (x, y)
    n = int(radio / paso)
    pts = []
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            if solo == "x" and j:
                continue
            if solo == "y" and i:
                continue
            if i or j:
                pts.append((math.hypot(i, j), x + i * paso, y + j * paso))
    for _, px, py in sorted(pts):
        yield (px, py)


def colocar(mapa, t, lado, candidatos, que, ref=None, estricto=True):
    """candidatos: iterable de (x, y, angulo). Con estricto no pisa patios ajenos
    (lo que queda debajo de un módulo no se vería)."""
    cands = list(candidatos)
    pasadas = (False,) if lado == "B" else (True,) if estricto else (True, False)
    for evitar in pasadas:
        for x, y, ang in cands:
            t.SetTextAngleDegrees(ang)
            t.SetPosition(P(x, y))
            c = caja(t)
            if mapa.libre(c, lado, ref, evitar):
                mapa.ocupar(c, lado, que)
                return True
    return False


# Textos fijos de la placa: (texto, lado, x, y, ángulo, radio de búsqueda, eje, obligatorio)
TEXTOS = [
    ("5V", "F", 6.26, 4.5, 0, 1.5, None, True),
    ("GND", "F", 26.58, 4.5, 0, 1.5, None, True),
    ("REQ", "F", 36.74, 4.5, 0, 1.5, None, True),
    ("ON", "F", 7.2, 18.6, 90, 1.5, None, True),
    ("OFF", "F", 7.2, 11.8, 90, 1.5, None, True),
    ("+", "F", 41.8, 34.3, 0, 1.0, None, True),
    ("-", "F", 41.8, 31.7, 0, 1.0, None, True),
    ("BAT", "F", 44.6, 33.0, 90, 2.0, "y", True),
    ("PLY", "F", 40.6, 38.4, 0, 1.0, "x", True),
    ("GND", "F", 40.6, 40.94, 0, 1.0, "x", True),
    ("BT2", "F", 40.6, 43.48, 0, 1.0, "x", True),
    ("PROG", "B", 10.4, 73.0, 0, 1.5, None, True),
    ("CARGA", "B", 32.0, 73.0, 0, 1.5, None, True),
    ("U2: SOLO 5V", "F", 26.8, 17.4, 0, 3.0, None, False),
    ("BOTONES", "F", 41.5, 46.0, 0, 2.0, None, False),
    ("PN5180", "F", 20.5, 5.6, 0, 2.0, None, False),
]
# Textos que pueden ir dentro del patio de su pieza (junto a los pines, lejos del cuerpo)
DUENO = {"ON": "SW1", "OFF": "SW1", "5V": "J2", "GND": "J2", "REQ": "J2"}
INFERIOR = ["LECTOR MAGICO v1", "MentaByte/lector-nfc", "U2: SOLO 5V", "(PADS A Y B ABIERTOS)",
            "MEDIR ANTES DEL PN5180", "CORTAR PINES AL RAS"]


def main(pcb):
    b = pcbnew.LoadBoard(pcb)
    # Quitar textos de placa anteriores
    for d in list(b.GetDrawings()):
        if d.GetClass() == "PCB_TEXT" and d.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS):
            b.Delete(d)
    # Las referencias no van como obstáculos: se colocan aquí
    for f in b.GetFootprints():
        f.Value().SetVisible(False)
        # Textos propios de las huellas (pines del módulo de vibración, etc.): mismo trazo
        for g in f.GraphicalItems():
            if g.GetClass() in ("FP_TEXT", "PCB_TEXT") and g.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS):
                g.SetTextThickness(mm(TRAZO))
    mapa = Mapa(b)
    fallas, opcionales = [], []

    def nuevo(txt, lado):
        t = pcbnew.PCB_TEXT(b)
        t.SetText(txt)
        t.SetLayer(pcbnew.F_SilkS if lado == "F" else pcbnew.B_SilkS)
        if lado == "B":
            t.SetMirrored(True)
        estilo(t)
        return t

    for txt, lado, x, y, ang, rad, eje, oblig in TEXTOS:
        t = nuevo(txt, lado)
        if colocar(mapa, t, lado, ((px, py, ang) for px, py in espiral(x, y, rad, solo=eje)), txt,
                   ref=DUENO.get(txt), estricto=lado == "F"):
            b.Add(t)
        else:
            (fallas if oblig else opcionales).append(txt)

    # Referencias de las huellas
    huellas = sorted(b.GetFootprints(), key=lambda f: (list(PREFERIDO).index(f.GetReference()) if f.GetReference() in PREFERIDO
                                       else len(PREFERIDO) + (f.GetReference() in MODULOS)))
    for f in huellas:
        ref = f.GetReference()
        t = f.Reference()
        if ref in REF_OCULTAS or ref.startswith("H"):
            t.SetVisible(False)
            continue
        t.SetVisible(True)
        t.SetLayer(pcbnew.F_SilkS)
        estilo(t)
        t.SetKeepUpright(True)
        cy = f.GetCourtyard(pcbnew.F_Cu)
        bb = cy.BBox() if cy.OutlineCount() else f.GetBoundingBox(False, False)
        x0, y0 = pcbnew.ToMM(bb.GetLeft()) - ORIGEN[0], pcbnew.ToMM(bb.GetTop()) - ORIGEN[1]
        x1, y1 = pcbnew.ToMM(bb.GetRight()) - ORIGEN[0], pcbnew.ToMM(bb.GetBottom()) - ORIGEN[1]
        cx, cyy = (x0 + x1) / 2, (y0 + y1) / 2
        cands = list(PREFERIDO.get(ref, []))
        if ref in MODULOS:
            cands += [(px, py, 0) for px, py in espiral(cx, cyy, 4.0, 0.5)]
        else:
            h = 1.3
            for d in [0, 0.5, -0.5, 1.0, -1.0, 1.5, -1.5, 2.0, -2.0, 3.0, -3.0, 4.0, -4.0, 5.0, -5.0]:
                cands += [(cx + d, y0 - h, 0), (cx + d, y1 + h, 0)]
                cands += [(x1 + h, cyy + d, 90), (x0 - h, cyy + d, 90)]
                cands += [(x1 + 2.2, cyy + d, 0), (x0 - 2.2, cyy + d, 0)]
            for extra in (0.8, 1.6, 2.4):
                cands += [(cx, y0 - h - extra, 0), (cx, y1 + h + extra, 0),
                          (x1 + h + extra, cyy, 90), (x0 - h - extra, cyy, 90)]
        if not colocar(mapa, t, "F", cands, ref, ref, estricto=ref not in MODULOS):
            t.SetVisible(False)
            (opcionales if ref in MODULOS else fallas).append(ref)

    # Cara inferior: bloque de avisos
    y = 43.0
    for txt in INFERIOR:
        t = nuevo(txt, "B")
        ok = False
        while y < ALTO - 2:
            if colocar(mapa, t, "B", ((ANCHO / 2 + dx, y, 0) for dx in (0, -2, 2, -4, 4)), txt):
                ok = True
                break
            y += 0.5
        if ok:
            b.Add(t)
            y += 2.9
        else:
            opcionales.append(txt)

    b.Save(pcb)
    print("serigrafia: no caben (obligatorios):", fallas)
    print("serigrafia: omitidos (opcionales):", opcionales)


if __name__ == "__main__":
    main(sys.argv[1])
