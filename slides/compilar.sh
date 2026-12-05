#!/bin/sh
# Compila slides.pdf no contêiner seminario-tex (imagem em docker/tex.Dockerfile).
# Uso: sh slides/compilar.sh        (a partir de qualquer pasta)
set -e
cd "$(dirname "$0")/.."
docker run --rm -u "$(id -u):$(id -g)" -e HOME=/tmp -v "$PWD":/work -w /work/slides seminario-tex \
  latexmk -pdf -interaction=nonstopmode -halt-on-error slides.tex
