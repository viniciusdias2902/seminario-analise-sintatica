"""Parte 5: análise LR simples (SLR)."""
import re


def fm(s):
    """Fórmula compacta -> marcação: letras em itálico, id em negrito, ponto LR em vermelho, _x subscrito."""
    def rep(m):
        t = m.group(0)
        if t == "id":
            return "<b>id</b>"
        if t == "•":
            return "<verm>•</verm>"
        if t[0] == "_":
            return "<sub>" + (t[1:] if t[1:].isdigit() else f"<i>{t[1:]}</i>") + "</sub>"
        return f"<i>{t}</i>"
    return re.sub(r"id|_\w+|[A-Za-zα-ω]′?|•", rep, s)


def T(s):
    """Texto corrido; os trechos entre chaves são fórmulas (ver fm)."""
    return re.sub(r"\{([^{}]*)\}", lambda m: fm(m.group(1)), s)


def nk(s):
    """Item que não é do núcleo (acrescentado pelo CLOSURE): cinza."""
    return "<cinza>" + fm(s) + "</cinza>"


def estado(q, x, y, w, itens, tam, passo=0, borda="acento", lh=1.1, etq=None):
    """Estado LR: caixa com um item por linha. Devolve a altura."""
    h = len(itens) * tam / 0.6 * 1.15 * lh + 20
    q.caixa(x, y, w, h, [{"t": s, "depois": 0} for s in itens], borda=borda, tam=tam, alinh="e", vert="m",
            margem=(10, 6, 4, 6), raio=5, esp=1.3, espl=lh, depois=0, passo=passo)
    if etq is not None:
        q.texto(x, y - 31, 80, f"<i>I</i><sub>{etq}</sub>", tam=13.5, cor="acento", h=23, vert="m", passo=passo)
    return h


