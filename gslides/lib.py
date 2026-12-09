"""Gerador dos slides nativos (.pptx para importar no Google Slides).

Tudo aqui vira objeto nativo e editável: caixas de texto, formas, linhas, tabelas.
Unidades: geometria em px sobre um palco de 1600 x 900 (o slide 16:9); fontes em pt.
No Beamer, 1 cm do TikZ = 100 px e a margem esquerda do texto fica em x = 90.

Cada "quadro" corresponde a um frame do Beamer. Elementos têm `passo` (primeiro clique em
que aparecem) e `ate` (último clique em que ficam; None = até o fim). O quadro vira um slide
por clique, como as páginas do PDF.
"""
import html as _html
import re

from PIL import ImageFont
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.oxml.ns import qn
from pptx.util import Emu, Pt
from lxml import etree

PX = 7620  # EMU por px (12192000 / 1600)
FONTE = "Arial"
MONO = "Courier New"
RODAPE = "Seminário de Compiladores · Análise sintática"

# Quem apresenta cada parte (aparece na abertura da parte).
APRESENTA = {
    1: "João Marcello Machado Braz",
    2: "Maria Rita Lustosa da Silva Nascimento",
    3: "Olímpio de Carvalho Andrade",
    4: "Pedro Gabryel Araújo do Nascimento",
    5: "Francisco Tiago Freitas Lima",
    6: "Vinícius Magalhães Dias",
    7: "Wellyson dos Santos Silva",
}

COR = {
    "tinta": "000000", "cinza": "595959", "claro": "E0E0E0", "dim": "F2F2F2", "borda": "9F9F9F",
    "acento": "0031A9", "verm": "A60000", "verde": "006800", "laranja": "884900", "azul": "005E8B",
    "roxo": "531AB6", "branco": "FFFFFF",
    # fundos claros de realce
    "fazul": "E6ECF8", "fverm": "FBEAEA", "fverde": "E6F2E6", "fcinza": "EFEFEF",
    "flaranja": "F3E9DD", "froxo": "ECE4F7",
}
# realce de código (faces do Modus Operandi)
CODIGO = {"k": "531AB6", "t": "005F5F", "f": "721045", "v": "005E8B", "n": "0000B0",
          "s": "3548CF", "c": "595959", "p": "A0132F", "e": "A60000"}

_ALINH = {"e": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "d": PP_ALIGN.RIGHT}
_VERT = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}


def rgb(c):
    return RGBColor.from_string(COR.get(c, c).upper())


def E(px):
    return Emu(int(round(px * PX)))


# --------------------------------------------------------------------------- texto rico
_TAG = re.compile(r"<(/?)([a-zA-Z]+)(?:=([^>]*))?>")


def analisa(s, base, codigo=False):
    """Marcação -> lista de (texto, estilo). Tags: <i> <b> <u> <sub> <sup> <m> (mono), <br>,
    <tam=14>, cores (<verm> <verde> <laranja> <azul> <roxo> <cinza> <acento> <branco>).
    Em blocos de código: <k> <t> <f> <v> <n> <s> <c> <p> <e>. Use &lt; &gt; &amp; para literais."""
    runs, pilha, pos = [], [dict(base)], 0

    def texto(t):
        if t:
            runs.append((_html.unescape(t), dict(pilha[-1])))

    for m in _TAG.finditer(s):
        texto(s[pos:m.start()])
        pos = m.end()
        fecha, nome, val = m.group(1), m.group(2), m.group(3)
        if nome == "br":
            runs.append(("\n", dict(pilha[-1])))
            continue
        if fecha:
            if len(pilha) > 1:
                pilha.pop()
            continue
        e = dict(pilha[-1])
        if codigo and nome in CODIGO:
            e["cor"] = CODIGO[nome]
            if nome == "c":
                e["i"] = True
            if nome == "e":
                e["b"] = True
        elif nome in ("i", "b", "u"):
            e[nome] = True
        elif nome == "sub":
            e["base"] = -1
        elif nome == "sup":
            e["base"] = 1
        elif nome == "m":
            e["mono"] = True
        elif nome == "tam":
            e["tam"] = float(val)
        elif nome in COR:
            e["cor"] = nome
        else:
            raise ValueError(f"tag desconhecida <{nome}> em: {s!r}")
        pilha.append(e)
    texto(s[pos:])
    return runs


