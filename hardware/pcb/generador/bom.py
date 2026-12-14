"""Escribe la BOM y el CPL en el formato de JLCPCB (y una BOM completa para comprar).
Uso: python3 bom.py <pos.csv de kicad-cli> <carpeta_salida>
"""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from datos import COMP  # noqa: E402

# Piezas que JLCPCB puede montar (SMD con código LCSC); el resto se suelda a mano
SMD_JLC = {r for r, c in COMP.items() if "lcsc" in c}


def main(pos, out):
    filas = list(csv.DictReader(open(pos)))
    # CPL: solo lo que monta JLCPCB
    with open(os.path.join(out, "cpl_jlcpcb.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
        for r in filas:
            if r["Ref"] in SMD_JLC:
                w.writerow([r["Ref"], f'{float(r["PosX"]):.3f}mm', f'{float(r["PosY"]):.3f}mm',
                            "Top", f'{float(r["Rot"]):.0f}'])
    # BOM JLCPCB agrupada por valor + huella
    grupos = {}
    for ref in sorted(SMD_JLC):
        c = COMP[ref]
        k = (c["val"], c["fp"].split(":")[1], c["lcsc"])
        grupos.setdefault(k, []).append(ref)
    with open(os.path.join(out, "bom_jlcpcb.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"])
        for (val, fp, lcsc), refs in sorted(grupos.items()):
            w.writerow([val, ",".join(refs), fp, lcsc])
    # BOM completa
    with open(os.path.join(out, "bom_completa.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Referencia", "Valor", "Descripcion", "Huella", "LCSC", "Montaje"])
        for ref, c in COMP.items():
            w.writerow([ref, c["val"], c["desc"], c["fp"], c.get("lcsc", ""),
                        "A mano"])
        w.writerow(["H1-H2", "M3", "Agujero 3.5 mm alineado con el PN5180 (2)", "MountingHole_3.5mm", "", "-"])
        w.writerow(["H3-H4", "M2", "Agujero de montaje 2.2 mm (2)", "MountingHole_2.2mm_M2", "", "-"])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
