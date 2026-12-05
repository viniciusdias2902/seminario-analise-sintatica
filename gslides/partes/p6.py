"""Parte 6: LR(1) canônico e LALR."""
import lib

PT = "<verm>•</verm>"          # o ponto dos itens LR
FUNDO = {"acento": None, "verde": "fverde", "laranja": "flaranja", "roxo": "froxo", "verm": "fverm"}


def pilha(q, x, y, w, blocos, passo=0):
    """Empilha blocos de texto: ("rot", marcação) | ("t", pars[, kw]) | ("esp", px). Devolve o y final."""
    for b in blocos:
        if b[0] == "esp":
            y += b[1]
        elif b[0] == "rot":
            y += q.rot(x, y, w, b[1], tam=17.5, passo=passo) + 8
        else:
            kw = dict(tam=15, depois=8)
            kw.update(b[2] if len(b) > 2 else {})
            y += q.texto(x, y, w, b[1], passo=passo, **kw)
    return y


def etq(q, x, y, n, passo=0):
    """Nome do estado, acima do canto superior esquerdo da caixa."""
    q.texto(x, y - 25, 90, f"<i>I</i><sub>{n}</sub>", tam=13.5, cor="acento", b=True, passo=passo, h=23, vert="b")


def it(nucleo, resto=()):
    """Linhas de um conjunto de itens: as de fechamento ficam em cinza."""
    return "<br>".join(list(nucleo) + [f"<cinza>{r}</cinza>" for r in resto])


