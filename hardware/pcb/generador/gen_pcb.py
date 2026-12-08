"""Genera lector_magico.kicad_pcb (sin rutear) desde datos.py.
Uso: python3 gen_pcb.py <carpeta_proyecto>
Requiere el módulo pcbnew de KiCad 7.
"""
import os
import sys
import pcbnew

sys.path.insert(0, os.path.dirname(__file__))
from datos import COMP, AGUJEROS, ORIGEN, ANCHO, ALTO, KL, REFPOS  # noqa: E402

KICAD_FP = "/usr/share/kicad/footprints"


def mm(v):
    return pcbnew.FromMM(v)


def P(x, y):
    return pcbnew.VECTOR2I(mm(ORIGEN[0] + x), mm(ORIGEN[1] + y))


def cargar_huella(fpid, proj):
    lib, name = fpid.split(":")
    path = os.path.join(proj, f"{KL}.pretty") if lib == KL else os.path.join(KICAD_FP, lib + ".pretty")
    fp = pcbnew.FootprintLoad(path, name)
    if fp is None:
        raise SystemExit(f"No encuentro la huella {fpid}")
    fp.SetFPID(pcbnew.LIB_ID(lib, name))
    return fp


def silk(board, txt, x, y, size=0.8, rot=0, layer=pcbnew.F_SilkS, bold=False):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(txt)
    t.SetPosition(P(x, y))
    t.SetLayer(layer)
    t.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size)))
    t.SetTextThickness(mm(size * (0.2 if bold else 0.15)))
    t.SetTextAngleDegrees(rot)
    if layer == pcbnew.B_SilkS:
        t.SetMirrored(True)
    board.Add(t)
    return t


def contorno(board):
    r = 1.0  # esquinas redondeadas
    W, H = ANCHO, ALTO
    segs = [((r, 0), (W - r, 0)), ((W, r), (W, H - r)), ((W - r, H), (r, H)), ((0, H - r), (0, r))]
    for a, b in segs:
        s = pcbnew.PCB_SHAPE(board)
        s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(P(*a))
        s.SetEnd(P(*b))
        s.SetLayer(pcbnew.Edge_Cuts)
        s.SetWidth(mm(0.1))
        board.Add(s)
    import math
    k = r * (1 - math.sqrt(0.5))
    arcs = [((0, r), (k, k), (r, 0)), ((W - r, 0), (W - k, k), (W, r)),
            ((W, H - r), (W - k, H - k), (W - r, H)), ((r, H), (k, H - k), (0, H - r))]
    for a, m, b in arcs:
        s = pcbnew.PCB_SHAPE(board)
        s.SetShape(pcbnew.SHAPE_T_ARC)
        s.SetArcGeometry(P(*a), P(*m), P(*b))
        s.SetLayer(pcbnew.Edge_Cuts)
        s.SetWidth(mm(0.1))
        board.Add(s)


