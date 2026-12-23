#!/bin/sh
# Télécharge les modèles de l'atlas HuBMAP (environ 100 Mo) dans corps/glb
cd "$(dirname "$0")/../corps" && mkdir -p glb && cd glb
while read -r u; do [ -f "$(basename "$u")" ] || curl -fsSLO "$u" || exit 1; done < ../modeles.txt
