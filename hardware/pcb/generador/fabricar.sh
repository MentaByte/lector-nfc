#!/bin/bash
# Exporta los archivos de fabricación para JLCPCB desde lector_magico.kicad_pcb.
set -e
cd "$(dirname "$0")/.."
OUT=fabricacion
G=$OUT/gerbers
rm -rf $G && mkdir -p $G
kicad-cli pcb export gerbers --subtract-soldermask \
  --layers F.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts \
  -o $G/ lector_magico.kicad_pcb
kicad-cli pcb export drill --format excellon --excellon-separate-th --excellon-units mm \
  --excellon-zeros-format decimal --excellon-oval-format alternate -o $G/ lector_magico.kicad_pcb
rm -f $OUT/lector_magico_gerbers_jlcpcb.zip
(cd $G && zip -q ../lector_magico_gerbers_jlcpcb.zip *)
kicad-cli pcb export pos --format csv --units mm --side front -o $OUT/_pos.csv lector_magico.kicad_pcb
kicad-cli sch export pdf -o $OUT/esquematico.pdf lector_magico.kicad_sch
/usr/bin/python3 generador/bom.py $OUT/_pos.csv $OUT
rm -f $OUT/_pos.csv
rm -f $OUT/lector_magico_kicad_para_easyeda.zip
zip -qr $OUT/lector_magico_kicad_para_easyeda.zip lector_magico.kicad_pro lector_magico.kicad_sch \
  lector_magico.kicad_pcb lector_magico.pretty fp-lib-table