def monta(d):
    d.abertura(6, "LR(1) canônico e LALR", [
        "Do SLR ao LR(1)", "Itens LR(1) e o novo CLOSURE", "O autômato e a tabela LR(1) canônica",
        "Construção LALR", "Construção eficiente e compactação", "Comparação dos três métodos"])

    # ------------------------------------------------------------------ Do SLR ao LR(1)
    q = d.quadro("Do SLR ao LR(1)")
    X, Y = 92, 309
    q.cartao(X, Y - 60, 660, "SLR", [
        f"No estado com <i>A</i> → α {PT}, reduz se o próximo <i>token</i> está em <b>FOLLOW(<i>A</i>)</b>.",
        "FOLLOW(<i>A</i>) é um conjunto só para a gramática inteira: mistura todos os lugares em que <i>A</i> aparece."],
        h=245, tamtitulo=17.5, margem=20)
    q.cartao(X + 740, Y - 60, 660, "LR(1)", [
        f"Cada item carrega o seu próprio <i>lookahead</i>: [<i>A</i> → α {PT}, <i>a</i>]. Reduz só se o próximo "
        "<i>token</i> for <i>a</i>.",
        "Os <i>lookaheads</i> dependem do estado: são um subconjunto de FOLLOW(<i>A</i>)."],
        h=245, tamtitulo=17.5, margem=20, borda="verde", cortitulo="verde")
    q.seta(X + 675, Y + 60, X + 730, Y + 60)
    # diagrama de conjuntos
    cx, cy = X + 255, Y + 335
    q.elipse(cx - 255, cy - 110, 510, 220, borda="acento", fundo="fazul")
    q.elipse(cx + 100 - 130, cy - 62, 260, 124, ["<i>lookaheads</i>", "do item"], borda="verde", fundo="fverde",
             tam=15, cor="verde", b=True, margem=0, depois=0)
    q.texto(cx - 215, cy - 16, 170, "FOLLOW(<i>A</i>)", tam=15, cor="acento", b=True, alinh="c", h=32, vert="m")
    pilha(q, X + 540, Y + 230, 840, [
        ("rot", "Duas formas de usar essa ideia"),
        ("t", ["<b>LR(1) canônico:</b> usa todos os estados distintos. É o método mais poderoso, mas a tabela fica "
               "enorme: milhares de estados para uma linguagem como C.",
               "<b>LALR:</b> funde os estados que só diferem nos <i>lookaheads</i>. Fica com o mesmo número de estados "
               "do SLR (centenas) e resolve quase todos os casos práticos. É o que o Yacc usa."], {"depois": 10})])

    # ------------------------------------------------------------------ Itens LR(1)
    q = d.quadro("Itens LR(1)")
    X, Y = 91, 365
    T = 42
    x0 = X + 60
    nuc = f"<i>A</i> → α {PT} β"
    la = "<verde><b><i>a</i></b></verde>"
    q.texto(x0, Y - 40, 560, f"[ {nuc}, {la} ]", tam=T, h=80, vert="m")
    xa = x0 + lib.largura_texto("[ <i>A</i>", T) - lib.largura_texto("<i>A</i>", T)
    xb = x0 + lib.largura_texto(f"[ {nuc}", T)
    wa = lib.largura_texto(la, T)
    xl = x0 + lib.largura_texto(f"[ {nuc}, {la}", T) - wa / 2          # centro do lookahead
    q.poli([(xa, Y + 44), (xa, Y + 58), (xb, Y + 58), (xb, Y + 44)], cor="cinza", esp=1.2)
    q.texto((xa + xb) / 2 - 170, Y + 66, 340, "núcleo: um item LR(0),<br>como na Parte 4", tam=15, cor="cinza", alinh="c")
    q.linha(xl, Y - 36, xl, Y - 66, cor="verde", esp=1.2)
    q.texto(xl - 180, Y - 102, 360, "<i>lookahead</i>: um terminal ou $", tam=15, cor="verde", alinh="c")
    pilha(q, X + 700, Y - 95, 700, [
        ("rot", "Quando o <i>lookahead</i> importa"),
        ("t", [f"<b>Item completo</b> [<i>A</i> → α {PT}, <i>a</i>]: reduz por <i>A</i> → α somente se o próximo "
               "<i>token</i> for <i>a</i>.",
               f"<b>Item incompleto</b> [<i>A</i> → α {PT} β, <i>a</i>] com β ≠ ε: o <i>lookahead</i> não tem efeito "
               "agora. Ele é só carregado adiante, até o ponto chegar ao fim."], {"depois": 10})])
    q.nota(X, Y + 190, 680, [
        {"t": "Abreviação", "b": True, "cor": "acento", "tam": 17.5},
        "Itens com o mesmo núcleo são escritos juntos:",
        f"[<i>C</i> → {PT} <i>cC</i>, <i>c</i>] e [<i>C</i> → {PT} <i>cC</i>, <i>d</i>]   viram   "
        f"[<i>C</i> → {PT} <i>cC</i>, <i>c</i>/<i>d</i>]"], h=215)
    q.nota(X + 730, Y + 190, 680, [
        {"t": "Significado formal", "b": True, "cor": "acento", "tam": 17.5},
        f"[<i>A</i> → α {PT} β, <i>a</i>] é válido para o prefixo viável δα se existe uma derivação mais à direita "
        "<i>S</i> ⇒<sup>∗</sup> δ<i>Aw</i> ⇒ δαβ<i>w</i> em que <i>a</i> é o primeiro símbolo de <i>w</i> "
        "(ou $, se <i>w</i> é vazia)."], h=215)

    # ------------------------------------------------------------------ CLOSURE para itens LR(1)
    q = d.quadro("CLOSURE para itens LR(1)")
    X, Y = 96, 328
    y = Y - 75
    y += q.rot(X, y, 460, "Gramática estendida", tam=17.5) + 6
    q.tabela(X, y, [50, 50, 200], [
        ["", "<i>S</i>′", "→  <i>S</i>"],
        ["(1)", "<i>S</i>", "→  <i>C C</i>"],
        ["(2)", "<i>C</i>", "→  <i>c C</i>"],
        ["(3)", "<i>C</i>", "→  <i>d</i>"]], tam=17.5, alt=36, cab=0, grade=None, margem=4, alinhs=["e", "d", "e"])
    y += 4 * 36 + 8
    y = pilha(q, X, y, 460, [
        ("esp", 6),
        ("t", "linguagem: <i>c</i><sup>∗</sup> <i>d c</i><sup>∗</sup> <i>d</i>", {"cor": "cinza"}),
        ("esp", 22),
        ("rot", "Nova regra do CLOSURE"),
        ("t", [f"Para cada [<i>A</i> → α {PT} <i>B</i>β, <i>a</i>] no conjunto e cada produção <i>B</i> → γ:",
               f"acrescente [<i>B</i> → {PT} γ, <i>b</i>] para todo terminal <i>b</i> em <b>FIRST(β<i>a</i>)</b>."]),
        ("esp", 16),
        ("t", "O GOTO só avança o ponto e mantém o <i>lookahead</i>.", {"cor": "cinza"})])

    def ps(ty, n, item, desc, passo, cor="tinta"):
        yy = Y - 100 * ty
        q.elipse(X + 540 - 20, yy - 20, 40, 40, str(n), borda=None, fundo="acento", cor="branco", tam=15, b=True,
                 margem=0, passo=passo)
        q.texto(X + 580, yy - 20, 830, item, tam=19.5, cor=cor, h=40, vert="m", passo=passo)
        return yy + 28 + q.texto(X + 580, yy + 28, 830, desc, tam=15, depois=2, passo=passo)

    ps(.55, 1, f"[<i>S</i>′ → {PT} <i>S</i>, $]", [
        "Item inicial. O ponto está antes de <i>S</i>: <i>B</i> = <i>S</i>, β = ε, <i>a</i> = $.",
        "FIRST(β<i>a</i>) = FIRST($) = {$}."], 0)
    ps(-.9, 2, f"[<i>S</i> → {PT} <i>C C</i>, $]", [
        "Entrou pela produção <i>S</i> → <i>CC</i> com <i>lookahead</i> $.",
        "Agora o ponto está antes de <i>C</i>: <i>B</i> = <i>C</i>, β = <i>C</i>, <i>a</i> = $.",
        "FIRST(β<i>a</i>) = FIRST(<i>C</i>$) = {<i>c</i>, <i>d</i>}."], 1, cor="verm")
    yf = ps(-2.75, 3, f"[<i>C</i> → {PT} <i>c C</i>, <i>c</i>/<i>d</i>]     [<i>C</i> → {PT} <i>d</i>, <i>c</i>/<i>d</i>]", [
        "Entraram as duas produções de <i>C</i>, cada uma com os <i>lookaheads</i> <i>c</i> e <i>d</i>.",
        "Nenhum tem o ponto antes de não-terminal: o CLOSURE terminou."], 2, cor="verm")
    q.texto(X + 580, max(yf + 8, Y + 405), 830, "Os quatro itens formam o estado <i>I</i><sub>0</sub> do autômato do "
            "próximo quadro.", tam=15, cor="cinza", passo=2)

    # ------------------------------------------------------------------ O autômato LR(1)
    q = d.quadro("O autômato LR(1) da gramática <i>S</i> → <i>CC</i>")
    X, Y = 92, 312
    R = {}

    def es(n, tx, ty, linhas, nl, passo, cor="acento", w=221):
        x, y, h = X + 100 * tx, Y - 100 * ty, 22 + 29 * nl
        q.caixa(x, y, w, h, linhas, borda=cor, fundo=FUNDO[cor] or "branco", tam=13, alinh="e", raio=4, margem=(12, 4, 6, 4),
                espl=1.15, passo=passo)
        etq(q, x, y, n, passo)
        R[n] = (x, y, w, h)

    def E_(n, dy=0):
        x, y, w, h = R[n]
        return x + w, y + h / 2 + dy

    def W_(n):
        x, y, w, h = R[n]
        return x, y + h / 2

    def aresta(a, b, t, pos, passo):
        q.seta(a[0], a[1], b[0], b[1], esp=1.2, passo=passo)
        mx, my = a[0] + (b[0] - a[0]) * pos, a[1] + (b[1] - a[1]) * pos
        q.caixa(mx - 12, my - 12, 24, 24, f"<i>{t}</i>", borda=None, fundo="branco", tam=13.5, cor="acento", b=True,
                margem=0, raio=0, passo=passo)

    c_d = "<i>c</i>/<i>d</i>"
    es(0, 0, -1.55, it([f"<i>S</i>′ → {PT} <i>S</i>, $"], [f"<i>S</i> → {PT} <i>CC</i>, $",
       f"<i>C</i> → {PT} <i>cC</i>, {c_d}", f"<i>C</i> → {PT} <i>d</i>, {c_d}"]), 4, 0)
    es(1, 3.7, .1, f"<i>S</i>′ → <i>S</i> {PT}, $", 1, 1)
    es(2, 3.7, -.95, it([f"<i>S</i> → <i>C</i> {PT} <i>C</i>, $"],
       [f"<i>C</i> → {PT} <i>cC</i>, $", f"<i>C</i> → {PT} <i>d</i>, $"]), 3, 1)
    es(3, 3.7, -2.65, it([f"<i>C</i> → <i>c</i> {PT} <i>C</i>, {c_d}"],
       [f"<i>C</i> → {PT} <i>cC</i>, {c_d}", f"<i>C</i> → {PT} <i>d</i>, {c_d}"]), 3, 1, "verde")
    es(4, 3.7, -4.48, f"<i>C</i> → <i>d</i> {PT}, {c_d}", 1, 1, "laranja")
    es(5, 7.6, -.2, f"<i>S</i> → <i>CC</i> {PT}, $", 1, 2)
    es(6, 7.6, -1.25, it([f"<i>C</i> → <i>c</i> {PT} <i>C</i>, $"],
       [f"<i>C</i> → {PT} <i>cC</i>, $", f"<i>C</i> → {PT} <i>d</i>, $"]), 3, 2, "verde")
    es(7, 7.6, -2.95, f"<i>C</i> → <i>d</i> {PT}, $", 1, 2, "laranja")
    es(8, 7.6, -4.0, f"<i>C</i> → <i>cC</i> {PT}, {c_d}", 1, 2, "roxo")
    es(9, 11.5, -1.53, f"<i>C</i> → <i>cC</i> {PT}, $", 1, 3, "roxo")

    aresta(E_(0, -50), W_(1), "S", .6, 1)
    aresta(E_(0, -20), W_(2), "C", .6, 1)
    aresta(E_(0, 20), W_(3), "c", .6, 1)
    aresta(E_(0, 50), W_(4), "d", .7, 1)
    aresta(E_(2, -25), W_(5), "C", .5, 2)
    aresta(E_(2), W_(6), "c", .5, 2)
    aresta(E_(2, 25), W_(7), "d", .4, 2)
    aresta(E_(3), W_(8), "C", .5, 2)
    x3 = R[3][0] + R[3][2] / 2 + 70
    aresta((x3, R[3][1] + R[3][3]), (x3, R[4][1]), "d", .5, 2)
    aresta(E_(6), (R[9][0], E_(6)[1]), "C", .5, 3)
    x6 = R[6][0] + R[6][2] / 2
    aresta((x6, R[6][1] + R[6][3]), (x6, R[7][1]), "d", .5, 3)
    q.texto(X + 370, Y + 378, 160, "<i>c</i>: volta para <i>I</i><sub>3</sub>", tam=11.5, cor="cinza", passo=2)
    q.texto(X + 990, Y + 222, 160, "<i>c</i>: volta para <i>I</i><sub>6</sub>", tam=11.5, cor="cinza", passo=3)
    q.texto(X, Y - 55, 330, "<i>S</i>′ → <i>S</i>     <i>S</i> → <i>CC</i><br><i>C</i> → <i>cC</i> | <i>d</i>", tam=15)
    q.texto(X + 1150, Y - 60, 262, "<b>Mesma cor: mesmo núcleo.</b> <i>I</i><sub>3</sub> e <i>I</i><sub>6</sub>, "
            "<i>I</i><sub>4</sub> e <i>I</i><sub>7</sub>, <i>I</i><sub>8</sub> e <i>I</i><sub>9</sub> só diferem nos "
            "<i>lookaheads</i>.", tam=12.5, cor="cinza", passo=3)
    q.texto(X + 1150, Y + 280, 262, [
        "<i>I</i><sub>4</sub> reduz <i>C</i> → <i>d</i> quando ainda falta o segundo <i>C</i> (vem <i>c</i> ou <i>d</i>).",
        "<i>I</i><sub>7</sub> reduz <i>C</i> → <i>d</i> no segundo <i>C</i> (só pode vir $)."],
        tam=12.5, cor="cinza", depois=10, passo=3)

    # ------------------------------------------------------------------ tabelas ACTION / GOTO
    def S(n):
        return {"t": f"s{n}", "fundo": "flaranja"}

    def Rd(n):
        return {"t": f"r{n}", "fundo": "fazul"}

    ACC = {"t": "acc", "fundo": "fverde"}
    CAB = [["", {"t": "ACTION", "b": True, "junta": 3}, "", "", {"t": "GOTO", "b": True, "junta": 2}, ""],
           [{"t": "Estado", "b": True}, "<i>c</i>", "<i>d</i>", "$", "<i>S</i>", "<i>C</i>"]]
    PRODS = "(1) <i>S</i> → <i>CC</i>     (2) <i>C</i> → <i>cC</i>     (3) <i>C</i> → <i>d</i>"
    LARGS = [150, 96, 96, 96, 84, 84]

    def tab(q, y, linhas, alt):
        corpo = [[{"t": str(l[0]), "b": True}] + list(l[1:]) for l in linhas]
        q.tabela(120, y, LARGS, CAB + corpo, tam=15, alt=alt, cab=2, grade="tudo")
        q.texto(90, y + alt * (len(linhas) + 2) + 14, 667, PRODS, tam=15, cor="cinza", alinh="c")

    q = d.quadro("A tabela LR(1) canônica")
    tab(q, 262, [
        [0, S(3), S(4), "", "1", "2"],
        [1, "", "", ACC, "", ""],
        [2, S(6), S(7), "", "", "5"],
        [3, S(3), S(4), "", "", "8"],
        [4, Rd(3), Rd(3), "", "", ""],
        [5, "", "", Rd(1), "", ""],
        [6, S(6), S(7), "", "", "9"],
        [7, "", "", Rd(3), "", ""],
        [8, Rd(2), Rd(2), "", "", ""],
        [9, "", "", Rd(2), "", ""]], 38)
    pilha(q, 814, 272, 690, [
        ("rot", "A única regra que muda em relação ao SLR"),
        ("t", [f"Se [<i>A</i> → α {PT}, <i>a</i>] está em <i>I</i><sub><i>i</i></sub>: ACTION[<i>i</i>, <i>a</i>] = "
               "reduz por <i>A</i> → α.",
               "Reduz <b>somente</b> na coluna do <i>lookahead</i> <i>a</i> do item, e não em todo o FOLLOW(<i>A</i>)."]),
        ("esp", 34),
        ("rot", "Veja os estados 4 e 7"),
        ("t", ["Os dois reduzem por <i>C</i> → <i>d</i> (r3):",
               {"t": "<b>Estado 4:</b> só com <i>c</i> ou <i>d</i>. Com $ é erro.", "depois": 5},
               {"t": "<b>Estado 7:</b> só com $. Com <i>c</i> ou <i>d</i> é erro.", "depois": 16},
               "No SLR, as duas linhas teriam r3 nas três colunas, pois FOLLOW(<i>C</i>) = {<i>c</i>, <i>d</i>, $}."])])

    # ------------------------------------------------------------------ Construção LALR por fusão de estados
    q = d.quadro("Construção LALR por fusão de estados")
    X, Y = 92, 305

    def fusao(ty, na, nb, nc, cor, ta, tb, tc, nl, passo):
        y, h = Y - 100 * ty, 16 + 33 * nl
        for x, w, n, t, esp in [(X, 246, na, ta, 1.5), (X + 310, 246, nb, tb, 1.5), (X + 630, 281, nc, tc, 2.6)]:
            q.caixa(x, y, w, h, t, borda=cor, fundo=FUNDO[cor], esp=esp, tam=14.5, alinh="e", raio=4,
                    margem=(13, 4, 6, 4), espl=1.2, passo=passo)
            etq(q, x, y, n, passo)
        q.texto(X + 246, y + h / 2 - 20, 64, "+", tam=21.5, cor="cinza", b=True, alinh="c", h=40, vert="m", passo=passo)
        q.seta(X + 556, y + h / 2, X + 630, y + h / 2, passo=passo)

    c_d_f = "<i>c</i>/<i>d</i>/$"
    fusao(.3, 4, 7, 47, "laranja", f"<i>C</i> → <i>d</i> {PT}, {c_d}", f"<i>C</i> → <i>d</i> {PT}, $",
          f"<i>C</i> → <i>d</i> {PT}, {c_d_f}", 1, 0)
    fusao(-.85, 3, 6, 36, "verde",
          it([f"<i>C</i> → <i>c</i> {PT} <i>C</i>, {c_d}"], [f"<i>C</i> → {PT} <i>cC</i>, {c_d}", f"<i>C</i> → {PT} <i>d</i>, {c_d}"]),
          it([f"<i>C</i> → <i>c</i> {PT} <i>C</i>, $"], [f"<i>C</i> → {PT} <i>cC</i>, $", f"<i>C</i> → {PT} <i>d</i>, $"]),
          it([f"<i>C</i> → <i>c</i> {PT} <i>C</i>, {c_d_f}"],
             [f"<i>C</i> → {PT} <i>cC</i>, {c_d_f}", f"<i>C</i> → {PT} <i>d</i>, {c_d_f}"]), 3, 1)
    fusao(-2.65, 8, 9, 89, "roxo", f"<i>C</i> → <i>cC</i> {PT}, {c_d}", f"<i>C</i> → <i>cC</i> {PT}, $",
          f"<i>C</i> → <i>cC</i> {PT}, {c_d_f}", 1, 2)
    y = Y - 60
    y += q.rot(X + 960, y, 456, "O procedimento", tam=17.5) + 8
    q.lista(X + 960, y, 456, [
        "Construa os conjuntos de itens LR(1).",
        "Agrupe os que têm o mesmo <b>núcleo</b> (os mesmos itens, ignorando os <i>lookaheads</i>).",
        "Troque cada grupo pela <b>união</b>: os <i>lookaheads</i> se juntam.",
        "Monte ACTION e GOTO como antes."], tam=15, num=True, depois=10)
    q.nota(X, Y + 350, 920, [
        {"t": "Consistência do GOTO", "b": True, "cor": "acento", "tam": 17.5},
        "O GOTO depende só do núcleo: <i>I</i><sub>3</sub> e <i>I</i><sub>6</sub> iam para <i>I</i><sub>8</sub> e "
        "<i>I</i><sub>9</sub> com <i>C</i>; agora <i>I</i><sub>36</sub> vai para <i>I</i><sub>89</sub>."], h=150)
    q.texto(X + 960, Y + 350, 456, "De 10 estados para 7: o mesmo número de estados do SLR para esta gramática.",
            tam=15, cor="cinza")

    # ------------------------------------------------------------------ Tabela LALR
    q = d.quadro("Tabela LALR")
    tab(q, 280, [
        [0, S(36), S(47), "", "1", "2"],
        [1, "", "", ACC, "", ""],
        [2, S(36), S(47), "", "", "5"],
        [36, S(36), S(47), "", "", "89"],
        [47, Rd(3), Rd(3), Rd(3), "", ""],
        [5, "", "", Rd(1), "", ""],
        [89, Rd(2), Rd(2), Rd(2), "", ""]], 41)
    pilha(q, 814, 280, 690, [
        ("rot", "Entradas corretas"),
        ("t", "Para cadeias da linguagem, como <i>cdcd</i>, o LALR e o LR(1) canônico fazem a mesma sequência de ações."),
        ("esp", 34),
        ("rot", "Entradas com erro: <i>ccd</i> $"),
        ("t", ["<b>LR(1) canônico:</b> empilha 0 3 3 4 e, ao ver $, acusa o erro na hora (estado 4 não tem ação para $).",
               "<b>LALR:</b> empilha 0 36 36 47 e, ao ver $, ainda reduz <i>C</i> → <i>d</i> e depois <i>C</i> → <i>cC</i> "
               "duas vezes, até chegar a 0 2, que não tem ação para $.",
               {"t": "O LALR pode reduzir a mais antes de acusar o erro, mas nunca transfere um <i>token</i> além dele.",
                "cor": "cinza"}], {"depois": 12})])

    # ------------------------------------------------------------------ Conflitos reduce/reduce
    q = d.quadro("Conflitos <i>reduce/reduce</i> na fusão LALR")
    X, Y = 92, 339
    y = Y - 80
    y += q.rot(X, y, 420, "LR(1), mas não LALR", tam=17.5) + 6
    q.tabela(X, y, [44, 300], [
        ["<i>S</i>′", "→  <i>S</i>"],
        ["<i>S</i>", "→  <i>a A d</i>  |  <i>b B d</i>"],
        ["", "→  <i>a B e</i>  |  <i>b A e</i>"],
        ["<i>A</i>", "→  <i>c</i>"],
        ["<i>B</i>", "→  <i>c</i>"]], tam=17.5, alt=37, cab=0, grade=None, margem=4, alinhs=["d", "e"])
    y += 5 * 37 + 10
    q.texto(X, y, 420, "linguagem: <i>acd</i>, <i>ace</i>, <i>bcd</i>, <i>bce</i>", tam=15, cor="cinza")

    def est(tx, ty, w, linhas, rotulo, cor="acento", esp=1.5):
        x, yy = X + 100 * tx, Y - 100 * ty
        q.caixa(x, yy, w, 90, linhas, borda=cor, fundo=FUNDO[cor], esp=esp, tam=16.5, alinh="e", raio=4,
                margem=(14, 4, 6, 4), espl=1.2)
        q.texto(x, yy - 32, 340, rotulo, tam=15, cor=cor, b=True, h=28, vert="b")
        return x, yy

    xa, ya = est(5.0, .55, 256, f"<i>A</i> → <i>c</i> {PT}, <i>d</i><br><i>B</i> → <i>c</i> {PT}, <i>e</i>",
                 "depois de ler <i>ac</i>")
    xb, yb = est(5.0, -1.25, 256, f"<i>A</i> → <i>c</i> {PT}, <i>e</i><br><i>B</i> → <i>c</i> {PT}, <i>d</i>",
                 "depois de ler <i>bc</i>")
    xc, yc = est(10.0, -.35, 286, f"<i>A</i> → <i>c</i> {PT}, <i>d</i>/<i>e</i><br><i>B</i> → <i>c</i> {PT}, <i>d</i>/<i>e</i>",
                 "união (mesmo núcleo)", cor="verm", esp=2.6)
    q.seta(xa + 256, ya + 45, xc - 3, yc + 45)
    q.seta(xb + 256, yb + 45, xc - 3, yc + 45)
    q.texto(xb, yb + 106, 390, "Sem conflito: cada estado sabe por qual produção reduzir.", tam=15)
    q.texto(xc, yc + 106, 400, [
        "Com <i>d</i>: reduzir por <i>A</i> → <i>c</i> ou por <i>B</i> → <i>c</i>? Com <i>e</i>: a mesma dúvida.",
        "<b>Conflito <i>reduce/reduce</i>.</b>"], tam=15, cor="verm", depois=2)
    q.nota(X, Y + 335, 1370, [
        {"t": "O que a fusão pode e não pode causar", "b": True, "cor": "acento", "tam": 17.5},
        "<b>Nunca</b> cria conflito <i>shift/reduce</i>: o <i>shift</i> depende só do núcleo, então o conflito já "
        "existiria antes da fusão.  <b>Pode</b> criar conflito <i>reduce/reduce</i>, como aqui. Na prática é raro."])

    # ------------------------------------------------------------------ Construção eficiente e compactação
    q = d.quadro("Construção eficiente e compactação das tabelas")
    pilha(q, 90, 278, 660, [
        ("rot", "Construção eficiente da tabela LALR"),
        ("t", [{"t": "Não é preciso gerar os milhares de estados LR(1) para depois fundir.", "depois": 14},
               "<b>1.</b> Construa os estados LR(0) e guarde só os <b>itens de núcleo</b>.",
               "<b>2.</b> Descubra, para cada item de núcleo, quais <i>lookaheads</i> nascem ali (<b>espontâneos</b>) "
               "e para quais itens ele repassa os seus (<b>propagação</b>).",
               "<b>3.</b> Comece com $ no item inicial e os espontâneos.",
               "<b>4.</b> Repita passadas, propagando, até nada mudar."], {"depois": 10}),
        ("esp", 26),
        ("t", f"<b>Na gramática de atribuições:</b> em <i>I</i><sub>2</sub>, <i>R</i> → <i>L</i> {PT} fica só com $. "
              "Com = a ação é <i>shift</i>: o conflito do SLR (Parte 5) desaparece.", {"cor": "verde"})])
    pilha(q, 843, 278, 660, [
        ("rot", "Compactação das tabelas"),
        ("t", [{"t": "Uma linguagem real gera centenas de estados e uma ACTION com dezenas de milhares de células, "
                     "quase todas vazias ou repetidas.", "depois": 14},
               "<b>1. Linhas iguais.</b> Estados com a mesma linha de ACTION apontam para uma única cópia.",
               "<b>2. Listas de pares.</b> Cada linha vira uma lista (símbolo, ação), com um caso padrão no fim.",
               "<b>3. Redução padrão.</b> As células de erro de uma linha com reduções viram a redução mais comum; "
               "o erro ainda é detectado antes do próximo <i>shift</i>."], {"depois": 10}),
        ("esp", 26),
        ("t", "A GOTO é compactada por coluna, em listas de pares (estado atual, próximo estado).", {"cor": "cinza"})])

    # ------------------------------------------------------------------ Comparação entre SLR, LALR e LR(1)
    q = d.quadro("Comparação entre SLR, LALR e LR(1)")

    def r(t):
        return {"t": t, "b": True, "cor": "acento", "alinh": "e"}

    q.tabela(90, 190, [329, 363, 363, 363], [
        ["", {"t": "SLR", "b": True}, {"t": "LALR", "b": True}, {"t": "LR(1) canônico", "b": True}],
        [r("Itens"), "LR(0)", "LR(1), núcleos fundidos", "LR(1)"],
        [r("Quando reduz <i>A</i> → α"), "próximo <i>token</i> em FOLLOW(<i>A</i>)",
         "próximo <i>token</i> nos <i>lookaheads</i> unidos", "próximo <i>token</i> no <i>lookahead</i> do item"],
        [r("Estados (para C)"), "centenas", "centenas (igual ao SLR)", "milhares"],
        [r("Gramáticas aceitas"), "menos", "quase todas as de uso prático", "todas as LR(1)"],
        [r("Erros"), "reduções extras antes de acusar", "reduções extras antes de acusar",
         "acusa na primeira oportunidade"]], tam=16.5, alt=70, cab=1, grade="tudo", margem=14)
    cx, cy = 402, 732
    q.elipse(cx - 310, cy - 62, 620, 124, borda="acento", fundo="fazul")
    q.elipse(cx - 50 - 215, cy - 45, 430, 90, borda="laranja", fundo="flaranja")
    q.elipse(cx - 105 - 100, cy - 28, 200, 56, "SLR", borda="verde", fundo="fverde", tam=15, cor="verde", b=True, margem=0)
    q.texto(cx + 75 - 50, cy - 15, 100, "LALR", tam=15, cor="laranja", b=True, alinh="c", h=30, vert="m")
    q.texto(cx + 235 - 50, cy - 15, 100, "LR(1)", tam=15, cor="acento", b=True, alinh="c", h=30, vert="m")
    q.texto(cx + 360, cy - 50, 640, "Cada classe de gramáticas contém a anterior. Em todos os três, o programa de "
            "análise é o mesmo: só a tabela muda.", tam=15, cor="cinza", h=100, vert="m")