def monta(d):
    d.abertura(5, "Análise LR simples: SLR", [
        "As funções CLOSURE e GOTO", "O autômato LR(0)", "O algoritmo de análise LR",
        "Construção da tabela SLR", "Limites do SLR"])

    # ------------------------------------------------------------------ CLOSURE e GOTO
    q = d.quadro("As funções CLOSURE e GOTO")
    X, Y = 90, 287
    q.rot(X, 237, 440, "Gramática estendida", tam=17.5)
    q.texto(X, 275, 440, T("Acrescenta-se {E′ → E}. Reduzir por ela significa aceitar."), tam=15)
    lc = 34
    q.gram(X, 365, [("E′", "<i>E</i>")], tam=17.5, cor="verm", lcab=lc, alt=38)
    q.gram(X, 403, [("E", T("{E} + {T} | {T}")), ("T", T("{T} ∗ {F} | {F}")), ("F", T("( {E} ) | {id}"))],
           tam=17.5, lcab=lc, alt=38)
    q.rot(X, 548, 440, "Regra do CLOSURE", tam=17.5)
    q.texto(X, 590, 440, T("Se {A → α • Bβ} está no conjunto, acrescente {B → • γ} para cada produção de {B}. "
                           "Repita até não entrar mais nada."), tam=15)

    def rotulo(x, t, passo=0):
        q.texto(x, Y - 4, 300, t, tam=15, cor="acento", b=True, passo=passo, h=28, vert="m")

    verm = lambda s: "<verm>" + fm(s) + "</verm>"
    rotulo(X + 500, T("CLOSURE: estado {I_0}"))
    h1 = estado(q, X + 500, Y + 35, 241, [fm("E′ → • E")] + [verm(s) for s in (
        "E → • E + T", "E → • T", "T → • T ∗ F", "T → • F", "F → • ( E )", "F → • id")], 15.5, lh=1.2)
    rotulo(X + 835, T("Estado {I_1}"), passo=1)
    h2 = estado(q, X + 835, Y + 35, 241, [fm("E′ → E •"), fm("E → E • ") + "<verm><b>+</b></verm>" + fm(" T")],
                15.5, lh=1.2, passo=1)
    rotulo(X + 1175, T("GOTO({I_1}, +) = {I_6}"), passo=1)
    estado(q, X + 1175, Y + 35, 241, [fm("E → E + • T")] + [nk(s) for s in (
        "T → • T ∗ F", "T → • F", "F → • ( E )", "F → • id")], 15.5, lh=1.2, passo=1, borda="verde")
    ym = Y + 35 + h2 / 2
    q.seta(X + 835 + 241 + 4, ym, X + 1175 - 4, ym, passo=1)
    q.texto(X + 1076, ym - 36, 99, "<b>+</b>", tam=17.5, cor="verm", alinh="c", h=30, vert="m", passo=1)
    yb = Y + 35 + h1 + 18
    hc = q.texto(X + 500, yb, 910, T("<b>CLOSURE:</b> em vermelho, os itens acrescentados ao núcleo {E′ → • E}."), tam=15)
    q.texto(X + 500, yb + hc + 12, 910, [
        T("<b>GOTO({I}, {X}):</b> nos itens de {I} com o ponto antes de {X}, passe o ponto para depois de {X} e "
          "aplique CLOSURE (em cinza). É a transição do autômato ao ler {X}."),
        {"t": T("Autômato inteiro: comece em {I_0} e calcule GOTO para cada estado e símbolo, até não surgir "
                "estado novo."), "cor": "cinza"}], tam=15, passo=1)

    # ------------------------------------------------------------------ autômato LR(0)
    q = d.quadro("O autômato LR(0) da gramática de expressões")
    X, Y = 90, 262
    W, TAM = 201, 13
    fecho = ["E → • E + T", "E → • T", "T → • T ∗ F", "T → • F", "F → • ( E )", "F → • id"]
    defs = {  # nome: (x cm, y cm, itens, passo)
        0: (0, 0, [fm("E′ → • E")] + [nk(s) for s in fecho], 0),
        4: (0, -2.8, [fm("F → ( • E )")] + [nk(s) for s in fecho], 1),
        1: (3.5, 0, [fm("E′ → E •"), fm("E → E • + T")], 1),
        2: (3.5, -1.25, [fm("E → T •"), fm("T → T • ∗ F")], 1),
        3: (3.5, -2.5, [fm("T → F •")], 1),
        5: (3.5, -3.45, [fm("F → id •")], 1),
        6: (7.3, 0, [fm("E → E + • T")] + [nk(s) for s in fecho[2:]], 2),
        7: (7.3, -2.15, [fm("T → T ∗ • F")] + [nk(s) for s in fecho[4:]], 2),
        8: (7.3, -3.75, [fm("E → E • + T"), fm("F → ( E • )")], 2),
        9: (11.9, -.42, [fm("E → E + T •"), fm("T → T • ∗ F")], 3),
        10: (11.9, -2.43, [fm("T → T ∗ F •")], 3),
        11: (11.9, -3.89, [fm("F → ( E ) •")], 3),
    }
    B = {}  # nome: (x, y, w, h) em px
    for n, (cx, cy, itens, p) in defs.items():
        x, y = X + 100 * cx, Y - 100 * cy
        B[n] = (x, y, W, estado(q, x, y, W, itens, TAM, passo=p, etq=n))

    def leste(n, dy=0):
        x, y, w, h = B[n]
        return x + w, y + h / 2 + dy

    def oeste(n):
        x, y, w, h = B[n]
        return x, y + h / 2

    def aresta(a, b, t, passo, pos=.5, dx=0):
        q.seta(a[0], a[1], b[0], b[1], esp=1.1, passo=passo)
        mx, my = a[0] + (b[0] - a[0]) * pos + dx, a[1] + (b[1] - a[1]) * pos
        q.caixa(mx - 15, my - 12, 30, 24, t, borda=None, fundo="branco", tam=13.5, cor="acento", b=True,
                margem=0, raio=0, passo=passo)

    aresta((B[0][0] + W, oeste(1)[1]), oeste(1), "<i>E</i>", 1)
    aresta(leste(0, 0), oeste(2), "<i>T</i>", 1)
    aresta(leste(0, 55), oeste(3), "<i>F</i>", 1)
    aresta(leste(0, 95), oeste(5), "id", 1)
    x0, y0, w0, h0 = B[0]
    aresta((x0 + w0 / 2 + 40, y0 + h0), (x0 + w0 / 2 + 40, B[4][1]), "(", 1, dx=24)
    aresta(leste(1), (B[6][0], leste(1)[1]), "+", 2)
    aresta(leste(2), oeste(7), "∗", 2)
    aresta((B[4][0] + W, oeste(8)[1]), oeste(8), "<i>E</i>", 2)
    aresta(leste(6), (B[9][0], leste(6)[1]), "<i>T</i>", 3)
    aresta(leste(7), (B[10][0], leste(7)[1]), "<i>F</i>", 3)
    aresta(leste(8), (B[11][0], leste(8)[1]), ")", 3)
    aresta((B[9][0], B[9][1] + B[9][3]), (B[7][0] + W, B[7][1]), "∗", 3)

    def solto(cx, cy, t, passo):
        q.texto(X + 100 * cx, Y - 100 * cy, 330, T(t), tam=11.5, cor="cinza", passo=passo, h=22, vert="m")

    solto(9.45, -.12, "{F}: {I_3}   (: {I_4}   <b>id</b>: {I_5}", 3)
    solto(9.45, -3.0, "(: {I_4}   <b>id</b>: {I_5}", 3)
    solto(9.45, -4.45, "+: {I_6}", 3)
    solto(2.2, -4.45, "{T}: {I_2}   {F}: {I_3}   (: {I_4}   <b>id</b>: {I_5}", 2)
    q.texto(X + 220, Y + 482, 500, "Em cinza: itens acrescentados pelo CLOSURE. Texto solto ao lado de um estado: "
            "transições para estados já desenhados.", tam=11.5, cor="cinza")

    # ------------------------------------------------------------------ uso do autômato
    q = d.quadro("Uso do autômato LR(0) na análise")
    X, Y = 95, 313
    q.texto(X, 238, 1400, "A pilha guarda <b>estados</b>, não símbolos. O estado do topo resume tudo o que está "
            "abaixo dele.", tam=17.5)

    def pil(cx, titulo, celulas, simbolos, desc, passo):
        x = X + 100 * cx
        q.texto(x, Y - 24, 420, titulo, tam=15, cor="acento", b=True, h=28, vert="m", passo=passo)
        for i, (t, c) in enumerate(celulas):
            q.caixa(x + i * 72, Y + 28, 72, 62, t, borda=c, cor=c, tam=17.5, raio=0, esp=1.4, margem=2, passo=passo)
        for i, t in enumerate(simbolos):
            q.texto(x + i * 72, Y + 102, 72, t, tam=15, cor="cinza", alinh="c", h=26, vert="m", passo=passo)
        q.texto(x, Y + 146, 380, desc, tam=15, passo=passo)

    pil(0, T("Antes: <i>handle</i> {T ∗ F} no topo"),
        [("0", "acento"), ("2", "verm"), ("7", "verm"), ("10", "verm")], ["$", "<i>T</i>", "∗", "<i>F</i>"],
        T("O estado 10 contém {T → T ∗ F •}: hora de reduzir."), 0)
    q.seta(X + 340, Y + 59, X + 460, Y + 59, passo=1)
    pil(4.9, "1. Desempilha 3 estados", [("0", "acento")], ["$"],
        T("Um estado para cada símbolo do corpo {T ∗ F}. O estado 0 fica exposto."), 1)
    q.seta(X + 630, Y + 59, X + 950, Y + 59, passo=2)
    pil(9.8, T("2. Empilha GOTO(0, {T}) = 2"), [("0", "acento"), ("2", "verde")], ["$", "<i>T</i>"],
        T("A transição de {I_0} com {T} leva a {I_2}. A redução terminou."), 2)
    yn = Y + 262
    q.nota(X, yn, 670, [
        {"t": "<i>Shift</i>", "b": True, "cor": "laranja", "tam": 17.5},
        T("Se o estado do topo tem transição com o próximo <i>token</i> {a}, empilha o estado de destino e avança "
          "a entrada.")], fundo="flaranja", h=170)
    q.nota(X + 740, yn, 670, [
        {"t": "<i>Reduce</i>", "b": True, "cor": "acento", "tam": 17.5},
        T("Se o estado do topo tem um item completo {A → β •}: desempilha |{β}| estados e empilha GOTO(estado "
          "exposto, {A}).")], h=170)
    q.texto(90, yn + 190, 1420, T("E quando o estado permite as duas coisas, como {I_2}? É aí que entra o "
                                  "<i>lookahead</i>: a tabela SLR."), tam=15, cor="cinza")

    # ------------------------------------------------------------------ estrutura do analisador
    q = d.quadro("Estrutura do analisador LR")
    X, Y = 90, 304
    q.texto(X, Y - 42, 220, "entrada", tam=15, cor="cinza", alinh="d", h=28, vert="m")
    q.tabela(X + 230, Y - 55, [66] * 6, [[T("{a_1}"), "⋯", T("{a_i}"), "⋯", T("{a_n}"), "$"]], tam=15, alt=55,
             cab=0, grade="tudo")
    q.texto(X, Y + 62, 95, "pilha", tam=15, cor="cinza", alinh="c", h=28, vert="m")
    q.tabela(X, Y + 95, [95], [[T("{s_m}")], [T("{s}") + "<sub><i>m</i>−1</sub>"], ["⋯"], [T("{s_0}")]], tam=15,
             alt=55, cab=0, grade="tudo")
    q.texto(X, Y + 320, 95, "estados", tam=12, cor="cinza", alinh="c", h=22, vert="m")
    px, py, pw, ph = X + 255, Y + 99, 281, 102
    q.caixa(px, py, pw, ph, "<b>Programa de análise LR</b>", borda="acento", fundo="acento", cor="branco", tam=17.5)
    q.caixa(X + 247, Y + 295, 145, 80, "ACTION", tam=17.5)
    q.caixa(X + 397, Y + 295, 145, 80, "GOTO", tam=17.5)
    q.seta(X + 395, py - 3, X + 395, Y + 4)
    q.seta(px - 3, Y + 150, X + 100, Y + 123)
    q.seta(X + 320, py + ph + 3, X + 320, Y + 292)
    q.seta(X + 470, py + ph + 3, X + 470, Y + 292)
    q.seta(px + pw + 3, Y + 150, px + pw + 93, Y + 150)
    q.texto(px + pw + 3, Y + 116, 90, "saída", tam=15, cor="cinza", alinh="c", h=28, vert="m")
    q.texto(X, Y + 410, 590, "Todos os analisadores LR (SLR, LALR, LR canônico) usam este mesmo programa. "
            "Só as tabelas mudam.", tam=15, cor="cinza")
    q.linha(X + 660, Y - 60, X + 660, Y + 500, cor="claro", esp=1.4)
    xr = X + 700
    q.texto(xr, Y - 58, 710, T("<b><acento><tam=17.5>ACTION[{s}, {a}]</tam></acento></b>   {s}: estado do topo   "
                               "{a}: <i>token</i> atual"), tam=15)

    def caso(dy, nome, t, fundo):
        q.nota(xr, Y + dy, 710, f"<b><tam=17.5>{nome}</tam></b>   {t}", fundo=fundo, margem=12)

    caso(5, T("<i>shift</i> {j}"), T("Empilha o estado {j} e avança a entrada."), "flaranja")
    caso(85, T("<i>reduce</i> {A → β}"), T("Desempilha |{β}| estados; com o estado {t} que ficou no topo, empilha "
                                           "GOTO[{t}, {A}]."), "fcinza")
    caso(205, "<i>accept</i>", "A análise terminou com sucesso.", "fverde")
    caso(285, "erro", "Célula vazia: erro de sintaxe.", "fverm")
    q.rot(xr, Y + 372, 710, T("GOTO[{s}, {A}]"), tam=17.5)
    q.texto(xr, Y + 414, 710, T("O estado para onde ir depois de reduzir para o não-terminal {A}. São as transições "
                                "do autômato com não-terminais."), tam=15)

    # ------------------------------------------------------------------ construção da tabela SLR
    q = d.quadro("Construção da tabela SLR")
    X, Y = 90, 312

    def regra(dy, nome, t, fundo, passo):
        q.nota(X, Y + dy, 680, [{"t": nome, "b": True, "tam": 17.5}, t], fundo=fundo, margem=10, passo=passo)

    regra(-60, "1. <i>Shift</i>", T("Se {A → α • aβ} está em {I_i} e GOTO({I_i}, {a}) = {I_j}, com {a} terminal: "
                                    "ACTION[{i}, {a}] = <i>shift</i> {j}."), "flaranja", 0)
    regra(75, "2. <i>Reduce</i>", T("Se {A → α •} está em {I_i}: ACTION[{i}, {a}] = <i>reduce</i> {A → α} para todo "
                                    "{a} em <b>FOLLOW({A})</b>."), "fcinza", 1)
    regra(210, "3. <i>Accept</i>", T("Se {S′ → S •} está em {I_i}: ACTION[{i}, $] = <i>accept</i>."), "fverde", 2)
    regra(310, "4. GOTO", T("Se GOTO({I_i}, {A}) = {I_j}, com {A} não-terminal: GOTO[{i}, {A}] = {j}."), "fcinza", 3)
    q.texto(X, Y + 468, 680, "Célula com duas ações: a gramática não é SLR(1).", tam=15, cor="verm", passo=3)

    q.linha(X + 710, Y - 70, X + 710, Y + 500, cor="claro", esp=1.4)
    xr = X + 750
    q.rot(xr, Y - 60, 650, "Exemplo: a linha do estado 2", tam=17.5)
    estado(q, xr, Y + 30, 246, [fm("E → T •"), fm("T → T • ∗ F")], 17.5, lh=1.2, etq=2)
    q.texto(xr + 285, Y + 8, 380, T("<b>Item completo</b> {E → T •}:<br>FOLLOW({E}) = &#123;+, ), $&#125;<br>"
                                    "reduz por {E → T} (produção 2) nessas três colunas."), tam=15)
    q.texto(xr, Y + 160, 650, T("<b>Ponto antes de ∗</b> em {T → T • ∗ F}, e GOTO({I_2}, ∗) = {I_7}: <i>shift</i> 7 "
                                "na coluna ∗."), tam=15)
    az, lj = {"fundo": "fazul"}, {"fundo": "flaranja"}
    q.tabela(xr, Y + 258, [120] + [68] * 6, [
        ["<b>Estado</b>", "<b>id</b>", "+", "∗", "(", ")", "$"],
        ["<b>2</b>", "", {"t": "r2", **az}, {"t": "s7", **lj}, "", {"t": "r2", **az}, {"t": "r2", **az}]],
        tam=15, alt=40, grade="tudo")
    q.texto(xr, Y + 372, 650, T("É assim que o SLR responde à dúvida da Parte 4: com {T} no topo, reduz para {E} só se "
                                "o próximo <i>token</i> puder vir depois de um {E}; se for ∗, transfere."),
            tam=15, cor="cinza")

    # ------------------------------------------------------------------ a tabela SLR
    q = d.quadro("A tabela SLR da gramática de expressões")

    def cel(v):
        if not v:
            return ""
        if v == "acc":
            return {"t": v, "fundo": "fverde"}
        if v[0] == "s":
            return {"t": v, "fundo": "flaranja"}
        if v[0] == "r":
            return {"t": v, "fundo": "fazul"}
        return v

    dados = [
        "0 s5 . . s4 . . 1 2 3", "1 . s6 . . . acc . . .", "2 . r2 s7 . r2 r2 . . .", "3 . r4 r4 . r4 r4 . . .",
        "4 s5 . . s4 . . 8 2 3", "5 . r6 r6 . r6 r6 . . .", "6 s5 . . s4 . . . 9 3", "7 s5 . . s4 . . . . 10",
        "8 . s6 . . s11 . . . .", "9 . r1 s7 . r1 r1 . . .", "10 . r3 r3 . r3 r3 . . .", "11 . r5 r5 . r5 r5 . . ."]
    linhas = [["", {"t": "<b>ACTION</b>", "junta": 6}, "", "", "", "", "", {"t": "<b>GOTO</b>", "junta": 3}, "", ""],
              ["<b>Estado</b>", "<b>id</b>", "+", "∗", "(", ")", "$", "<i>E</i>", "<i>T</i>", "<i>F</i>"]]
    for l in dados:
        c = l.split()
        linhas.append([f"<b>{c[0]}</b>"] + [cel("" if v == "." else v) for v in c[1:]])
    q.tabela(150, 250, [130] + [72] * 6 + [66] * 3, linhas, tam=15, alt=36, cab=2, grade="tudo")

    xr = 1084
    q.rot(xr, 250, 420, "Produções numeradas", tam=17.5)
    prods = ["E → E + T", "E → T", "T → T ∗ F", "T → F", "F → ( E )", "F → id"]
    q.texto(xr, 292, 420, [f"({i + 1})   " + fm(p) for i, p in enumerate(prods)], tam=17.5, depois=5)
    q.rot(xr, 562, 420, "Como ler", tam=17.5)
    for i, (ch, fundo, t) in enumerate([("s5", "flaranja", "<i>shift</i> e empilha o estado 5"),
                                        ("r2", "fazul", "reduz pela produção 2"), ("acc", "fverde", "aceita")]):
        y = 606 + i * 50
        q.caixa(xr, y, 56, 38, ch, borda=None, fundo=fundo, tam=15, raio=0, margem=2)
        q.texto(xr + 70, y, 350, t, tam=15, h=38, vert="m")
    q.texto(xr, 756, 420, "vazio   erro de sintaxe", tam=15, h=38, vert="m")

    # ------------------------------------------------------------------ exemplo de análise
    q = d.quadro("Exemplo: análise de id ∗ id + id")
    sh = lambda n: f"<laranja><i>shift</i> {n}</laranja>"
    rd = lambda p: "<acento>reduz por " + re.sub(r"</?verm>", "", fm(p)) + "</acento>"
    mov = [("0", "", "id ∗ id + id $", sh(5), 0), ("0 5", "id", "∗ id + id $", rd("F → id"), 0),
           ("0 3", "F", "∗ id + id $", rd("T → F"), 0), ("0 2", "T", "∗ id + id $", sh(7), 1),
           ("0 2 7", "T ∗", "id + id $", sh(5), 1), ("0 2 7 5", "T ∗ id", "+ id $", rd("F → id"), 1),
           ("0 2 7 10", "T ∗ F", "+ id $", rd("T → T ∗ F"), 1), ("0 2", "T", "+ id $", rd("E → T"), 2),
           ("0 1", "E", "+ id $", sh(6), 2), ("0 1 6", "E +", "id $", sh(5), 3),
           ("0 1 6 5", "E + id", "$", rd("F → id"), 3), ("0 1 6 3", "E + F", "$", rd("T → F"), 3),
           ("0 1 6 9", "E + T", "$", rd("E → E + T"), 3), ("0 1", "E", "$", "<verde><b>aceita</b></verde>", 4)]
    linhas = [["", "<b>Pilha</b>", "<b>Símbolos</b>", "<b>Entrada</b>", "<b>Ação</b>"]]
    for i, (p, s, e, a, _) in enumerate(mov):
        linhas.append([{"t": str(i + 1), "cor": "cinza"}, p, fm(s), fm(e), a])
    larg = [50, 140, 150, 230, 270]
    q.tabela(90, 255, larg, linhas, tam=15, alt=35, cab=1, grade=None, fundocab=None,
             passos=[0] + [m[4] for m in mov], alinhs=["d", "e", "e", "d", "e"])
    q.linha(90, 291, 90 + sum(larg), 291, cor="cinza", esp=1.2)

    xr = 1041
    q.rot(xr, 255, 469, "Como cada linha é decidida", tam=17.5)
    q.texto(xr, 298, 469, [
        T("<b>Linha 1:</b> ACTION[0, {id}] = s5."),
        T("<b>Linha 2:</b> ACTION[5, ∗] = r6. Sai o estado 5; fica o 0; GOTO[0, {F}] = 3."),
        T("<b>Linha 4:</b> ACTION[2, ∗] = s7: transfere."),
        T("<b>Linha 8:</b> ACTION[2, +] = r2: mesmo estado 2, outro <i>token</i>, outra ação."),
        {"t": T("<b>Linha 13:</b> saem 3 estados (6, 9 e antes o 1); GOTO[0, {E}] = 1."), "depois": 22},
        {"t": "A coluna Símbolos é só para acompanhar: o analisador real guarda apenas os estados.", "cor": "cinza"}],
        tam=15, depois=11)

    # ------------------------------------------------------------------ não é SLR(1)
    q = d.quadro("Gramática que não é SLR(1)")
    X, Y = 90, 293
    q.rot(X, 233, 420, "Gramática de atribuições", tam=17.5)
    q.texto(X, 271, 400, T("atribuições com ponteiros: {L} é lado esquerdo, {R} é lado direito"), tam=15)
    q.gram(X, 365, [("S", T("{L} = {R} | {R}")), ("L", T("∗ {R} | {id}")), ("R", T("{L}"))], tam=17.5, alt=38)
    q.texto(X, 500, 400, "<b>Não é ambígua.</b>", tam=15)
    ex, ey = X + 490, Y + 10
    he = estado(q, ex, ey, 256, [fm("S → L • = R"), fm("R → L •")], 17.5, lh=1.2, etq=2)
    cx = X + 930
    q.cartao(cx, Y - 55, 480, "Regra 1", ["ponto antes de =:", "ACTION[2, =] = <i>shift</i> 6"], borda="laranja",
             cortitulo="laranja", tam=15, tamtitulo=15, h=135, margem=14)
    q.cartao(cx, Y + 115, 480, "Regra 2", [T("{R → L •} e = está em FOLLOW({R}):"), T("ACTION[2, =] = reduz {R → L}")],
             borda="acento", tam=15, tamtitulo=15, h=135, margem=14)
    q.seta(ex + 256 + 3, ey + he / 2 - 20, cx - 5, Y + 10)
    q.seta(ex + 256 + 3, ey + he / 2 + 20, cx - 5, Y + 180)
    q.caixa(ex, Y + 190, 400, 90, T("<verm><b>Conflito <i>shift/reduce</i></b></verm> na célula ACTION[2, =]."),
            borda="verm", fundo="fverm", tam=15, alinh="e", margem=12, raio=5, esp=1.3)
    q.nota(X, Y + 315, 1420, [
        {"t": "Origem do conflito", "b": True, "cor": "acento", "tam": 17.5},
        T("FOLLOW({R}) contém = porque existe {S ⇒ L = R ⇒ ∗R = R}. Mas, no estado 2, a pilha tem só {L}: reduzir "
          "daria a forma {R} = ⋯, que nunca aparece em uma derivação. FOLLOW junta todos os contextos de {R} em um "
          "conjunto só; o estado 2 precisava saber que, <b>neste</b> contexto, depois de {R} só pode vir $. Guardar "
          "esse contexto dentro do estado é a ideia do LR(1), na Parte 6.")])

    # ------------------------------------------------------------------ prefixos viáveis
    q = d.quadro("Prefixos viáveis")
    X, Y = 90, 352
    q.texto(X, 262, 1400, "<b><acento>Prefixo viável</acento></b>   Um prefixo de uma forma sentencial à direita que "
            "pode aparecer na pilha: ele nunca passa do fim do <i>handle</i>.", tam=17.5)
    q.texto(X, Y + 2, 1400, T("Exemplo: {E} ⇒<sup>∗</sup> {F ∗ id ⇒ (E) ∗ id}. Na forma sentencial {(E) ∗ id}, o "
                              "<i>handle</i> é {(E)}."), tam=15, cor="cinza")
    q.tabela(X + 40, Y + 115, [90] * 5, [["(", "<i>E</i>", ")", "∗", "<b>id</b>"]], tam=21.5, alt=70, cab=0,
             grade="tudo")
    q.poli([(X + 40, Y + 105), (X + 40, Y + 95), (X + 310, Y + 95), (X + 310, Y + 105)], cor="verm", esp=1.7)
    q.texto(X + 40, Y + 62, 270, "<b><i>handle</i></b>", tam=15, cor="verm", alinh="c", h=28, vert="m")
    q.texto(X + 40, Y + 198, 400, "pilha cresce para a direita", tam=15, cor="cinza", h=28, vert="m")
    for i, (p, t, c) in enumerate([("(", "viável", "verde"), ("(E", "viável", "verde"),
                                   ("(E)", "viável: o <i>handle</i> está completo no topo", "verde"),
                                   ("(E) ∗", "não é viável: passou do fim do <i>handle</i>", "verm")]):
        y = Y + 75 + 45 * i - 17
        q.texto(X + 600, y, 180, fm(p), tam=17.5, h=34, vert="m")
        q.texto(X + 800, y, 600, t, tam=15, cor=c, b=True, h=34, vert="m")
    q.nota(X, Y + 285, 1400, [
        {"t": "Teorema", "b": True, "cor": "acento", "tam": 17.5},
        "O autômato LR(0) reconhece exatamente os prefixos viáveis. O estado alcançado depois de ler um prefixo "
        "viável contém os <b>itens válidos</b> para ele: se algum tem o ponto no fim, pode ser hora de reduzir; "
        "senão, <i>shift</i>."])
