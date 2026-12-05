# Ambiente de composição dos slides: TeX Live do Debian com latexmk.
FROM debian:trixie-slim

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        latexmk \
        texlive-latex-base texlive-latex-recommended texlive-latex-extra \
        texlive-lang-portuguese texlive-pictures \
        texlive-fonts-recommended texlive-bibtex-extra \
    && rm -rf /var/lib/apt/lists/*

# pdftoppm, para conferir páginas do PDF como imagem.
RUN apt-get update \
    && apt-get install -y --no-install-recommends poppler-utils \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /work/slides