_DIR = "/usr/share/fonts/truetype/liberation/"
_fontes = {}


def _fonte(mono, b, i):
    k = (bool(mono), bool(b), bool(i))
    if k not in _fontes:
        nome = ("LiberationMono-" if mono else "LiberationSans-") + \
            {(0, 0): "Regular", (1, 0): "Bold", (0, 1): "Italic", (1, 1): "BoldItalic"}[(int(k[1]), int(k[2]))]
        _fontes[k] = ImageFont.truetype(_DIR + nome + ".ttf", 200)
    return _fontes[k]


def _larg(t, e):
    tam = e["tam"] * (0.65 if e.get("base") else 1)
    return _fonte(e.get("mono"), e.get("b"), e.get("i")).getlength(t) / 200 * tam / 0.6  # px


def mede(runs, w=None, esp=1.0):
    """(largura, altura) em px de um parágrafo, quebrando por palavras na largura w."""
    linhas, larg, maxl, pend = 1, 0.0, 0.0, 0.0
    tam = max([e["tam"] for _, e in runs] or [18])
    for t, e in runs:
        if t == "\n":
            maxl = max(maxl, larg); linhas += 1; larg = 0; pend = 0
            continue
        for ped in re.split(r"( +)", t):
            if not ped:
                continue
            l = _larg(ped, e)
            if ped.isspace():
                pend = l
                continue
            if w is not None and larg > 0 and larg + pend + l > w:
                maxl = max(maxl, larg); linhas += 1; larg = l
            else:
                larg += pend + l
            pend = 0
    maxl = max(maxl, larg)
    return maxl, linhas * tam / 0.6 * 1.15 * esp


def _poe_runs(p, runs):
    for t, e in runs:
        if t == "\n":
            p.add_line_break()
            continue
        r = p.add_run()
        r.text = t
        f = r.font
        f.name = MONO if e.get("mono") else FONTE
        f.size = Pt(e["tam"])
        f.bold = bool(e.get("b"))
        f.italic = bool(e.get("i"))
        if e.get("u"):
            f.underline = True
        f.color.rgb = rgb(e.get("cor", "tinta"))
        if e.get("base"):
            r._r.get_or_add_rPr().set("baseline", "-25000" if e["base"] < 0 else "30000")


def _marcador(p, marc, cor, recuo):
    pPr = p._p.get_or_add_pPr()
    pPr.set("marL", str(int(recuo * PX)))
    pPr.set("indent", str(-int(recuo * PX)))
    clr = etree.SubElement(pPr, qn("a:buClr"))
    etree.SubElement(clr, qn("a:srgbClr")).set("val", COR.get(cor, cor))
    if marc == "1.":
        etree.SubElement(pPr, qn("a:buFont")).set("typeface", FONTE)
        etree.SubElement(pPr, qn("a:buAutoNum")).set("type", "arabicPeriod")
    else:
        etree.SubElement(pPr, qn("a:buFont")).set("typeface", FONTE)
        etree.SubElement(pPr, qn("a:buChar")).set("char", marc)


def _norm(pars, tam, cor, alinh, extra=None):
    """Normaliza parágrafos: str | dict | lista deles -> lista de dicts com runs."""
    if isinstance(pars, (str, dict)):
        pars = [pars]
    out = []
    for p in pars:
        d = {"t": p} if isinstance(p, str) else dict(p)
        d.setdefault("tam", tam); d.setdefault("cor", cor); d.setdefault("alinh", alinh)
        base = {"tam": d["tam"], "cor": d["cor"]}
        for k in ("b", "i", "mono"):
            if d.get(k):
                base[k] = True
        if extra:
            base.update(extra)
        d["runs"] = analisa(d["t"], base, codigo=d.get("codigo", False))
        out.append(d)
    return out


