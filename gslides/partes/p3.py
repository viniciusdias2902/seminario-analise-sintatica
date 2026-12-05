"""Parte 3: análise sintática descendente."""
import re

from pptx.enum.shapes import MSO_SHAPE

import lib
from lib import E as _E


def M(s):
    """Notação curta -> marcação: id em negrito, maiúsculas em itálico, ' -> ′, * -> ∗, -> -> →, eps -> ε."""
    s = s.replace("->", "→").replace("eps", "ε").replace("*", "∗").replace("'", "′")
    s = re.sub(r"\bid\b", "<b>id</b>", s)
    return re.sub(r"[A-Z]+", lambda m: f"<i>{m.group(0)}</i>", s)


def _corta(a, b, ha, hb):
    """Segmento de a até b parando na borda das caixas (meia largura, meia altura) de cada ponta."""
    dx, dy = b[0] - a[0], b[1] - a[1]

    def t(h):
        return min(h[0] / abs(dx) if dx else 9e9, h[1] / abs(dy) if dy else 9e9)
    ta, tb = t(ha), t(hb)
    return a[0] + dx * ta, a[1] + dy * ta, b[0] - dx * tb, b[1] - dy * tb


def _bola(q, cx, cy, r, t, passo):
    """Círculo cheio com o número de ordem (uma forma só, texto sem quebra)."""
    def fn(s):
        sh = s.shapes.add_shape(MSO_SHAPE.OVAL, _E(cx - r), _E(cy - r), _E(2 * r), _E(2 * r))
        sh.fill.solid(); sh.fill.fore_color.rgb = lib.rgb("acento")
        sh.line.fill.background()
        lib._sem_sombra(sh)
        lib._preenche(sh.text_frame, lib._norm(t, 11, "branco", "c", {"b": True}), 1.0, 0, "m", 0)
        sh.text_frame.word_wrap = False
    q._add(passo, None, fn)


def _codigo(q, x, y, w, linhas, tam=13, margem=12, esp=1.12):
    """Como q.codigo, mas com a altura da caixa medida pela entrelinha real da fonte mono (folga no fim)."""
    ps = [{"t": l or " ", "codigo": True, "mono": True, "depois": 0, "esp": esp} for l in linhas]
    alt = len(linhas) * tam / 0.6 * 1.38 + 2 * margem
    q.caixa(x, y, w, alt, ps, borda=None, fundo="dim", tam=tam, alinh="e", vert="t", margem=margem, raio=4,
            depois=0, espl=esp)
    return alt


