#!/bin/sh
# Télécharge les modèles d'origine (environ 400 Mo) dans corps/ ; ils restent hors de GitHub
cd "$(dirname "$0")/../corps" || exit 1
for s in homme femme; do mkdir -p "glb-$s"
  while read -r u; do f="glb-$s/$(basename "$u")"; [ -f "$f" ] || { curl -fsSL -o "$f.part" "$u" && mv "$f.part" "$f"; } || exit 1; done < "modeles-$s.txt"
done
B=https://dbarchive.biosciencedbc.jp/data/bodyparts3d/LATEST
mkdir -p bp3d && cd bp3d || exit 1
[ -f isa_element_parts.txt ] || curl -fsSLO "$B/isa_element_parts.txt" || exit 1
[ -f isa.zip ] || { curl -fsSL -o isa.zip.part "$B/isa_BP3D_4.0_obj_99.zip" && mv isa.zip.part isa.zip; } || exit 1
[ -d obj ] || unzip -jq isa.zip '*.obj' -d obj