def altura_texto(pars, w, tam=17, esp=1.1, depois=6, **estilo):
    """Altura em px que os parágrafos ocupam na largura w."""
    pars = _norm(pars, tam, "tinta", "e", estilo)
    h = 0
    for i, d in enumerate(pars):
        rec = d.get("recuo", 26) if d.get("marc") else 0
        h += mede(d["runs"], w - rec, d.get("esp", esp))[1]
        if i < len(pars) - 1:
            h += d.get("depois", depois)
    return h


def largura_texto(s, tam=17, **estilo):
    return mede(analisa(s, {"tam": tam, **estilo}))[0]


def _preenche(tf, pars, esp, depois, vert="t", margem=0):
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    m = margem if isinstance(margem, (tuple, list)) else (margem,) * 4
    tf.margin_left, tf.margin_top, tf.margin_right, tf.margin_bottom = (E(v) for v in m)
    tf.vertical_anchor = _VERT[vert]
    for i, d in enumerate(pars):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = _ALINH[d["alinh"]]
        p.line_spacing = d.get("esp", esp)
        p.space_before = Pt(0)
        p.space_after = Pt(d.get("depois", depois) * 0.6 if i < len(pars) - 1 else 0)
        if d.get("marc"):
            _marcador(p, d["marc"], d.get("cormarc", "acento"), d.get("recuo", 26))
        _poe_runs(p, d["runs"])
        if not d["runs"]:
            p.font.size = Pt(d["tam"])


def _traco(line, cor, esp, tracejado=False):
    if cor is None:
        line.fill.background()
        return
    line.color.rgb = rgb(cor)
    line.width = Pt(esp * 0.6)
    if tracejado:
        ln = line._get_or_add_ln()
        etree.SubElement(ln, qn("a:prstDash")).set("val", "dash")


def _pontas(shape, seta):
    if not seta:
        return
    ln = shape.line._get_or_add_ln()
    if seta in ("ini", "ambos"):
        h = etree.SubElement(ln, qn("a:headEnd")); h.set("type", "triangle"); h.set("w", "med"); h.set("len", "med")
    if seta in (True, "fim", "ambos"):
        t = etree.SubElement(ln, qn("a:tailEnd")); t.set("type", "triangle"); t.set("w", "med"); t.set("len", "med")


def _sem_sombra(shape):
    spPr = shape._element.spPr
    if spPr.find(qn("a:effectLst")) is None:
        etree.SubElement(spPr, qn("a:effectLst"))
    st = shape._element.find(qn("p:style"))
    if st is not None:
        shape._element.remove(st)