def zona_gnd(board, net, layer, prioridad=0):
    z = pcbnew.ZONE(board)
    z.SetLayer(layer)
    z.SetNet(net)
    z.SetAssignedPriority(prioridad)
    m = 0.0
    pts = [(m, m), (ANCHO - m, m), (ANCHO - m, ALTO - m), (m, ALTO - m)]
    ol = z.Outline()
    ol.NewOutline()
    for x, y in pts:
        ol.Append(mm(ORIGEN[0] + x), mm(ORIGEN[1] + y))
    z.SetLocalClearance(mm(0.3))
    z.SetMinThickness(mm(0.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THT_THERMAL)
    z.SetThermalReliefGap(mm(0.4))
    z.SetThermalReliefSpokeWidth(mm(0.5))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    board.Add(z)
    return z


def construir(proj):
    board = pcbnew.BOARD()
    ds = board.GetDesignSettings()
    ds.SetCopperLayerCount(2)
    ds.m_TrackMinWidth = mm(0.2)
    ds.m_ViasMinSize = mm(0.5)
    ds.m_MinThroughDrill = mm(0.3)
    ds.m_CopperEdgeClearance = mm(0.3)
    ds.m_MinClearance = mm(0.2)
    board.SetBoardThickness = mm(1.6)

    nets = {}

    def net(n):
        if n not in nets:
            ni = pcbnew.NETINFO_ITEM(board, n)
            board.Add(ni)
            nets[n] = ni
        return nets[n]

    for ref, c in COMP.items():
        fp = cargar_huella(c["fp"], proj)
        fp.SetReference(ref)
        fp.SetValue(c["val"])
        x, y, rot = c["pcb"]
        fp.SetPosition(P(x, y))
        fp.SetOrientationDegrees(rot)
        for pad in fp.Pads():
            num = pad.GetNumber()
            if num in c["pins"] and c["pins"][num][1]:
                pad.SetNet(net(c["pins"][num][1]))
        fp.Reference().SetTextSize(pcbnew.VECTOR2I(mm(0.8), mm(0.8)))
        fp.Reference().SetTextThickness(mm(0.12))
        fp.Value().SetVisible(False)
        if ref in REFPOS:
            if REFPOS[ref] is None:
                fp.Reference().SetVisible(False)
            else:
                rx, ry, rr = REFPOS[ref]
                fp.Reference().SetPosition(P(rx, ry))
                fp.Reference().SetTextAngleDegrees(rr)
        if "lcsc" in c:
            fp.SetProperty("LCSC", c["lcsc"])
        board.Add(fp)

    for i, (x, y) in enumerate(AGUJEROS):
        fp = pcbnew.FootprintLoad(os.path.join(KICAD_FP, "MountingHole.pretty"), "MountingHole_2.2mm_M2")
        fp.SetFPID(pcbnew.LIB_ID("MountingHole", "MountingHole_2.2mm_M2"))
        fp.SetReference(f"H{i+1}")
        fp.Reference().SetVisible(False)
        fp.Value().SetVisible(False)
        fp.SetPosition(P(x, y))
        board.Add(fp)

    contorno(board)
    gnd = net("GND")
    zona_gnd(board, gnd, pcbnew.B_Cu)
    zona_gnd(board, gnd, pcbnew.F_Cu)
    return board


def serigrafia(board):
    # Textos de serigrafía (capa superior)
    silk(board, "PN5180", 19.5, 6.0, 0.9, bold=True)
    silk(board, "U2: SOLO 5 V", 27.5, 7.7, 0.8, bold=True)
    silk(board, "5V", 3.76, 4.7, 0.8)
    silk(board, "GND", 24.08, 4.7, 0.8)
    silk(board, "REQ", 34.24, 4.7, 0.8)
    silk(board, "PROG", 10.4, 56.6, 0.8, bold=True)
    silk(board, "CARGA", 29.0, 56.6, 0.8, bold=True)
    silk(board, "ON", 3.2, 18.3, 0.8, bold=True)
    silk(board, "OFF", 3.2, 31.0, 0.8, bold=True)
    silk(board, "+", 27.3, 28.4, 1.0, bold=True)
    silk(board, "-", 29.3, 28.4, 1.0, bold=True)
    silk(board, "BAT", 32.4, 28.4, 0.8)
    for k, nm in enumerate(["GND", "LED", "MOT", "VCC"]):
        silk(board, nm, 7.0 + 2.54 * k, 30.25, 0.8)
    for k, nm in enumerate(["VCC", "DAT", "GND"]):
        silk(board, nm, 18.4 + 2.54 * k, 30.25, 0.8)
    silk(board, "PLAY", 9.95, 29.2, 0.8, bold=True)
    silk(board, "BTN2", 19.65, 29.2, 0.8, bold=True)
    # Capa inferior
    silk(board, "LECTOR MAGICO v1", 19.0, 42.0, 1.2, layer=pcbnew.B_SilkS, bold=True)
    silk(board, "MentaByte / lector-nfc", 19.0, 44.2, 0.8, layer=pcbnew.B_SilkS)
    silk(board, "U2: SOLO 5 V (pads A y B abiertos)", 19.0, 47.0, 0.8, layer=pcbnew.B_SilkS)
    silk(board, "verificar antes de conectar el PN5180", 19.0, 48.5, 0.8, layer=pcbnew.B_SilkS)
    silk(board, "Cortar al ras los pines THT", 19.0, 51.0, 0.8, layer=pcbnew.B_SilkS)
    silk(board, "(bateria pegada atras)", 19.0, 52.5, 0.8, layer=pcbnew.B_SilkS)


if __name__ == "__main__":
    proj = sys.argv[1]
    b = construir(proj)
    serigrafia(b)
    out = os.path.join(proj, "lector_magico.kicad_pcb")
    b.Save(out)
    print("guardado", out)