def monta(d):
    d.abertura(3, "Análise sintática descendente", [
        "Visão geral da análise descendente", "Descida recursiva e retrocesso",
        "Os conjuntos FIRST e FOLLOW", "Gramáticas LL(1) e a tabela preditiva",
        "Analisador preditivo não recursivo", "Recuperação de erros"])

    # ------------------------------------------------------------------ árvore descendente para id + id * id
    q = d.quadro("Análise sintática descendente")
    X, Y = 90, 279

    def P(x, y):
        return X + 100 * x, Y - 100 * y

    TAM = 17.5
    nos = {}

    def no(nome, x, y, t, passo, ordem=None):
        cx, cy = P(x, y)
        hw = lib.largura_texto(t, TAM) / 2
        nos[nome] = ((cx, cy), (hw + 7, 17))
        q.texto(cx - 35, cy - 16, 70, t, tam=TAM, alinh="c", passo=passo, h=32, vert="m")
        if ordem:
            _bola(q, cx - hw - 4 - 14, cy, 14, str(ordem), passo)

    def liga(a, b, passo):
        q.linha(*_corta(nos[a][0], nos[b][0], nos[a][1], nos[b][1]), cor="cinza", esp=1.2, passo=passo)

    no("E", 4.3, 0, M("E"), 0, 1)
    no("T", 1.9, -.85, M("T"), 1, 2); no("E1", 6.4, -.85, M("E'"), 1, 5)
    no("F", 1.2, -1.7, M("F"), 2, 3); no("T1", 2.6, -1.7, M("T'"), 2, 4)
    no("i1", 1.2, -2.55, M("id"), 3)
    no("v1", 2.6, -2.55, "ε", 4)
    no("p", 4.5, -1.7, "+", 5); no("T2", 6.2, -1.7, M("T"), 5, 6); no("E2", 8.4, -1.7, M("E'"), 5, 11)
    no("F2", 5.4, -2.55, M("F"), 6, 7); no("T3", 7.0, -2.55, M("T'"), 6, 8)
    no("i2", 5.4, -3.4, M("id"), 7)
    no("m", 6.2, -3.4, "∗", 8); no("F3", 7.0, -3.4, M("F"), 8, 9); no("T4", 7.9, -3.4, M("T'"), 8, 10)
    no("i3", 7.0, -4.25, M("id"), 9)
    no("v2", 7.9, -4.25, "ε", 10)
    no("v3", 8.4, -2.55, "ε", 11)
    for a, b, p in [("E", "T", 1), ("E", "E1", 1), ("T", "F", 2), ("T", "T1", 2), ("F", "i1", 3), ("T1", "v1", 4),
                    ("E1", "p", 5), ("E1", "T2", 5), ("E1", "E2", 5), ("T2", "F2", 6), ("T2", "T3", 6),
                    ("F2", "i2", 7), ("T3", "m", 8), ("T3", "F3", 8), ("T3", "T4", 8), ("F3", "i3", 9),
                    ("T4", "v2", 10), ("E2", "v3", 11)]:
        liga(a, b, p)

    usadas = ["começa pela raiz <i>E</i>", M("E -> TE'"), M("T -> FT'"), M("F -> id"), M("T' -> eps"),
              M("E' -> +TE'"), M("T -> FT'"), M("F -> id"), M("T' -> *FT'"), M("F -> id"), M("T' -> eps"),
              M("E' -> eps")]
    for k, t in enumerate(usadas):
        q.texto(*P(0, -4.6), 420, f"<verm>▶</verm>  {t}", tam=17.5, passo=k, ate=k)
    q.texto(*P(0, .2), 300, "entrada: <b>id</b> + <b>id</b> ∗ <b>id</b><br>gramática <i>G</i><sub>2</sub>",
            tam=15, cor="cinza")
    q.texto(*P(0, -3.6), 330, "círculos: ordem em que os<br>nós são expandidos", tam=15, cor="cinza")
    rot = {"b": True, "cor": "acento", "tam": 17.5, "depois": 6}
    q.texto(*P(9.6, .2), 460, [
        {"t": "Como funciona", **rot},
        {"t": "Começa só com a raiz <i>E</i>. A cada passo, expande o não-terminal <b>mais à esquerda</b> com uma "
              "de suas produções.", "depois": 20},
        {"t": "Equivale a", **rot},
        {"t": "uma derivação mais à esquerda da entrada.", "depois": 20},
        {"t": "Escolha da produção", **rot},
        "Qual produção usar em cada nó? O analisador decide olhando o próximo <i>token</i> da entrada "
        "(o <i>lookahead</i>)."], tam=15, esp=1.2)

    # ------------------------------------------------------------------ descida recursiva
    q = d.quadro("Análise de descida recursiva")
    q.rot(90, 185, 700, "Forma geral", tam=17.5)
    h = _codigo(q, 90, 222, 700, [
        "<t>void</t> <f>A</f>() {",
        "  escolha uma produção de <f>A</f>:  <f>A</f> -&gt; X1 X2 ... Xk;",
        "  <k>for</k> (i = 1 até k) {",
        "    <k>if</k> (<f>Xi</f> é um não-terminal)",
        "      chama o procedimento <f>Xi</f>();",
        "    <k>else</k> <k>if</k> (<f>Xi</f> é igual ao token de entrada)",
        "      avança a entrada para o próximo token;",
        "    <k>else</k>",
        "      <c>/* ocorreu um erro */</c>;",
        "  }",
        "}"], tam=13)
    q.texto(90, 222 + h + 18, 700, "A análise começa chamando o procedimento do símbolo inicial.", tam=15, cor="cinza")
    q.texto(830, 185, 680, "<b>Exemplo:</b> " + M("E' -> + T E' | eps"), tam=17.5, cor="acento")
    h = _codigo(q, 830, 222, 680, [
        "<t>void</t> <f>Elinha</f>() {",
        "  <k>if</k> (<v>lookahead</v> == <s>'+'</s>) {  <c>// E' -&gt; + T E'</c>",
        "    <f>casa</f>(<s>'+'</s>);",
        "    <f>T</f>();",
        "    <f>Elinha</f>();",
        "  }",
        "  <c>// senão: E' -&gt; vazio, não faz nada</c>",
        "}",
        "",
        "<t>void</t> <f>casa</f>(<t>int</t> t) {",
        "  <k>if</k> (<v>lookahead</v> == t) <v>lookahead</v> = <f>proximoToken</f>();",
        "  <k>else</k> <f>erro</f>();",
        "}"], tam=13)
    q.texto(830, 222 + h + 18, 680, "A escolha usa só o <i>lookahead</i>: analisador <b>preditivo</b>.",
            tam=15, cor="cinza")

    # ------------------------------------------------------------------ retrocesso
    q = d.quadro("Descida recursiva com retrocesso")
    X, Y = 110, 300

    def P(x, y):
        return X + 100 * x, Y - 100 * y

    q.texto(*P(0, .55), 1300, "<b><acento>Gramática</acento></b> <i>S</i> → <i>c A d</i>  "
            "<i>A</i> → <i>a b</i> | <i>a</i>  <b><acento>Entrada</acento></b> <i>w</i> = <i>cad</i>",
            tam=17.5)

    def painel(x, titulo, legenda):
        q.texto(P(x, 0)[0], P(0, -.35)[1] - 14, 420, titulo, tam=15, cor="acento", b=True)
        q.texto(*P(x, -3.5), 410, legenda, tam=15)

    def arv(x, itens, arestas):
        pos = {}
        for nome, dx, dy, t, cor in itens:
            cx, cy = P(x + dx, -.8 + dy)
            pos[nome] = (cx, cy)
            q.texto(cx - 30, cy - 16, 60, t, tam=17.5, cor=cor, alinh="c", h=32, vert="m")
        for a, b in arestas:
            q.linha(*_corta(pos[a], pos[b], (16, 19), (16, 19)), cor="cinza", esp=1.2)

    def fita(x, pos, cor):
        q.tabela(P(x, 0)[0], P(0, -2.83)[1], [50, 50, 50], [[f"<m>{c}</m>" for c in "cad"]], tam=15, alt=42, cab=0,
                 grade="tudo", margem=2)
        cx = P(x + pos * .5 + .25, 0)[0]
        q.seta(cx, P(0, -2.4)[1], cx, P(0, -2.78)[1], cor=cor, esp=2)

    painel(0, "1. Expande <i>S</i> e casa <i>c</i>", "O ponteiro avança para <i>a</i>. O próximo nó a expandir é <i>A</i>.")
    arv(1.6, [("S", 0, 0, "<i>S</i>", "tinta"), ("c", -.8, -.9, "<i>c</i>", "verde"), ("A", 0, -.9, "<i>A</i>", "tinta"),
              ("d", .8, -.9, "<i>d</i>", "tinta")], [("S", "c"), ("S", "A"), ("S", "d")])
    fita(2.4, 1, "acento")
    q.seta(*P(4.2, -1.7), *P(4.7, -1.7))
    painel(4.85, "2. Tenta <i>A</i> → <i>a b</i>", "<i>a</i> casa, mas <i>b</i> não casa com <i>d</i>. "
           "<verm><b>Falha</b>: desfaz a escolha e volta o ponteiro para <i>a</i>.</verm>")
    arv(6.45, [("S", 0, 0, "<i>S</i>", "tinta"), ("c", -.8, -.9, "<i>c</i>", "verde"), ("A", 0, -.9, "<i>A</i>", "tinta"),
               ("d", .8, -.9, "<i>d</i>", "tinta"), ("a", -.35, -1.8, "<i>a</i>", "verde"),
               ("b", .35, -1.8, "<b><i>b</i></b>", "verm")],
        [("S", "c"), ("S", "A"), ("S", "d"), ("A", "a"), ("A", "b")])
    fita(7.25, 2, "verm")
    q.seta(*P(9.05, -1.7), *P(9.55, -1.7))
    painel(9.7, "3. Tenta <i>A</i> → <i>a</i>", "<i>a</i> casa; depois <i>d</i> casa com <i>d</i>. A entrada acabou: "
           "<verde><b>sucesso</b></verde>.")
    arv(11.3, [("S", 0, 0, "<i>S</i>", "tinta"), ("c", -.8, -.9, "<i>c</i>", "verde"), ("A", 0, -.9, "<i>A</i>", "tinta"),
               ("d", .8, -.9, "<i>d</i>", "verde"), ("a", 0, -1.8, "<i>a</i>", "verde")],
        [("S", "c"), ("S", "A"), ("S", "d"), ("A", "a")])
    fita(12.1, 3, "verde")
    q.texto(90, 780, 1420, "Retrocesso é caro e raramente é necessário para analisar linguagens de programação.",
            tam=15, cor="cinza")

    # ------------------------------------------------------------------ FIRST e FOLLOW
    q = d.quadro("Os conjuntos FIRST e FOLLOW")
    cab = {"tam": 15, "depois": 10}
    h = q.texto(90, 185, 700, [
        {"t": "<b><acento><tam=17.5>FIRST(α)</tam></acento></b> terminais que iniciam as cadeias derivadas de α", **cab},
        "<b>1.</b> Se <i>X</i> é terminal: FIRST(<i>X</i>) = {<i>X</i>}.",
        "<b>2.</b> Se <i>X</i> → <i>Y</i><sub>1</sub><i>Y</i><sub>2</sub> ⋯ <i>Y</i><sub><i>k</i></sub>: entra "
        "FIRST(<i>Y</i><sub>1</sub>) sem ε; se <i>Y</i><sub>1</sub> deriva ε, entra também FIRST(<i>Y</i><sub>2</sub>), "
        "e assim por diante.",
        "<b>3.</b> Se <i>X</i> → ε, ou todos os <i>Y</i><sub><i>i</i></sub> derivam ε: entra ε."], tam=15, depois=8)
    q.texto(90, 185 + h + 45, 700, [
        {"t": "<b><acento><tam=17.5>FOLLOW(<i>A</i>)</tam></acento></b> terminais que aparecem logo à direita de <i>A</i>", **cab},
        "<b>1.</b> $ entra em FOLLOW(<i>S</i>), o símbolo inicial.",
        "<b>2.</b> Se <i>A</i> → α<i>B</i>β: FIRST(β), sem ε, entra em FOLLOW(<i>B</i>).",
        "<b>3.</b> Se <i>A</i> → α<i>B</i>, ou <i>A</i> → α<i>B</i>β com β ⇒<sup>∗</sup> ε: FOLLOW(<i>A</i>) entra em "
        "FOLLOW(<i>B</i>)."], tam=15, depois=8)
    q.texto(871, 185, 630, "<b>Na gramática</b> <i>G</i><sub>2</sub>", tam=17.5, cor="acento")
    q.texto(871, 222, 630, M("E -> TE'  E' -> +TE' | eps  T -> FT'<br>T' -> *FT' | eps  F -> (E) | id"),
            tam=13.5, cor="cinza")

    def nt(s):
        return {"t": M(s), "cor": "acento", "b": True}

    def fo(s):
        return {"t": s, "passo": 1}

    q.tabela(871, 295, [80, 170, 230], [
        ["", "<b>FIRST</b>", "<b>FOLLOW</b>"],
        [nt("E"), "{ (, <b>id</b> }", fo("{ ), $ }")],
        [nt("E'"), "{ +, ε }", fo("{ ), $ }")],
        [nt("T"), "{ (, <b>id</b> }", fo("{ +, ), $ }")],
        [nt("T'"), "{ ∗, ε }", fo("{ +, ), $ }")],
        [nt("F"), "{ (, <b>id</b> }", fo("{ +, ∗, ), $ }")]],
        tam=17.5, alt=48, grade="tudo", alinhs=["c", "e", "e"], margem=14)
    q.texto(871, 603, 630, "FIRST: <i>T</i> copia de <i>F</i>, e <i>E</i> copia de <i>T</i>.", tam=15, cor="cinza")
    q.texto(871, 640, 630, "FOLLOW(<i>T</i>): + de FIRST(<i>E</i>′), mais FOLLOW(<i>E</i>).", tam=15, cor="cinza",
            passo=1)

    # ------------------------------------------------------------------ LL(1)
    q = d.quadro("Gramáticas LL(1)")
    X, Y = 90, 275

    def P(x, y):
        return X + 100 * x, Y - 100 * y

    for x, letra, t in [(.65, "L", "lê a entrada da esquerda para a direita (<i>left to right</i>)"),
                        (5.4, "L", "produz uma derivação mais à esquerda (<i>leftmost</i>)"),
                        (10.15, "1", "olha um símbolo à frente para decidir (<i>lookahead</i>)")]:
        cx, cy = P(x, -.55)
        q.caixa(cx - 62, cy - 62, 124, 124, letra, fundo="acento", cor="branco", tam=36, b=True, margem=0)
        q.texto(cx + 80, cy - 62, 300, t, tam=15, h=124, vert="m")
    q.texto(*P(0, -1.7), 740, [
        {"t": "<b>Condição: para cada par de alternativas</b> <i>A</i> → α | β", "cor": "acento", "tam": 17.5,
         "depois": 12},
        "<b>1.</b> FIRST(α) e FIRST(β) não têm terminal em comum.",
        "<b>2.</b> No máximo uma das duas deriva ε.",
        "<b>3.</b> Se β ⇒<sup>∗</sup> ε, FIRST(α) e FOLLOW(<i>A</i>) não têm terminal em comum (e o mesmo trocando "
        "α e β)."], tam=15, depois=8)
    x, y = P(8.3, -1.7)
    h = q.nota(x, y, 590, [{"t": "Na prática", "b": True, "cor": "acento", "tam": 17.5},
                           "Com um só <i>token</i> de <i>lookahead</i>, sempre existe no máximo uma produção possível."])
    q.nota(x, y + h + 14, 590, [{"t": "Nunca são LL(1)", "b": True, "cor": "verm", "tam": 17.5},
                                "Gramáticas recursivas à esquerda e gramáticas ambíguas. Por isso as transformações "
                                "da Parte 2."], fundo="fverm")
    q.texto(*P(0, -4.35), 740, "Exemplo: em " + M("E' -> +TE' | eps") + ", FIRST(" + M("+TE'") + ") = {+} e "
            "FOLLOW(<i>E</i>′) = {), $} são disjuntos. A gramática <i>G</i><sub>2</sub> é LL(1).", tam=15, cor="cinza")

    # ------------------------------------------------------------------ tabela M
    q = d.quadro("Construção da tabela de análise preditiva")
    h = q.nota(90, 185, 680, "<b><acento>Regra 1</acento></b> Para cada produção <i>A</i> → α e cada terminal "
               "<i>a</i> em FIRST(α): coloque <i>A</i> → α em <i>M</i>[<i>A</i>, <i>a</i>].", h=90)
    q.nota(830, 185, 680, "<b><laranja>Regra 2</laranja></b> Se ε está em FIRST(α): coloque <i>A</i> → α em "
           "<i>M</i>[<i>A</i>, <i>b</i>] para cada <i>b</i> em FOLLOW(<i>A</i>).", fundo="flaranja", h=h, passo=1)

    def rd(s):
        return {"t": M(s), "fundo": "flaranja", "passo": 1}

    LARG = [200, 165, 200, 190, 165, 140, 140]
    CAB = ["<b>Não-terminal</b>", "<b>id</b>", "+", "∗", "(", ")", "$"]
    yt = 185 + h + 28
    q.tabela(200, yt, LARG, [
        ["", {"t": "<b>Símbolo de entrada</b>", "junta": 6}],
        CAB,
        [nt("E"), M("E -> TE'"), "", "", M("E -> TE'"), "", ""],
        [nt("E'"), "", M("E' -> +TE'"), "", "", rd("E' -> eps"), rd("E' -> eps")],
        [nt("T"), M("T -> FT'"), "", "", M("T -> FT'"), "", ""],
        [nt("T'"), "", rd("T' -> eps"), M("T' -> *FT'"), "", rd("T' -> eps"), rd("T' -> eps")],
        [nt("F"), M("F -> id"), "", "", M("F -> (E)"), "", ""]],
        tam=17, alt=50, cab=2, grade="tudo")
    q.texto(90, yt + 350 + 24, 1420, "Células vazias são erros de sintaxe. Em uma gramática LL(1), nenhuma célula "
            "recebe duas produções.", tam=15, cor="cinza")

    # ------------------------------------------------------------------ analisador não recursivo
    q = d.quadro("Analisador preditivo não recursivo")
    X, Y = 150, 305

    def P(x, y):
        return X + 100 * x, Y - 100 * y

    q.tabela(*P(2.6, .55), [62] * 6, [["<b>id</b>", "+", "<b>id</b>", "∗", "<b>id</b>", "$"]], tam=15, alt=55, cab=0,
             grade="tudo", margem=2)
    q.texto(P(2.5, 0)[0] - 150, P(0, .55)[1], 150, "entrada", tam=15, cor="cinza", alinh="d", h=55, vert="m")
    q.tabela(*P(0, -1.0), [80], [[M("T")], [M("E'")], ["$"]], tam=15, alt=55, cab=0, grade="tudo", margem=2)
    q.texto(P(0, 0)[0] - 30, P(0, -.95)[1] - 32, 140, "pilha", tam=15, cor="cinza", alinh="c")
    q.texto(P(-.05, 0)[0] - 60, P(0, -1.0)[1], 60, "topo", tam=12, cor="cinza", alinh="d", h=55, vert="m")
    q.caixa(P(3.85, 0)[0] - 145, P(0, -1.55)[1] - 50, 290, 100, "Programa de análise preditiva", fundo="acento",
            cor="branco", tam=17.5, b=True)
    q.caixa(P(3.85, 0)[0] - 145, P(0, -3.4)[1] - 40, 290, 80, "Tabela de análise <i>M</i>", tam=17.5)
    q.poli([P(3.85, -1.05), P(3.85, -.5), P(2.91, -.5), P(2.91, -.03)], seta=True)
    q.seta(*P(2.4, -1.55), *P(.86, -1.275))
    q.seta(*P(3.85, -2.05), *P(3.85, -3.0))
    q.seta(*P(5.3, -1.55), *P(6.3, -1.55))
    q.texto(P(5.3, 0)[0], P(0, -1.55)[1] - 34, 100, "saída", tam=15, cor="cinza", alinh="c")
    q.texto(*P(0, -4.15), 560, "O programa é sempre o mesmo. O que muda de uma linguagem para outra é só a "
            "tabela <i>M</i>.", tam=15, cor="cinza")

    q.linha(*P(6.7, .6), *P(6.7, -5.0), cor="claro", esp=1.5)
    xn = P(7.0, 0)[0]
    q.texto(xn, P(0, .55)[1], 660, "<b><acento><tam=17.5>A cada passo:</tam></acento></b> <i>X</i> é o topo da pilha, "
            "<i>a</i> é o <i>token</i> atual", tam=15)
    yy = P(0, -.05)[1]
    for titulo, t, fundo in [
            ("<i>X</i> = <i>a</i> (terminal igual à entrada)",
             "Desempilha <i>X</i> e avança a entrada: o terminal “casou”.", "fverde"),
            ("<i>X</i> é não-terminal e <i>M</i>[<i>X</i>, <i>a</i>] = <i>X</i> → <i>Y</i><sub>1</sub> ⋯ "
             "<i>Y</i><sub><i>k</i></sub>",
             "Desempilha <i>X</i> e empilha <i>Y</i><sub><i>k</i></sub>, …, <i>Y</i><sub>1</sub>, deixando "
             "<i>Y</i><sub>1</sub> no topo. Emite a produção.", "fcinza"),
            ("<i>X</i> terminal diferente de <i>a</i>, ou <i>M</i>[<i>X</i>, <i>a</i>] vazia", "Erro de sintaxe.", "fverm"),
            ("<i>X</i> = <i>a</i> = $", "Pilha e entrada acabaram juntas: a cadeia é aceita.", "fcinza")]:
        alt = lib.altura_texto([{"t": titulo, "b": True, "tam": 17.5}, t], 636, 15) + 38
        yy += q.nota(xn, yy, 660, [{"t": titulo, "b": True, "tam": 17.5}, t], fundo=fundo, margem=12, h=alt) + 8

    # ------------------------------------------------------------------ exemplo id + id * id
    q = d.quadro("Exemplo: análise de id + id ∗ id")
    CABT = ["", "<b>Casado</b>", "<b>Pilha</b>", "<b>Entrada</b>", "<b>Ação</b>"]

    def lin(n, casado, pilha, entrada, acao):
        if acao.startswith("casa"):
            acao = "<verde>" + M(acao) + "</verde>"
        elif acao == "aceita":
            acao = "<verde><b>aceita</b></verde>"
        else:
            acao = M(acao)
        return [{"t": str(n), "cor": "cinza"}, M(casado), M(pilha), M(entrada), acao]

    esq = [lin(1, "", "E $", "id + id * id $", "E -> TE'"),
           lin(2, "", "TE' $", "id + id * id $", "T -> FT'"),
           lin(3, "", "FT'E' $", "id + id * id $", "F -> id"),
           lin(4, "", "id T'E' $", "id + id * id $", "casa id"),
           lin(5, "id", "T'E' $", "+ id * id $", "T' -> eps"),
           lin(6, "id", "E' $", "+ id * id $", "E' -> +TE'"),
           lin(7, "id", "+TE' $", "+ id * id $", "casa +"),
           lin(8, "id +", "TE' $", "id * id $", "T -> FT'"),
           lin(9, "id +", "FT'E' $", "id * id $", "F -> id")]
    dire = [lin(10, "id +", "id T'E' $", "id * id $", "casa id"),
            lin(11, "id + id", "T'E' $", "* id $", "T' -> *FT'"),
            lin(12, "id + id", "*FT'E' $", "* id $", "casa *"),
            lin(13, "id + id *", "FT'E' $", "id $", "F -> id"),
            lin(14, "id + id *", "id T'E' $", "id $", "casa id"),
            lin(15, "id + id * id", "T'E' $", "$", "T' -> eps"),
            lin(16, "id + id * id", "E' $", "$", "E' -> eps"),
            lin(17, "id + id * id", "$", "$", "aceita")]
    AL = ["d", "e", "d", "d", "e"]
    L1, L2 = [45, 110, 160, 190, 170], [45, 175, 160, 130, 170]
    x1, x2, yt, alt = 110, 110 + sum(L1) + 45, 190, 44
    q.tabela(x1, yt, L1, [CABT] + esq, tam=15, alt=alt, cab=1, grade=None, fundocab=None, alinhs=AL,
             passos=[0, 0, 0, 0, 0, 1, 1, 1, 2, 2])
    q.tabela(x2, yt, L2, [CABT] + dire, tam=15, alt=alt, cab=1, grade=None, fundocab=None, alinhs=AL,
             passos=[0, 2, 3, 3, 3, 3, 4, 4, 4])
    q._add(4, None, lambda s: None)   # a lib não conta os `passos=` da tabela: registra os 5 cliques do quadro
    q.linha(x1, yt + alt, x1 + sum(L1), yt + alt, cor="cinza", esp=1.5)
    q.linha(x2, yt + alt, x2 + sum(L2), yt + alt, cor="cinza", esp=1.5)
    q.texto(90, yt + 10 * alt + 40, 1420, "O topo da pilha fica à esquerda. Casado seguido da pilha é sempre uma forma "
            "sentencial da derivação mais à esquerda.", tam=15, cor="cinza")

    # ------------------------------------------------------------------ recuperação de erros
    q = d.quadro("Recuperação de erros no analisador preditivo")
    sn = {"t": "<b>sinc</b>", "cor": "azul", "fundo": "fazul"}
    q.tabela(200, 180, LARG, [
        CAB,
        [nt("E"), M("E -> TE'"), "", "", M("E -> TE'"), sn, sn],
        [nt("E'"), "", M("E' -> +TE'"), "", "", M("E' -> eps"), M("E' -> eps")],
        [nt("T"), M("T -> FT'"), sn, "", M("T -> FT'"), sn, sn],
        [nt("T'"), "", M("T' -> eps"), M("T' -> *FT'"), "", M("T' -> eps"), M("T' -> eps")],
        [nt("F"), M("F -> id"), sn, sn, M("F -> (E)"), sn, sn]],
        tam=15, alt=44, cab=1, grade="tudo")
    for x, titulo, t, fundo in [
            (105, "<i>M</i>[<i>A</i>, <i>a</i>] vazia", "Ignora o <i>token</i> <i>a</i> e avança a entrada.", "fcinza"),
            (580, "<i>M</i>[<i>A</i>, <i>a</i>] = <azul>sinc</azul>",
             "Desempilha <i>A</i>: desiste desse não-terminal e segue com o resto.", "fazul"),
            (1055, "Terminal no topo não casa", "Desempilha o terminal, como se ele tivesse sido inserido.", "fcinza")]:
        q.nota(x, 475, 440, [{"t": titulo, "b": True}, t], fundo=fundo, h=140)
    q.texto(90, 650, 1420, "Modo pânico: os <i>tokens</i> de sincronismo de <i>A</i> são os de FOLLOW(<i>A</i>). A "
            "alternativa é a recuperação em nível de frase: preencher as células vazias com rotinas de erro.",
            tam=15, cor="cinza")
