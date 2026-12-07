#!/bin/bash
# Sustentación individual (V1, costos de participación). Uso, desde la raíz: bash casos/individual/correr.sh
echo "Juan Fernando Garcia Restrepo - V1 costos de participacion (rama juan-fernando-garcia-individual)"
for r in 1 2 3; do
  echo
  echo "===== REGLA $r"
  REGLA=$r python -m experimentos.casos casos/individual/variante_1.json --seleccion A | grep "f(S)=\|ronda 1:" | sed 's/  reparto:.*//'
done
git restore resultados/casos