# --------------------------------------------------------------------------- quadro
class Quadro:
    def __init__(self, deck, titulo, parte, layout):
        self.deck, self.titulo, self.parte, self.layout = deck, titulo, parte, layout
        self.itens = []  # (passo, ate, fn(slide))
        self.notas = None

    def _add(self, passo, ate, fn):
        self.itens.append((passo, ate, fn))

    # ---- texto solto
    def texto(self, x, y, w, pars, tam=17, cor="tinta", alinh="e", passo=0, ate=None,
              esp=1.1, depois=6, h=None, vert="t", **estilo):
        """Caixa de texto nativa. `pars`: marcação, dict ou lista (um item = um parágrafo).
        dict: {"t": marcação, "tam", "cor", "alinh", "b", "i", "mono", "marc": "•" | "1.", "depois"}.
        Devolve a altura ocupada (px)."""
        ps = _norm(pars, tam, cor, alinh, estilo)
        alt = h if h is not None else altura_texto(pars, w, tam, esp, depois, **estilo)

        def fn(s):
            tb = s.shapes.add_textbox(E(x), E(y), E(w), E(alt))
            _preenche(tb.text_frame, ps, esp, depois, vert)
        self._add(passo, ate, fn)
        return alt

    def rot(self, x, y, w, t, passo=0, ate=None, tam=15, cor="acento"):
        """Rótulo de seção (negrito, cor de acento)."""
        return self.texto(x, y, w, t, tam=tam, cor=cor, passo=passo, ate=ate, b=True)

    def lista(self, x, y, w, itens, tam=17, num=False, passo=0, ate=None, depois=8, cor="tinta", passos=None):
        """Lista com marcadores nativos. `passos`: lista com o passo de cada item (opcional)."""
        if passos is None:
            ps = [{"t": i, "marc": "1." if num else "•"} if isinstance(i, str) else {"marc": "1." if num else "•", **i}
                  for i in itens]
            return self.texto(x, y, w, ps, tam=tam, passo=passo, ate=ate, depois=depois, cor=cor)
        yy = y
        for n, (i, p) in enumerate(zip(itens, passos)):
            d = {"t": i, "marc": "•"} if isinstance(i, str) else {"marc": "•", **i}
            if num:
                d["marc"] = None
                d["t"] = f"<acento>{n + 1}.</acento> " + d["t"]
            yy += self.texto(x, yy, w, [d], tam=tam, passo=p, ate=ate, cor=cor) + depois
        return yy - depois - y

    # ---- formas
    def caixa(self, x, y, w, h, pars=None, borda="acento", fundo=None, esp=1.5, raio=6, tam=17,
              cor="tinta", alinh="c", vert="m", margem=10, tracejado=False, passo=0, ate=None,
              forma="ret", espl=1.1, depois=4, **estilo):
        """Retângulo (raio > 0 arredonda) ou elipse (forma="elipse"), com texto opcional dentro."""
        ps = _norm(pars, tam, cor, alinh, estilo) if pars is not None else None

        def fn(s):
            tipo = MSO_SHAPE.OVAL if forma == "elipse" else (MSO_SHAPE.ROUNDED_RECTANGLE if raio else MSO_SHAPE.RECTANGLE)
            sh = s.shapes.add_shape(tipo, E(x), E(y), E(w), E(h))
            if tipo == MSO_SHAPE.ROUNDED_RECTANGLE:
                sh.adjustments[0] = min(0.5, raio / max(1, min(w, h)))
            if fundo:
                sh.fill.solid(); sh.fill.fore_color.rgb = rgb(fundo)
            else:
                sh.fill.background()
            _traco(sh.line, borda, esp, tracejado)
            _sem_sombra(sh)
            if ps is not None:
                _preenche(sh.text_frame, ps, espl, depois, vert, margem)
        self._add(passo, ate, fn)

    def elipse(self, x, y, w, h, pars=None, **kw):
        self.caixa(x, y, w, h, pars, forma="elipse", **kw)

    def cartao(self, x, y, w, titulo, pars, borda="claro", fundo=None, cortitulo="acento", tam=15,
               tamtitulo=17, h=None, margem=16, passo=0, ate=None, esp=1.5):
        """Cartão: caixa com título em negrito e texto. h é a altura mínima (cresce se o texto pedir). Devolve a altura."""
        ps = ([{"t": titulo, "b": True, "cor": cortitulo, "tam": tamtitulo, "depois": 8}] if titulo else [])
        ps += [p if isinstance(p, dict) else {"t": p} for p in ([pars] if isinstance(pars, (str, dict)) else pars)]
        alt = max(h or 0, altura_texto(ps, w - 2 * margem, tam, 1.1, 6) + 2 * margem + 4)
        self.caixa(x, y, w, alt, ps, borda=borda, fundo=fundo, tam=tam, alinh="e", vert="t",
                   margem=margem, passo=passo, ate=ate, depois=6, esp=esp)
        return alt

    def nota(self, x, y, w, pars, tam=15, fundo="fcinza", h=None, margem=14, passo=0, ate=None, cor="tinta"):
        """Bloco cinza claro sem borda (observação). Devolve a altura."""
        alt = max(h or 0, altura_texto(pars, w - 2 * margem, tam, 1.1, 6) + 2 * margem + 4)
        self.caixa(x, y, w, alt, pars, borda=None, fundo=fundo, tam=tam, alinh="e", vert="t",
                   margem=margem, passo=passo, ate=ate, depois=6, cor=cor)
        return alt

    def linha(self, x1, y1, x2, y2, cor="tinta", esp=1.5, seta=False, tracejado=False, passo=0, ate=None):
        """Linha reta nativa. seta: True/"fim", "ini" ou "ambos"."""
        def fn(s):
            c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, E(x1), E(y1), E(x2), E(y2))
            _traco(c.line, cor, esp, tracejado)
            _pontas(c, seta)
            st = c._element.find(qn("p:style"))
            if st is not None:
                c._element.remove(st)
        self._add(passo, ate, fn)

    def seta(self, x1, y1, x2, y2, **kw):
        self.linha(x1, y1, x2, y2, seta=True, **kw)

    def poli(self, pontos, cor="tinta", esp=1.5, fundo=None, fechado=False, seta=False, tracejado=False,
             passo=0, ate=None):
        """Linha quebrada ou polígono (forma livre nativa). pontos: [(x, y), ...]."""
        def fn(s):
            fb = s.shapes.build_freeform(int(pontos[0][0] * PX), int(pontos[0][1] * PX), scale=1.0)
            fb.add_line_segments([(int(a * PX), int(b * PX)) for a, b in pontos[1:]], close=fechado)
            sh = fb.convert_to_shape()
            if fundo and fechado:
                sh.fill.solid(); sh.fill.fore_color.rgb = rgb(fundo)
            else:
                sh.fill.background()
            _traco(sh.line, cor, esp, tracejado)
            _pontas(sh, seta)
            _sem_sombra(sh)
        self._add(passo, ate, fn)

    def imagem(self, caminho, x, y, w=None, h=None, passo=0, ate=None):
        self._add(passo, ate, lambda s: s.shapes.add_picture(caminho, E(x), E(y), E(w) if w else None, E(h) if h else None))

    # ---- gramática, código, tabela, árvore
    def gram(self, x, y, prods, tam=18, passo=0, ate=None, lcab=None, cor="tinta", alt=None, num=False):
        """Gramática alinhada: prods = [(cabeça, corpo), ...]; cabeça "" continua com "|".
        Cada produção é uma linha de texto nativo. Devolve a altura."""
        alt = alt or tam / 0.6 * 1.45
        lcab = lcab or max(largura_texto(c, tam, i=True) for c, _ in prods) + 6
        ls = largura_texto("→", tam) + 16
        for n, (c, corpo) in enumerate(prods):
            yy = y + n * alt
            if c:
                self.texto(x, yy, lcab, f"<i>{c}</i>", tam=tam, alinh="d", passo=passo, ate=ate, cor=cor)
            self.texto(x + lcab, yy, ls, "→" if c else "|", tam=tam, alinh="c", passo=passo, ate=ate, cor=cor)
            self.texto(x + lcab + ls, yy, largura_texto(corpo, tam) + 30, corpo, tam=tam, passo=passo, ate=ate, cor=cor)
        return len(prods) * alt

    def codigo(self, x, y, w, linhas, tam=12, numeros=False, fundo="dim", margem=12, passo=0, ate=None, esp=1.12):
        """Bloco de código (fonte mono, realce com <k> <t> <f> <v> <n> <s> <c> <p> <e>). Devolve a altura."""
        if isinstance(linhas, str):
            linhas = linhas.strip("\n").split("\n")
        ps = []
        for n, l in enumerate(linhas):
            pre = f"<cinza>{n + 1:>2}</cinza>  " if numeros else ""
            ps.append({"t": pre + (l or " "), "codigo": True, "mono": True, "depois": 0, "esp": esp})
        alt = len(linhas) * tam / 0.6 * 1.2 * esp + 2 * margem + 6
        self.caixa(x, y, w, alt, ps, borda=None, fundo=fundo, tam=tam, alinh="e", vert="t",
                   margem=margem, passo=passo, ate=ate, raio=4, depois=0, espl=esp)
        return alt

    def tabela(self, x, y, larguras, linhas, tam=14, alt=30, cab=1, grade="h", alinh="c", passo=0, ate=None,
               passos=None, corcab="tinta", fundocab="fcinza", margem=6, alinhs=None):
        """Tabela nativa. linhas: lista de listas; célula = marcação ou dict
        {"t", "fundo", "cor", "b", "i", "alinh", "passo", "ate", "junta": n colunas}.
        cab: nº de linhas de cabeçalho. grade: "h" (réguas horizontais), "tudo" ou None.
        passos: passo em que cada linha aparece (antes disso a linha fica vazia).
        alinhs: alinhamento por coluna ("e", "c", "d")."""
        nl, nc = len(linhas), len(larguras)
        quadro = self

        def fn(s, k):
            gf = s.shapes.add_table(nl, nc, E(x), E(y), E(sum(larguras)), E(alt * nl))
            tb = gf.table
            tbl = tb._tbl
            sid = tbl.tblPr.find(qn("a:tableStyleId"))
            if sid is not None:
                sid.text = "{2D5ABB26-0587-4C30-8999-92F81FD0307C}"
            tb.first_row = False
            tb.horz_banding = False
            for i, lw in enumerate(larguras):
                tb.columns[i].width = E(lw)
            for j in range(nl):
                tb.rows[j].height = E(alt)
                vis_l = passos is None or passos[j] <= k
                pula = 0
                for i in range(nc):
                    c = tb.cell(j, i)
                    v = linhas[j][i] if i < len(linhas[j]) else ""
                    d = {"t": v} if isinstance(v, str) else dict(v)
                    vis = vis_l and d.get("passo", 0) <= k and (d.get("ate") is None or k <= d["ate"])
                    if d.get("junta", 1) > 1 and not pula:
                        c.merge(tb.cell(j, i + d["junta"] - 1)); pula = d["junta"] - 1
                    elif pula:
                        pula -= 1
                        continue
                    c.margin_left = c.margin_right = E(margem)
                    c.margin_top = c.margin_bottom = E(2)
                    c.vertical_anchor = MSO_ANCHOR.MIDDLE
                    ecab = j < cab
                    fundo = d.get("fundo", fundocab if ecab else None) if vis or ecab else None
                    if fundo:
                        c.fill.solid(); c.fill.fore_color.rgb = rgb(fundo)
                    else:
                        c.fill.background()
                    al = d.get("alinh", (alinhs[i] if alinhs else alinh))
                    base = {"t": d["t"] if vis else "", "tam": d.get("tam", tam), "alinh": al,
                            "cor": d.get("cor", corcab if ecab else "tinta")}
                    for kk in ("b", "i", "mono"):
                        if d.get(kk):
                            base[kk] = True
                    _preenche(c.text_frame, _norm([base], tam, "tinta", al), 1.0, 0, "m",
                              (margem, 2, margem, 2))
                    _bordas(c, grade, j, nl, cab)
        self.itens.append((passo, ate, fn, True))
        # passos internos da tabela também contam como cliques do quadro
        m = max(passos or [0])
        for l in linhas:
            for v in l:
                if isinstance(v, dict):
                    m = max(m, v.get("passo", 0), v.get("ate") or 0)
        self.extra = max(getattr(self, "extra", 0), m)

    def arvore(self, nos, arestas, tam=18, cor="tinta", corlinha="cinza", passo=0, ate=None, larg=70, alt=30):
        """Árvore: nos = {nome: (x, y, marcação[, passo[, cor]])} com (x, y) no centro do rótulo;
        arestas = [(pai, filho[, passo])]. As linhas param perto dos rótulos."""
        for a in arestas:
            p = a[2] if len(a) > 2 else passo
            (x1, y1), (x2, y2) = nos[a[0]][:2], nos[a[1]][:2]
            self.linha(x1, y1 + alt / 2 - 2, x2, y2 - alt / 2 + 2, cor=corlinha, esp=1.2, passo=p, ate=ate)
        for n, v in nos.items():
            p = v[3] if len(v) > 3 else passo
            c = v[4] if len(v) > 4 else cor
            self.texto(v[0] - larg / 2, v[1] - alt / 2, larg, v[2], tam=tam, cor=c, alinh="c", passo=p, ate=ate,
                       h=alt, vert="m")

    def passos(self):
        n = 0
        for it in self.itens:
            n = max(n, it[0], it[1] or 0)
        return max(n, getattr(self, "extra", 0)) + 1


