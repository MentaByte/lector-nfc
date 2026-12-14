#!/bin/bash
# Regenera todo el diseño desde datos.py.
# Requiere: KiCad 7 (kicad-cli y módulo pcbnew) y un python con numpy+scipy en $PY_ROUTER.
set -e
cd "$(dirname "$0")/.."
PY_ROUTER=${PY_ROUTER:-python3}
TMP=generador/_tmp; mkdir -p $TMP
/usr/bin/python3 generador/huellas.py lector_magico.pretty
/usr/bin/python3 generador/gen_sch.py .
/usr/bin/python3 generador/gen_pcb.py .
/usr/bin/python3 generador/geom.py exportar lector_magico.kicad_pcb $TMP/geo.json
$PY_ROUTER generador/router.py $TMP/geo.json $TMP/ruteo.json
/usr/bin/python3 generador/geom.py importar lector_magico.kicad_pcb $TMP/ruteo.json
/usr/bin/python3 generador/rotulos.py lector_magico.kicad_pcb
/usr/bin/python3 generador/pulir.py lector_magico.kicad_pcb fabricacion/drc.txt
/usr/bin/python3 generador/proyecto.py .
