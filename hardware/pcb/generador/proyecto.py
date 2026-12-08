"""Escribe lector_magico.kicad_pro (clases de red y reglas) y fp-lib-table.
Se corre al final porque pcbnew.Save() reescribe el .kicad_pro sin las clases.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from datos import POTENCIA  # noqa: E402


def cls(name, w, vd=0.6, vdr=0.3):
    return {"name": name, "clearance": 0.2, "track_width": w, "via_diameter": vd, "via_drill": vdr,
            "microvia_diameter": 0.3, "microvia_drill": 0.1, "diff_pair_width": 0.2, "diff_pair_gap": 0.25,
            "diff_pair_via_gap": 0.25, "wire_width": 6, "bus_width": 12, "line_style": 0,
            "schematic_color": "rgba(0, 0, 0, 0.000)", "pcb_color": "rgba(0, 0, 0, 0.000)"}


def main(proj):
    pro = {
        "board": {"design_settings": {"rules": {
            "min_clearance": 0.2, "min_track_width": 0.2, "min_via_diameter": 0.9,
            "min_through_hole_diameter": 0.5, "min_copper_edge_clearance": 0.3,
            "min_hole_clearance": 0.25, "min_hole_to_hole": 0.25, "min_silk_clearance": 0.0,
            "min_text_height": 0.8, "min_text_thickness": 0.08}}},
        "meta": {"filename": "lector_magico.kicad_pro", "version": 1},
        "net_settings": {
            "classes": [cls("Default", 0.25, 0.9, 0.5), cls("Potencia", 0.8, 1.0, 0.5), cls("3V3", 0.4, 0.9, 0.5)],
            "meta": {"version": 3},
            "netclass_patterns": [{"netclass": "Potencia", "pattern": p} for p in POTENCIA]
                                 + [{"netclass": "3V3", "pattern": "+3V3"}]},
        "pcbnew": {"page_layout_descr_file": ""},
        "schematic": {"legacy_lib_dir": "", "legacy_lib_list": []},
        "sheets": [], "text_variables": {},
    }
    json.dump(pro, open(os.path.join(proj, "lector_magico.kicad_pro"), "w"), indent=2)
    open(os.path.join(proj, "fp-lib-table"), "w").write(
        '(fp_lib_table\n  (version 7)\n  (lib (name "lector_magico")(type "KiCad")'
        '(uri "${KIPRJMOD}/lector_magico.pretty")(options "")(descr "Huellas de los modulos del lector"))\n)\n')


if __name__ == "__main__":
    main(sys.argv[1])
