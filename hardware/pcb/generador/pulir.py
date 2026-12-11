"""Último paso: corrige conexiones térmicas incompletas y vías sueltas, rellena zonas
y escribe el reporte DRC. Uso: python3 pulir.py <pcb> <reporte.txt>
"""
import re
import sys
import pcbnew


def drc(board, rep):
    pcbnew.WriteDRCReport(board, rep, pcbnew.EDA_UNITS_MILLIMETRES, True)
    return open(rep).read()


def main(pcb, rep):
    b = pcbnew.LoadBoard(pcb)
    for _ in range(3):
        pcbnew.ZONE_FILLER(b).Fill(b.Zones())
        txt = drc(b, rep)
        cambios = 0
        # Pads con térmico incompleto: conexión sólida al plano
        for m in re.finditer(r"\[starved_thermal\].*?\n.*?\n.*?\n\s*@\(([\d.]+) mm, ([\d.]+) mm\): (?:PTH )?[Pp]ad (\S+) \[GND\] of (\S+)", txt):
            ref, num = m.group(4), m.group(3)
            fp = b.FindFootprintByReference(ref)
            for p in fp.Pads():
                if p.GetNumber() == num:
                    p.SetZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
                    cambios += 1
        # Vías conectadas a una sola capa
        for m in re.finditer(r"\[via_dangling\].*?\n.*?\n\s*@\(([\d.]+) mm, ([\d.]+) mm\)", txt):
            x, y = pcbnew.FromMM(float(m.group(1))), pcbnew.FromMM(float(m.group(2)))
            for t in list(b.GetTracks()):
                if t.GetClass() == "PCB_VIA" and abs(t.GetPosition().x - x) < 2000 and abs(t.GetPosition().y - y) < 2000:
                    b.Remove(t)
                    cambios += 1
        # Vías de GND demasiado cerca de otro agujero: sobran (el plano ya une las dos caras)
        for m in re.finditer(r"\[hole_near_hole\].*?\n.*?\n\s*@\(([\d.]+) mm, ([\d.]+) mm\): Via \[GND\]", txt):
            x, y = pcbnew.FromMM(float(m.group(1))), pcbnew.FromMM(float(m.group(2)))
            for t in list(b.GetTracks()):
                if t.GetClass() == "PCB_VIA" and t.GetNetname() == "GND" and abs(t.GetPosition().x - x) < 2000 and abs(t.GetPosition().y - y) < 2000:
                    b.Remove(t)
                    cambios += 1
        if not cambios:
            break
    b.Save(pcb)
    print("\n".join(l for l in txt.splitlines() if l.startswith("** Found")))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
