#!/bin/sh
# Gera o .pptx, converte para PDF com o LibreOffice e monta folhas de conferência.
# Uso: sh conferir.sh [abertura p1 ...]   -> saida/<nome>.pptx e saida/_cap/<nome>/folhaNN.png
set -e
cd "$(dirname "$0")"
if [ $# -eq 0 ]; then nome=seminario; else nome=$(echo "$*" | tr ' ' '_'); fi
docker run --rm -u "$(id -u):$(id -g)" -e HOME=/tmp -v "$PWD":/w -v "$PWD/../slides/img":/img:ro seminario-pptx sh -c '
  set -e
  nome="$1"; shift
  python gerar.py "$@"
  cap="saida/_cap/${nome:?}"
  mkdir -p "$cap"
  find "$cap" -maxdepth 1 -name "*.png" -delete
  soffice -env:UserInstallation=file:///tmp/lo --headless --convert-to pdf --outdir "$cap" "saida/$nome.pptx" >/dev/null 2>&1
  pdftoppm -r 60 -png "$cap/$nome.pdf" "$cap/pg"
  python folhas.py "$cap"
' sh "$nome" "$@"
