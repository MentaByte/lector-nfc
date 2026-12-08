"""Puente entre KiCad (pcbnew) y el ruteador.

  exportar <pcb> <json>   escribe pads, agujeros y redes en JSON
  importar <pcb> <json>   agrega pistas y vías ruteadas, rellena zonas y guarda
"""
import json
import sys
import pcbnew

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from datos import ORIGEN, ANCHO, ALTO, SIN_COSTURAS  # noqa: E402

TO = pcbnew.ToMM


def poligono(pad, layer):
    ps = pcbnew.SHAPE_POLY_SET()
    pad.TransformShapeToPolygon(ps, layer, 0, pcbnew.FromMM(0.005))
    out = []
    for k in range(ps.OutlineCount()):
        ch = ps.Outline(k)
        out.append([(TO(ch.CPoint(i).x) - ORIGEN[0], TO(ch.CPoint(i).y) - ORIGEN[1])
                    for i in range(ch.PointCount())])
    return out


def exportar(pcb, js):
    b = pcbnew.LoadBoard(pcb)
    pads, holes = [], []
    for fp in b.GetFootprints():
        for p in fp.Pads():
            pos = p.GetPosition()
            cx, cy = TO(pos.x) - ORIGEN[0], TO(pos.y) - ORIGEN[1]
            d = p.GetDrillSize()
            if d.x > 0:
                holes.append(dict(net=p.GetNetname(), cx=cx, cy=cy, r=TO(max(d.x, d.y)) / 2))
            capas = {}
            for nombre, lid in (("F", pcbnew.F_Cu), ("B", pcbnew.B_Cu)):
                if p.IsOnLayer(lid) and p.GetAttribute() != pcbnew.PAD_ATTRIB_NPTH:
                    capas[nombre] = poligono(p, lid)
            if capas:
                pads.append(dict(ref=fp.GetReference(), num=p.GetNumber(), net=p.GetNetname(),
                                 cx=cx, cy=cy, smd=(d.x == 0), capas=capas))
    json.dump(dict(ancho=ANCHO, alto=ALTO, pads=pads, holes=holes, sin_costuras=SIN_COSTURAS), open(js, "w"))


def importar(pcb, js):
    b = pcbnew.LoadBoard(pcb)
    datos = json.load(open(js))
    nets = b.GetNetsByName()
    ly = {"F": pcbnew.F_Cu, "B": pcbnew.B_Cu}

    def P(x, y):
        return pcbnew.VECTOR2I(pcbnew.FromMM(x + ORIGEN[0]), pcbnew.FromMM(y + ORIGEN[1]))

    for t in datos["tracks"]:
        tr = pcbnew.PCB_TRACK(b)
        tr.SetStart(P(*t["a"]))
        tr.SetEnd(P(*t["b"]))
        tr.SetWidth(pcbnew.FromMM(t["w"]))
        tr.SetLayer(ly[t["capa"]])
        tr.SetNet(nets[t["net"]])
        b.Add(tr)
    for v in datos["vias"]:
        via = pcbnew.PCB_VIA(b)
        via.SetPosition(P(v["x"], v["y"]))
        via.SetWidth(pcbnew.FromMM(v["d"]))
        via.SetDrill(pcbnew.FromMM(v["drill"]))
        via.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        via.SetNet(nets[v["net"]])
        b.Add(via)
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    b.Save(pcb)
    print(f"{len(datos['tracks'])} pistas, {len(datos['vias'])} vias")


if __name__ == "__main__":
    {"exportar": exportar, "importar": importar}[sys.argv[1]](sys.argv[2], sys.argv[3])