def _bordas(c, grade, j, nl, cab):
    tcPr = c._tc.get_or_add_tcPr()
    lados = {"L": None, "R": None, "T": None, "B": None}
    if grade == "tudo":
        lados = dict.fromkeys(lados, ("C8C8C8", 0.75))
    elif grade == "h":
        lados["B"] = ("595959", 1.0) if j == cab - 1 else ("E0E0E0", 0.75)
    pos = 0
    for lado in ("L", "R", "T", "B"):
        ln = etree.Element(qn(f"a:ln{lado}"))
        if lados[lado]:
            ln.set("w", str(int(lados[lado][1] * 12700)))
            sf = etree.SubElement(ln, qn("a:solidFill"))
            etree.SubElement(sf, qn("a:srgbClr")).set("val", lados[lado][0])
        else:
            ln.set("w", "0")
            etree.SubElement(ln, qn("a:noFill"))
        tcPr.insert(pos, ln)
        pos += 1


# --------------------------------------------------------------------------- deck
class Deck:
    def __init__(self):
        self.prs = Presentation()
        self.prs.slide_width, self.prs.slide_height = E(1600), E(900)
        self.quadros = []
        self.parte = ""
        self._prepara()

    def _prepara(self):
        prs = self.prs
        # Fonte do tema: Arial (o que a turma digitar depois já sai na fonte certa).
        tema = prs.slide_master.part.part_related_by(RT.THEME)
        tema._blob = tema.blob.replace(b"Calibri Light", b"Arial").replace(b"Calibri", b"Arial")
        self.l_titulo, self.l_branco = prs.slide_layouts[5], prs.slide_layouts[6]
        # Mestre e leiautes: reposiciona para 16:9 e tira o que não é usado.
        for ph in list(prs.slide_master.placeholders):
            if ph.placeholder_format.type is not None and ph.placeholder_format.idx in (10, 11, 12):
                ph._element.getparent().remove(ph._element)
        for lay in (self.l_titulo, self.l_branco):
            for ph in list(lay.placeholders):
                if ph.placeholder_format.idx in (10, 11, 12):
                    ph._element.getparent().remove(ph._element)
        for dono in (prs.slide_master, self.l_titulo):
            for ph in dono.placeholders:
                if ph.placeholder_format.idx == 0:
                    ph.left, ph.top, ph.width, ph.height = E(90), E(72), E(1420), E(60)
                elif ph.placeholder_format.idx == 1:
                    ph.left, ph.top, ph.width, ph.height = E(90), E(190), E(1420), E(640)
        # Decoração fixa (régua do título, rodapé, faixa inferior) dentro dos leiautes.
        tmp = prs.slides.add_slide(self.l_branco)

        def deco(lay, com_regua):
            sh = []
            if com_regua:
                r = tmp.shapes.add_shape(MSO_SHAPE.RECTANGLE, E(90), E(140), E(130), E(8))
                r.fill.solid(); r.fill.fore_color.rgb = rgb("acento"); r.line.fill.background(); _sem_sombra(r)
                sh.append(r)
            f = tmp.shapes.add_shape(MSO_SHAPE.RECTANGLE, E(0), E(888), E(1600), E(12))
            f.fill.solid(); f.fill.fore_color.rgb = RGBColor.from_string("C8C8C8"); f.line.fill.background(); _sem_sombra(f)
            a = tmp.shapes.add_shape(MSO_SHAPE.RECTANGLE, E(0), E(888), E(218), E(12))
            a.fill.solid(); a.fill.fore_color.rgb = rgb("acento"); a.line.fill.background(); _sem_sombra(a)
            t = tmp.shapes.add_textbox(E(90), E(840), E(900), E(26))
            _preenche(t.text_frame, _norm(RODAPE, 11, "cinza", "e"), 1.0, 0, "m")
            n = tmp.shapes.add_textbox(E(1310), E(840), E(200), E(26))
            _preenche(n.text_frame, _norm(" ", 11, "cinza", "d"), 1.0, 0, "m")
            p = n.text_frame.paragraphs[0]
            for r_ in list(p._p.findall(qn("a:r"))):
                p._p.remove(r_)
            fld = etree.SubElement(p._p, qn("a:fld"))
            fld.set("id", "{B6F15528-21DE-4FAA-801E-634DDDAF4B2B}"); fld.set("type", "slidenum")
            rpr = etree.SubElement(fld, qn("a:rPr")); rpr.set("lang", "pt-BR"); rpr.set("sz", "1100")
            sf = etree.SubElement(rpr, qn("a:solidFill")); etree.SubElement(sf, qn("a:srgbClr")).set("val", COR["cinza"])
            etree.SubElement(rpr, qn("a:latin")).set("typeface", FONTE)
            etree.SubElement(fld, qn("a:t")).text = "‹nº›"
            sh += [f, a, t, n]
            for s_ in sh:
                lay.shapes._spTree.append(s_._element)

        deco(self.l_titulo, True)
        deco(self.l_branco, False)
        ids = prs.slides._sldIdLst
        prs.part.drop_rel(ids[0].rId)
        ids.remove(ids[0])

    def quadro(self, titulo, parte=None):
        """Novo quadro com título. `parte` (linha acima do título) herda da última abertura."""
        q = Quadro(self, titulo, self.parte if parte is None else parte, self.l_titulo)
        self.quadros.append(q)
        return q

    def livre(self):
        """Quadro sem título (capa, abertura)."""
        q = Quadro(self, None, "", self.l_branco)
        self.quadros.append(q)
        return q

    def abertura(self, n, titulo, topicos, apresenta=None):
        """Abertura de parte. Define também a linha "Parte n · título" dos quadros seguintes."""
        limpo = re.sub(r"<[^>]+>", "", titulo)
        self.parte = f"Parte {n} · {limpo}"
        q = self.livre()
        q.texto(90, 230, 760, f"PARTE {n} DE 7", tam=16, cor="acento", b=True)
        h = q.texto(90, 280, 760, titulo, tam=34, b=True, esp=1.0)
        q.caixa(90, 280 + h + 22, 130, 8, borda=None, fundo="acento", raio=0)
        q.texto(90, 280 + h + 76, 760, "Apresentação", tam=13, cor="cinza")
        q.texto(90, 280 + h + 102, 760, apresenta or APRESENTA.get(n, "A decidir"), tam=17, b=True)
        ps = [{"t": "Nesta parte", "b": True, "cor": "acento", "tam": 16, "depois": 12}] + \
             [{"t": t, "marc": "•", "depois": 9} for t in topicos]
        alt = altura_texto(ps, 530 - 44, 16, 1.1, 9) + 60
        q.caixa(920, 250, 530, alt, ps, borda="claro", tam=16, alinh="e", vert="t", margem=22, depois=9)
        return q

    def salvar(self, caminho):
        prs = self.prs
        for q in self.quadros:
            for k in range(q.passos()):
                s = prs.slides.add_slide(q.layout)
                if q.titulo is not None:
                    tf = s.shapes.title.text_frame
                    _preenche(tf, _norm(q.titulo, 28, "tinta", "e", {"b": True}), 1.0, 0, "m")
                    if q.parte:
                        tb = s.shapes.add_textbox(E(90), E(44), E(1420), E(26))
                        _preenche(tb.text_frame, _norm(q.parte, 13, "acento", "e", {"b": True}), 1.0, 0, "m")
                for it in q.itens:
                    passo, ate, fn = it[0], it[1], it[2]
                    if passo <= k and (ate is None or k <= ate):
                        fn(s, k) if len(it) > 3 else fn(s)
        prs.save(caminho)
        return len(prs.slides)
