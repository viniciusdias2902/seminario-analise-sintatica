# Seminário de Compiladores: análise sintática

Slides do seminário da disciplina de Compiladores (Bacharelado em Ciência da Computação, UESPI, Piripiri) sobre
análise sintática: gramáticas livres de contexto, análise descendente, análise ascendente (SLR, LR(1), LALR) e o
gerador Yacc. O seminário tem 7 partes, uma por integrante, com 15 minutos cada.

| | |
|---|---|
| ![Capa](docs/img/capa.png) | ![Mapa dos métodos](docs/img/mapa.png) |
| ![Árvore da análise descendente](docs/img/arvore-descendente.png) | ![Autômato LR(0)](docs/img/automato-lr0.png) |
| ![Tabela SLR](docs/img/tabela-slr.png) | ![Programa Yacc](docs/img/yacc.png) |

## O que tem aqui

O mesmo conteúdo existe em dois formatos:

| Pasta | Formato | Arquivo pronto |
|---|---|---|
| `slides/` | LaTeX Beamer (a fonte do conteúdo) | [`slides/slides.pdf`](slides/slides.pdf) |
| `gslides/` | Gerador de `.pptx` com objetos nativos, para importar no Google Slides | [`gslides/saida/seminario.pptx`](gslides/saida/seminario.pptx) |

As duas versões são independentes: editar uma não atualiza a outra.

## Ambiente

Tudo roda em Docker; não é preciso instalar LaTeX nem Python na máquina. É necessário apenas:

- Docker (no Windows, Docker Desktop com WSL 2);
- um shell POSIX (`sh`), para os scripts.

Clone o repositório e construa as imagens uma única vez:

```bash
git clone git@github.com:viniciusdias2902/seminario-analise-sintatica.git
```

```bash
cd seminario-analise-sintatica
```

```bash
docker build -t seminario-tex -f docker/tex.Dockerfile docker
```

```bash
docker build -t seminario-pptx gslides/docker
```

A primeira imagem (TeX Live) compila o Beamer. A segunda (python-pptx e LibreOffice) gera e confere o `.pptx`;
só é necessária para a pasta `gslides/`.

## Slides em LaTeX (`slides/`)

```bash
sh slides/compilar.sh
```

O resultado é `slides/slides.pdf` (75 quadros, 147 páginas: cada clique é uma página).

- `slides/slides.tex`: preâmbulo, capa, roteiro e mapa dos métodos. Os nomes do grupo e quem apresenta cada parte
  ficam no começo do arquivo (`\nomeum`, `\apresentaum` etc.).
- `slides/partes/parte1.tex` a `parte7.tex`: uma parte por arquivo.
- `slides/beamerthemeModusOperandi.sty`: tema com a paleta Modus Operandi.

Para editar no Overleaf, envie o conteúdo da pasta `slides/` como um projeto e compile `slides.tex` com pdfLaTeX.

## Slides nativos para o Google Slides (`gslides/`)

```bash
sh gslides/conferir.sh
```

O script gera `gslides/saida/seminario.pptx` e, em `gslides/saida/_cap/seminario/`, o PDF e as imagens de cada
slide para conferência. Para gerar só uma parte: `sh gslides/conferir.sh p4`.

Para usar no Google Slides, envie o `.pptx` ao Google Drive e abra com o Google Slides. Texto, tabelas, formas e
setas são objetos nativos e editáveis; cada clique do Beamer é um slide.

- `gslides/lib.py`: biblioteca que desenha os slides (texto, caixas, setas, tabelas, código).
- `gslides/partes/`: o conteúdo, um arquivo por parte.

O `.pptx` é sobrescrito a cada geração: edições feitas direto no Google Slides não voltam para estes arquivos.

## Referência e créditos

- AHO, Alfred V.; LAM, Monica S.; SETHI, Ravi; ULLMAN, Jeffrey D. *Compiladores: princípios, técnicas e
  ferramentas*. 2. ed. São Paulo: Pearson Addison-Wesley, 2008. Capítulo 4.
- A paleta de cores é a do tema Modus Operandi, de Protesilaos Stavrou.
- A disposição do título e do rodapé no Beamer foi adaptada do
  [beamer-template do LES](https://github.com/les-prp-uespi/beamer-template) (licença MIT, em
  `slides/LICENSE-template-LES`).
