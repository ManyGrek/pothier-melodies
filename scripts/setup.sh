#!/usr/bin/env bash
# Instala lo necesario para compilar la edición (LuaLaTeX + Gregorio + poppler).
set -euo pipefail

if kpsewhich gregoriotex.sty >/dev/null 2>&1 \
   && command -v gregorio >/dev/null 2>&1 \
   && command -v lualatex >/dev/null 2>&1 \
   && command -v latexmk >/dev/null 2>&1 \
   && command -v pdftoppm >/dev/null 2>&1 \
   && fc-list | grep -q 'TeX Gyre Pagella'; then
  echo "Dependencias ya instaladas."
else
  SUDO=""
  if [ "$(id -u)" -ne 0 ]; then SUDO="sudo"; fi
  $SUDO apt-get update
  $SUDO apt-get install -y --no-install-recommends \
    texlive-luatex texlive-music texlive-lang-french texlive-lang-spanish \
    texlive-latex-extra texlive-fonts-recommended latexmk \
    fonts-texgyre poppler-utils python3-pil
fi

echo "gregorio: $(gregorio --version | head -1)"
echo "gregoriotex.sty: $(kpsewhich gregoriotex.sty)"

# El PDF se subió en dos partes (límite de 25 MB de la web de GitHub); aquí se une.
if [ ! -f fuente/pothier-1880.pdf ] \
   && [ -f fuente/pothier-1880-parte1.pdf ] && [ -f fuente/pothier-1880-parte2.pdf ]; then
  pdfunite fuente/pothier-1880-parte1.pdf fuente/pothier-1880-parte2.pdf fuente/pothier-1880.pdf
  echo "PDF unido: $(pdfinfo fuente/pothier-1880.pdf | grep Pages)  (deben ser 288)"
fi

# Texto OCR de referencia
if [ -f fuente/pothier-1880.pdf ] && [ ! -f fuente/ocr.txt ]; then
  pdftotext -layout fuente/pothier-1880.pdf fuente/ocr.txt
  echo "OCR extraído en fuente/ocr.txt"
fi
