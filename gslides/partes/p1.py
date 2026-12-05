"""Parte 1: introdução e gramáticas livres de contexto."""


def monta(d):
    d.abertura(1, "Introdução e gramáticas livres de contexto", [
        "O papel do analisador sintático", "Erros de sintaxe e recuperação",
        "Componentes de uma gramática", "Derivações e árvores de derivação", "Ambiguidade"])

    # ------------------------------------------------------------------ posição do analisador no compilador
    q = d.quadro("O papel do analisador sintático")
    X, Y = 90, 323          # TikZ (x, y) -> (X + 100x, Y - 100y)

    def P(x, y):
        return X + 100 * x, Y - 100 * y

    def bloco(cx, t, **kw):
        x, y = P(cx, 0)
        q.caixa(x - 110, y - 62.5, 220, 125, t, tam=17.5, b=True, **kw)

    bloco(2.75, "Analisador léxico")
    bloco(7.1, "Analisador sintático", fundo="acento", cor="branco")
    bloco(10.95, "Restante do <i>front-end</i>")
    q.caixa(P(7.1, 0)[0] - 145, P(0, -2.1)[1] - 45, 290, 90, "Tabela de símbolos", tam=17.5)

    def rotulo(xa, xb, y, t, acima=True, h=30):
        q.texto(xa, y - h - 5 if acima else y + 4, xb - xa, t, tam=15, cor="cinza", alinh="c", esp=1.0, depois=0,
                h=h, vert="b" if acima else "t")

    q.seta(X + 5, Y, 254, Y)
    rotulo(X + 5, 254, Y, ["programa", "fonte"], h=58)
    q.seta(476, Y - 22, 686, Y - 22)
    rotulo(476, 686, Y - 22, "<i>token</i>")
    q.seta(686, Y + 22, 476, Y + 22)
    rotulo(476, 686, Y + 22, "pede o próximo", acima=False)
    q.seta(910, Y, 1074, Y)
    rotulo(910, 1074, Y, ["árvore de", "derivação"], h=58)
    q.seta(1296, Y, 1505, Y)
    rotulo(1296, 1505, Y, ["representação", "intermediária"], h=58)
    yt = P(0, -2.1)[1]
    q.poli([(P(2.75, 0)[0], Y + 63), (P(2.75, 0)[0], yt), (P(7.1, 0)[0] - 145, yt)], cor="cinza", esp=1.2)
    q.poli([(P(10.95, 0)[0], Y + 63), (P(10.95, 0)[0], yt), (P(7.1, 0)[0] + 145, yt)], cor="cinza", esp=1.2)
    q.linha(P(7.1, 0)[0], Y + 63, P(7.1, 0)[0], yt - 45, cor="cinza", esp=1.2)

    def painel(q, x, y, w, titulo, pars, depois=6, **kw):
        ps = [{"t": titulo, "b": True, "cor": "acento", "depois": 8}] + list(pars)
        return q.texto(x, y, w, ps, tam=17.5, depois=depois, **kw)

    painel(q, X, P(0, -3.2)[1], 630, "O que ele faz", [
        "Recebe a cadeia de <i>tokens</i> e verifica se ela pode ser gerada pela gramática da linguagem."])
    painel(q, P(7.4, 0)[0], P(0, -3.2)[1], 630, "O que ele entrega", [
        "Uma árvore de derivação (explícita ou não) e mensagens claras para os erros de sintaxe, "
        "sem parar no primeiro."])

    # ------------------------------------------------------------------ três famílias de analisadores
    q = d.quadro("Tipos de analisadores sintáticos")
    X, Y = 111, 263
    familias = [
        ("Universais", "cinza", "CYK e Earley. Aceitam qualquer gramática, mas em tempo cúbico: lentos demais "
                                "para compiladores."),
        ("Descendentes", "verde", "Constroem a árvore da raiz para as folhas. Gramáticas LL. Fáceis de escrever à mão."),
        ("Ascendentes", "laranja", "Constroem a árvore das folhas para a raiz. Gramáticas LR. Em geral, feitos "
                                   "por geradores.")]
    for i, (t, c, txt) in enumerate(familias):
        q.cartao(X + 475 * i, Y, 427, t, txt, cortitulo=c, tam=15, tamtitulo=17.5, h=435, margem=20)
    # tabela triangular (CYK)
    for i in range(4):
        for j in range(i, 4):
            q.caixa(X + 210 - 72 + 36 * i, Y + 234 + 36 * j, 36, 36, borda="cinza", esp=1, raio=0)
    q.texto(X + 110, Y + 385, 200, "tabela <i>n</i> × <i>n</i>", tam=12, cor="cinza", alinh="c")
    # mini-árvores com o sentido da construção
    for ox, c, desce in [(X + 670, "verde", True), (X + 1145, "laranja", False)]:
        oy = Y + 255
        q.arvore({"E": (ox, oy, "<b>E</b>"), "a": (ox - 90, oy + 120, "<b>id</b>"), "b": (ox, oy + 120, "+"),
                  "c": (ox + 90, oy + 120, "<b>id</b>")}, [("E", "a"), ("E", "b"), ("E", "c")], tam=15, alt=34)
        ya, yb = (oy + 5, oy + 125) if desce else (oy + 125, oy + 5)
        q.seta(ox + 150, ya, ox + 150, yb, cor=c, esp=2.7)
    q.texto(90, 752, 1420, "Descendentes e ascendentes só aceitam subclasses de gramáticas, suficientes para a "
            "maioria das linguagens.", tam=15, cor="cinza")

    # ------------------------------------------------------------------ gramáticas G1, G2 e G3
    q = d.quadro("Gramáticas de expressões usadas nos exemplos")
    X, Y = 111, 257
    grams = [
        ("1", "com recursão à esquerda",
         [("E", "<i>E</i> + <i>T</i> | <i>T</i>"), ("T", "<i>T</i> ∗ <i>F</i> | <i>F</i>"),
          ("F", "( <i>E</i> ) | <b>id</b>")],
         "Serve para a análise <b>ascendente</b>. Já codifica precedência e associatividade."),
        ("2", "sem recursão à esquerda",
         [("E", "<i>T</i> <i>E</i>′"), ("E′", "+ <i>T</i> <i>E</i>′ | ε"), ("T", "<i>F</i> <i>T</i>′"),
          ("T′", "∗ <i>F</i> <i>T</i>′ | ε"), ("F", "( <i>E</i> ) | <b>id</b>")],
         "Serve para a análise <b>descendente</b>. Gera a mesma linguagem que <i>G</i><sub>1</sub>."),
        ("3", "ambígua",
         [("E", "<i>E</i> + <i>E</i> | <i>E</i> ∗ <i>E</i>"), ("", "( <i>E</i> ) | <b>id</b>")],
         "Mais curta, porém uma mesma expressão tem <b>mais de uma árvore</b>.")]
    for i, (n, sub, prods, txt) in enumerate(grams):
        x = X + 475 * i
        q.caixa(x, Y, 427, 460, borda="claro")
        q.texto(x + 20, Y + 20, 385, [
            {"t": f"<b>Gramática</b> <i>G</i><sub>{n}</sub>", "cor": "acento", "tam": 17.5, "depois": 3},
            {"t": sub, "cor": "cinza"}], tam=15)
        q.gram(x + 20, Y + 113, prods, tam=17.5, alt=39)
        q.texto(x + 20, Y + 335, 385, txt, tam=15, h=105, vert="b")
    q.texto(90, 762, 1420, "<i>E</i>: expressão · <i>T</i>: termo · <i>F</i>: fator · <b>id</b>: identificador "
            "(um <i>token</i> entregue pelo analisador léxico)", tam=15, cor="cinza")

    # ------------------------------------------------------------------ tipos de erro
    q = d.quadro("Tipos de erro e tratamento de erros")
    X, Y = 90, 259
    erros = [("Léxico", "Nome escrito errado, aspas não fechadas.", "elipseSize"),
             ("Sintático", "Ponto e vírgula fora do lugar, chave a mais ou a menos.", "x = (a + b;"),
             ("Semântico", "Tipos incompatíveis entre operador e operandos.", "return 1; // void"),
             ("Lógico", "Raciocínio errado, que o compilador não detecta.", "if (x = 0)")]
    for i, (t, txt, cod) in enumerate(erros):
        q.cartao(X + 355 * i, Y, 325, t, [txt, {"t": f"<m>{cod}</m>", "cor": "verm"}], tam=15, tamtitulo=17.5,
                 h=275, margem=20)
    painel(q, X, Y + 330, 660, "Metas do tratador de erros", [
        "Informar o erro com clareza e precisão.", "Recuperar-se rápido para achar os próximos erros.",
        "Não atrasar a compilação de programas corretos."], depois=5)
    painel(q, X + 730, Y + 330, 640, "Propriedade do prefixo viável", [
        "Os métodos LL e LR detectam o erro no primeiro <i>token</i> que não pode continuar nenhuma cadeia "
        "válida da linguagem."])

    # ------------------------------------------------------------------ estratégias de recuperação
    q = d.quadro("Estratégias de recuperação de erro")
    X, YT, W = 90, 305, 82          # fita de tokens: topo em YT, base em YT + 62
    fita = [("a", 0), ("=", 0), ("b", 0), ("+", 0), ("*", 1), ("c", 1), (")", 1), (";", 2), ("d", 0), ("=", 0),
            ("1", 0), (";", 0)]
    fundos = {0: None, 1: "fverm", 2: "fverde"}
    q.tabela(X, YT, [W] * 12, [[{"t": t, "mono": True, "fundo": fundos[c]} for t, c in fita]], tam=17.5, alt=62,
             cab=0, grade="tudo")
    for i, (_, c) in enumerate(fita):
        if c == 1:
            q.linha(X + i * W + 15, YT + 52, X + (i + 1) * W - 15, YT + 10, cor="verm", esp=1.4)
    q.texto(X + 4.5 * W - 150, YT - 34, 300, "erro detectado aqui", tam=15, cor="verm", alinh="c", h=30, vert="b")
    q.poli([(X + 4 * W, YT + 74), (X + 4 * W, YT + 84), (X + 7 * W, YT + 84), (X + 7 * W, YT + 74)], cor="verm", esp=1.4)
    q.texto(X + 5.5 * W - 150, YT + 88, 300, "<i>tokens</i> descartados", tam=15, cor="verm", alinh="c")
    q.seta(X + 8.6 * W, YT + 137, X + 7.6 * W, YT + 70, cor="verde", esp=1.4)
    q.texto(X + 8.6 * W + 6, YT + 124, 620, "<i>token</i> de sincronismo: a análise continua daqui", tam=15, cor="verde")
    q.texto(X + 1040, YT + 12, 300, "Modo pânico", tam=17.5, cor="acento", b=True, h=38, vert="m")
    estr = [("Modo pânico", "Descarta <i>tokens</i> até achar um de sincronismo (<m>;</m> ou <m>}</m>).",
             "Simples; nunca entra em <i>loop</i>."),
            ("Nível de frase", "Correção local: troca vírgula por ponto e vírgula ou insere o que falta.",
             "Pode entrar em <i>loop</i>."),
            ("Produções de erro", "A gramática ganha regras que descrevem erros comuns.", "Permite mensagens específicas."),
            ("Correção global", "Menor número de inserções, remoções e trocas.", "Caro demais: interesse teórico.")]
    for i, (t, txt, obs) in enumerate(estr):
        q.cartao(X + 355 * i, YT + 192, 325, t, [txt, {"t": obs, "cor": "cinza"}], tam=15, tamtitulo=17.5,
                 h=275, margem=20)

    # ------------------------------------------------------------------ componentes de uma gramática
    q = d.quadro("Componentes de uma gramática livre de contexto")
    X, Y = 95, 254
    q.caixa(X, Y, 560, 420, borda="claro")
    q.gram(X + 35, Y + 35, [
        ("expr", "<i>expr</i> + <i>termo</i>"), ("expr", "<i>expr</i> − <i>termo</i>"), ("expr", "<i>termo</i>"),
        ("termo", "<i>termo</i> ∗ <i>fator</i>"), ("termo", "<i>termo</i> / <i>fator</i>"), ("termo", "<i>fator</i>"),
        ("fator", "( <i>expr</i> )"), ("fator", "<b>id</b>")], tam=17.5, alt=39)
    comps = [("Terminais", "Os nomes dos <i>tokens</i>:  <b>id</b>   +   −   ∗   /   (   )"),
             ("Não-terminais", "Representam conjuntos de cadeias:  <i>expr</i>, <i>termo</i>, <i>fator</i>"),
             ("Símbolo inicial", "O não-terminal que representa a linguagem inteira:  <i>expr</i>"),
             ("Produções", "Regras <i>cabeça</i> → <i>corpo</i>: cada uma é um jeito de formar a cabeça.")]
    for i, (t, txt) in enumerate(comps):
        y = Y + 10 + 105 * i
        q.texto(X + 690, y, 720, [{"t": f"{i + 1}.  {t}", "b": True, "cor": "acento", "tam": 17.5, "depois": 4}, txt],
                tam=15)
        q.linha(X + 555, y + 20, X + 670, y + 20, cor="cinza", esp=1.1)
    q.texto(90, 712, 1420, "Convenções: <i>a</i>, <i>b</i>, <i>c</i> e <b>id</b> são terminais · <i>A</i>, <i>B</i>, "
            "<i>S</i> são não-terminais · α, β são cadeias de símbolos · <i>A</i> → α<sub>1</sub> | α<sub>2</sub> "
            "junta alternativas.", tam=15, cor="cinza")

    # ------------------------------------------------------------------ derivações
    q = d.quadro("Derivações")
    X, Y = 90, 265
    q.caixa(X, Y, 340, 250, borda="claro")
    q.texto(X + 30, Y + 30, 280, "Gramática", tam=15, cor="cinza")
    q.gram(X + 30, Y + 70, [("E", "<i>E</i> + <i>E</i> | <i>E</i> ∗ <i>E</i>"),
                            ("", "−<i>E</i> | ( <i>E</i> ) | <b>id</b>")], tam=17.5, alt=39)
    nd = "<verm><b><u><i>E</i></u></b></verm>"
    E, ID = "<i>E</i>", "<b>id</b>"
    q.rot(X + 390, Y - 5, 900, "Derivação mais à esquerda", tam=17.5)
    q.texto(X + 390, Y + 40, 1020, f"{nd} ⇒ −{nd} ⇒ −({nd}) ⇒ −({nd} + {E}) ⇒ −({ID} + {nd}) ⇒ −({ID} + {ID})", tam=19.5)
    q.rot(X + 390, Y + 120, 900, "Derivação mais à direita", tam=17.5, passo=1)
    q.texto(X + 390, Y + 165, 1020, f"{nd} ⇒ −{nd} ⇒ −({nd}) ⇒ −({E} + {nd}) ⇒ −({nd} + {ID}) ⇒ −({ID} + {ID})",
            tam=19.5, passo=1)
    q.texto(X + 390, Y + 228, 1020, "Sublinhado: o não-terminal substituído no passo seguinte.", tam=15, cor="cinza",
            passo=1)
    defs = [("α ⇒ β", "Deriva em um passo. ⇒<sup>∗</sup> é em zero ou mais passos; ⇒<sup>+</sup>, em um ou mais."),
            ("Forma sentencial", "Qualquer α com <i>S</i> ⇒<sup>∗</sup> α. Pode conter não-terminais."),
            ("Sentença", "Forma sentencial só com terminais, como<br>−(<b>id</b>\u00a0+\u00a0<b>id</b>)."),
            ("Linguagem <i>L</i>(<i>G</i>)", "O conjunto de todas as sentenças da gramática <i>G</i>.")]
    for i, (t, txt) in enumerate(defs):
        q.nota(X + 355 * i, Y + 305, 325, [{"t": t, "b": True, "tam": 17.5}, txt], tam=15, h=215 if i == 0 else 175)

    # ------------------------------------------------------------------ árvore de derivação, passo a passo
    q = d.quadro("Árvore de derivação")
    X, Y = 90, 309

    def P(x, y):
        return X + 100 * x, Y - 100 * y

    # Nó: vermelho no passo em que nasce, preto depois.
    def no(x, y, t, nasce):
        cx, cy = P(x, y)
        q.texto(cx - 35, cy - 17, 70, t, tam=21.5, cor="verm", alinh="c", passo=nasce, ate=nasce, h=34, vert="m")
        if nasce < 5:
            q.texto(cx - 35, cy - 17, 70, t, tam=21.5, alinh="c", passo=nasce + 1, h=34, vert="m")

    def liga(a, b, passo):
        (x1, y1), (x2, y2) = P(*a), P(*b)
        q.linha(x1, y1 + 19, x2, y2 - 19, cor="cinza", esp=1.2, passo=passo)

    raiz, e1, e2 = (3.4, 0), (3.95, -.95), (3.95, -1.9)
    el, er = (2.85, -2.85), (5.05, -2.85)
    arv = [(raiz, E, 0, None),
           ((2.85, -.95), "−", 1, raiz), (e1, E, 1, raiz),
           ((2.85, -1.9), "(", 2, e1), (e2, E, 2, e1), ((5.05, -1.9), ")", 2, e1),
           (el, E, 3, e2), ((3.95, -2.85), "+", 3, e2), (er, E, 3, e2),
           ((2.85, -3.8), ID, 4, el), ((5.05, -3.8), ID, 5, er)]
    for pos, t, nasce, pai in arv:
        if pai:
            liga(pai, pos, nasce)
        no(pos[0], pos[1], t, nasce)

    q.linha(*P(7.1, .5), *P(7.1, -4.8), cor="claro", esp=1.5)
    q.rot(P(7.6, 0)[0], P(0, .35)[1], 650, f"Derivação mais à esquerda de −({ID} + {ID})", tam=17.5)
    passos = [(E, "símbolo inicial"), (f"⇒ −{E}", f"usa {E} → −{E}"), (f"⇒ −({E})", f"usa {E} → ({E})"),
              (f"⇒ −({E} + {E})", f"usa {E} → {E} + {E}"), (f"⇒ −({ID} + {E})", f"usa {E} → {ID} no {E} da esquerda"),
              (f"⇒ −({ID} + {ID})", f"usa {E} → {ID}")]
    q.tabela(P(7.6, 0)[0], 335, [44, 240, 376],
             [[{"t": "▶", "cor": "verm", "tam": 15, "passo": i, "ate": i}, f, {"t": r, "cor": "cinza", "tam": 15}]
              for i, (f, r) in enumerate(passos)],
             tam=17.5, alt=52, cab=0, grade=None, alinh="e", passos=list(range(6)))
    q.texto(P(7.6, 0)[0], 668, 650, "Em vermelho, os nós criados no passo. As folhas, lidas da esquerda para a "
            "direita, dão a forma sentencial. A derivação mais à direita do quadro anterior chega a esta mesma árvore.",
            tam=15, cor="cinza")

    # ------------------------------------------------------------------ ambiguidade
    q = d.quadro("Ambiguidade")
    X, Y = 43, 308

    def arvore(nos, arestas, passo):
        q.arvore({k: (X + 100 * v[0], Y - 100 * v[1], v[2], passo) + tuple(v[3:]) for k, v in nos.items()},
                 [(a, b, passo) for a, b in arestas], tam=17.5, alt=38)

    arvore({"r": (2.0, 0, E), "a": (.9, -.8, E), "m": (2.0, -.8, "+"), "b": (3.1, -.8, f"<b>{E}</b>", "verde"),
            "a1": (.9, -1.6, ID), "b1": (2.4, -1.6, E), "b2": (3.1, -1.6, "∗"), "b3": (3.8, -1.6, E),
            "b11": (2.4, -2.4, ID), "b31": (3.8, -2.4, ID)},
           [("r", "a"), ("r", "m"), ("r", "b"), ("a", "a1"), ("b", "b1"), ("b", "b2"), ("b", "b3"),
            ("b1", "b11"), ("b3", "b31")], 0)
    arvore({"r": (6.9, 0, E), "a": (5.8, -.8, f"<b>{E}</b>", "verm"), "m": (6.9, -.8, "∗"), "b": (8.0, -.8, E),
            "a1": (5.1, -1.6, E), "a2": (5.8, -1.6, "+"), "a3": (6.5, -1.6, E), "b1": (8.0, -1.6, ID),
            "a11": (5.1, -2.4, ID), "a31": (6.5, -2.4, ID)},
           [("r", "a"), ("r", "m"), ("r", "b"), ("a", "a1"), ("a", "a2"), ("a", "a3"), ("b", "b1"),
            ("a1", "a11"), ("a3", "a31")], 1)
    q.texto(X + 230 - 180, Y + 305, 360, [
        {"t": f"{ID} + ({ID} ∗ {ID})", "depois": 4},
        {"t": "a multiplicação é feita antes", "b": True, "cor": "verde", "tam": 15}], tam=17.5, alinh="c")
    q.texto(X + 660 - 180, Y + 305, 360, [
        {"t": f"({ID} + {ID}) ∗ {ID}", "depois": 4},
        {"t": "a soma é feita antes", "b": True, "cor": "verm", "tam": 15}], tam=17.5, alinh="c", passo=1)
    q.texto(X + 990, Y - 20, 430, [
        {"t": f"<acento><b>Sentença</b></acento>  {ID} + {ID} ∗ {ID}", "depois": 14},
        {"t": "<acento><b>Gramática</b> <i>G</i><sub>3</sub></acento>", "depois": 4},
        {"t": f"{E} → {E} + {E} | {E} ∗ {E} | ( {E} ) | {ID}", "depois": 20},
        {"t": "Uma gramática é <b>ambígua</b> se alguma sentença tem mais de uma árvore de derivação.", "tam": 15,
         "depois": 14},
        {"t": "Saídas: reescrever a gramática (Parte 2) ou usar regras que escolhem uma das árvores (Parte 7).",
         "tam": 15, "cor": "cinza"}], tam=17.5)
