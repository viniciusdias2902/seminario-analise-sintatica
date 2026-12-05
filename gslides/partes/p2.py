"""Parte 2: escrevendo uma gramática."""
from lib import largura_texto

NB = " "


def gram(q, x, y, prods, tam=17.5, alt=40, passo=0, ate=None):
    """Gramática alinhada como UMA tabela nativa sem grade: cabeça | → | corpo.
    prods = [(cabeça, corpo), ...]; cabeça "" repete só a seta (como no Beamer). Devolve a altura."""
    lcab = max(largura_texto(c, tam, i=True) for c, _ in prods) + 14
    ls = largura_texto("→", tam) + 14
    lcorpo = max(largura_texto(c, tam) for _, c in prods) + 34
    q.tabela(x, y, [lcab, ls, lcorpo], [[c, "→", corpo] for c, corpo in prods], tam=tam, alt=alt, cab=0,
             grade=None, alinhs=["d", "c", "e"], margem=4, passo=passo, ate=ate)
    return alt * len(prods)


def legenda(q, y, t):
    q.texto(90, y, 1420, t, tam=15, cor="cinza")


IF, THEN, ELSE = "<b>if</b>", "<b>then</b>", "<b>else</b>"


def monta(d):
    d.abertura(2, "Escrevendo uma gramática", [
        "Gramáticas e expressões regulares", "Análise léxica e análise sintática",
        "Eliminar ambiguidade: o <i>else</i> vazio", "Eliminar recursão à esquerda",
        "Fatorar à esquerda", "Construções que não são livres de contexto"])

    # ------------------------------------------------------------------ gramáticas x expressões regulares
    q = d.quadro("Gramáticas livres de contexto e expressões regulares")
    X, Y = 132, 308

    def P(x, y):
        return X + 100 * x, Y - 100 * y

    q.rot(*P(0, .3), 700, "Toda linguagem regular tem uma gramática", tam=17.5)
    q.texto(*P(2.3, -.28), 420, "expressão regular: (<i>a</i> | <i>b</i>)<sup>∗</sup><i>abb</i>", tam=15, cor="cinza")
    cy = P(0, -1.25)[1]
    cxs = [P(.4 + 1.9 * i, 0)[0] for i in range(4)]
    for i, cx in enumerate(cxs):
        if i == 3:
            q.elipse(cx - 37, cy - 37, 74, 74, borda="acento")
        q.elipse(cx - 30, cy - 30, 60, 60, str(i), borda="acento", tam=15, margem=0)
    q.seta(cxs[0] - 80, cy, cxs[0] - 32, cy)
    for i, r in enumerate(["a", "b", "b"]):
        fim = cxs[i + 1] - (39 if i == 2 else 32)
        q.seta(cxs[i] + 32, cy, fim, cy)
        q.texto((cxs[i] + cxs[i + 1]) / 2 - 30, cy - 36, 60, f"<i>{r}</i>", tam=15, alinh="c", h=28, vert="m")
    c0 = cxs[0]
    q.poli([(c0 - 12, cy - 29), (c0 - 22, cy - 58), (c0, cy - 70), (c0 + 22, cy - 58), (c0 + 12, cy - 31)], seta=True)
    q.texto(c0 - 40, cy - 106, 80, "<i>a</i>, <i>b</i>", tam=15, alinh="c", h=28, vert="m")

    A = lambda i: f"<i>A</i><sub>{i}</sub>"
    gram(q, *P(.2, -2.3), [(A(0), f"<i>a</i>{A(0)} | <i>b</i>{A(0)} | <i>a</i>{A(1)}"), (A(1), f"<i>b</i>{A(2)}"),
                            (A(2), f"<i>b</i>{A(3)}"), (A(3), "ε")])
    q.texto(*P(3.5, -2.35), 340, [
        "Um não-terminal <i>A</i><sub><i>i</i></sub> por estado <i>i</i>.",
        "Transição de <i>i</i> para <i>j</i> com <i>a</i>: <i>A</i><sub><i>i</i></sub> → <i>aA</i><sub><i>j</i></sub>.",
        "Estado final <i>i</i>: <i>A</i><sub><i>i</i></sub> → ε."], tam=15, cor="cinza")

    q.linha(*P(7.3, .4), *P(7.3, -4.6), cor="claro", esp=1.5)
    q.texto(*P(7.7, .3), 600, [
        {"t": "Mas nem toda linguagem livre de contexto é regular", "b": True, "cor": "acento", "depois": 12},
        {"t": f"<i>L</i> = {{ <i>a</i><sup><i>n</i></sup><i>b</i><sup><i>n</i></sup> | <i>n</i> ≥ 1 }}"
              f"{NB * 8}<i>S</i> → <i>aSb</i> | <i>ab</i>", "depois": 14},
        {"t": "Um autômato finito tem número fixo de estados: ele não consegue contar quantos <i>a</i> leu para "
              "exigir a mesma quantidade de <i>b</i>.", "tam": 15}], tam=17.5)
    ex, ey = P(10.8, -3.6)
    q.elipse(ex - 290, ey - 105, 580, 210, borda="acento", fundo="fazul")
    q.elipse(ex - 90 - 135, ey + 10 - 68, 270, 136, [
        {"t": "regulares", "b": True, "cor": "verde"}, "(<i>a</i> | <i>b</i>)<sup>∗</sup><i>abb</i>"],
        borda="verde", fundo="fverde", tam=15, margem=4)
    q.texto(ex + 155 - 80, ey - 62, 160, [
        {"t": "livres de<br>contexto", "b": True, "cor": "acento", "depois": 8},
        "<i>a</i><sup><i>n</i></sup><i>b</i><sup><i>n</i></sup>"], tam=15, alinh="c")

    # ------------------------------------------------------------------ léxico x sintático
    q = d.quadro("Divisão entre análise léxica e análise sintática")
    X, Y = 90, 306
    bw, bh = 330, 130
    lx, sx = X + 400 - bw / 2, X + 1000 - bw / 2
    q.caixa(lx, Y - bh / 2, bw, bh, [{"t": "Analisador léxico", "b": True}, {"t": "expressões regulares", "tam": 15}],
            tam=17.5)
    q.caixa(sx, Y - bh / 2, bw, bh, [{"t": "Analisador sintático", "b": True},
                                     {"t": "gramática livre de contexto", "tam": 15}],
            tam=17.5, fundo="acento", cor="branco")
    for xa, xb, t in [(X, lx, "caracteres"), (lx + bw, sx, "<i>tokens</i>"), (sx + bw, 1510, "árvore")]:
        q.seta(xa + 3, Y, xb - 3, Y)
        q.texto(xa, Y - 34, xb - xa, t, tam=15, cor="cinza", alinh="c", h=28, vert="m")
    q.texto(X + 400 - 240, Y + bh / 2 + 12, 480, "identificadores, números, palavras-chave, espaços em branco",
            tam=15, cor="cinza", alinh="c")
    q.texto(X + 1000 - 240, Y + bh / 2 + 12, 480, "estruturas aninhadas: parênteses, <m>begin</m>–<m>end</m>, "
            "<m>if</m>–<m>then</m>–<m>else</m>", tam=15, cor="cinza", alinh="c")
    razoes = [("Modularidade", "Duas partes pequenas são mais fáceis de manter do que uma grande."),
              ("Simplicidade", "Regras léxicas são simples: não precisam do poder de uma gramática."),
              ("Concisão", "Expressões regulares descrevem <i>tokens</i> de forma mais curta e clara."),
              ("Eficiência", "Analisadores léxicos gerados de expressões regulares são mais rápidos.")]
    for i, (t, txt) in enumerate(razoes):
        q.cartao(X + i * 355, Y + 220, 325, t, txt, borda=None, fundo="fcinza", h=205, tam=15, tamtitulo=17.5)
    legenda(q, 770, "Toda expressão regular poderia virar gramática, mas separar os dois níveis compensa.")

    # ------------------------------------------------------------------ else vazio
    q = d.quadro("Ambiguidade do <i>else</i> vazio")
    X, Y = 90, 379

    def P(x, y):
        return X + 100 * x, Y - 100 * y

    E = lambda i: f"<i>E</i><sub>{i}</sub>"
    S = lambda i: f"<i>S</i><sub>{i}</sub>"
    q.texto(*P(0, 1.25), 600, f"<b><acento>Sentença</acento></b>{NB * 2}{IF} {E(1)} {THEN} {IF} {E(2)} {THEN} {S(1)} "
            f"{ELSE} {S(2)}", tam=17.5)
    q.texto(680, P(0, 1.22)[1], 830, f"<i>cmd</i> → {IF} <i>expr</i> {THEN} <i>cmd</i>{NB * 2}|{NB * 2}{IF} <i>expr</i> "
            f"{THEN} <i>cmd</i> {ELSE} <i>cmd</i>{NB * 2}|{NB * 2}<b>outro</b>", tam=15, cor="cinza", alinh="d")

    def nt(t):
        return f"<i>{t}</i>"

    def tk(t, cor=None):
        s = f"<tam=15><b>{t}</b></tam>"
        return f"<{cor}>{s}</{cor}>" if cor else s

    def arv(dx, nos, arestas, passo):
        q.arvore({k: (P(dx + x, y)[0], P(0, y)[1], t) for k, (x, y, t) in nos.items()}, arestas, tam=17.5,
                 passo=passo, larg=76, alt=42)

    arv(0, {"r": (2.8, 0, nt("cmd")), "a1": (.8, -1, tk("if")), "a2": (1.7, -1, E(1)), "a3": (2.7, -1, tk("then", "verde")),
            "a4": (4.3, -1, nt("cmd")), "b1": (1.6, -2.1, tk("if")), "b2": (2.4, -2.1, E(2)),
            "b3": (3.3, -2.1, tk("then", "verm")), "b4": (4.25, -2.1, S(1)), "b5": (5.15, -2.1, tk("else", "verm")),
            "b6": (6.0, -2.1, S(2))},
        [("r", f"a{i}") for i in range(1, 5)] + [("a4", f"b{i}") for i in range(1, 7)], 0)
    bx1, bx2, by = P(3.3, 0)[0], P(5.15, 0)[0], P(0, -2.1)[1]
    q.poli([(bx1, by + 17), (bx1, by + 36), (bx2, by + 36), (bx2, by + 17)], cor="verm", esp=1.6)
    q.texto(P(3.4, 0)[0] - 300, P(0, -2.75)[1], 600, f"<b><verde>Preferida:</verde></b> o {ELSE} casa com o {THEN}<br>"
            "ainda sem par <b>mais próximo</b>", tam=15, alinh="c")
    arv(7.4, {"r": (3.2, 0, nt("cmd")), "a1": (.3, -1, tk("if")), "a2": (1.1, -1, E(1)), "a3": (2.0, -1, tk("then", "verm")),
              "a4": (3.2, -1, nt("cmd")), "a5": (5.4, -1, tk("else", "verm")), "a6": (6.25, -1, S(2)),
              "b1": (1.9, -2.1, tk("if")), "b2": (2.7, -2.1, E(2)), "b3": (3.6, -2.1, tk("then", "verde")),
              "b4": (4.5, -2.1, S(1))},
        [("r", f"a{i}") for i in range(1, 7)] + [("a4", f"b{i}") for i in range(1, 5)], 1)
    q.texto(P(7.4 + 3.4, 0)[0] - 300, P(0, -2.75)[1], 600, f"O {ELSE} casa com o <b>primeiro then</b>:<br>"
            "a gramática também permite", tam=15, alinh="c", passo=1)
    q.linha(*P(6.9, .5), *P(6.9, -3.5), cor="claro", esp=1.5)
    legenda(q, 766, "A gramática é ambígua: a sentença tem as duas árvores. As linguagens com esse comando adotam "
            "a da esquerda.")

    # ------------------------------------------------------------------ eliminação da ambiguidade
    q = d.quadro("Eliminação da ambiguidade")
    X, Y = 90, 271
    cmd, expr, casado, aberto = "<i>cmd</i>", "<i>expr</i>", "<i>casado</i>", "<i>aberto</i>"
    q.caixa(X, Y, 581, 232, borda="claro")
    q.texto(X + 30, Y + 22, 500, "Antes (ambígua)", tam=15, cor="verm", b=True)
    gram(q, X + 26, Y + 66, [(cmd, f"{IF} {expr} {THEN} {cmd}"), ("", f"{IF} {expr} {THEN} {cmd} {ELSE} {cmd}"),
                             ("", "<b>outro</b>")])
    q.caixa(X + 632, Y, 788, 311, borda="verde")
    q.texto(X + 662, Y + 22, 600, "Depois (não ambígua)", tam=15, cor="verde", b=True)
    gram(q, X + 658, Y + 66, [(cmd, f"{casado}{NB * 2}|{NB * 2}{aberto}"),
                              (casado, f"{IF} {expr} {THEN} {casado} {ELSE} {casado}"), ("", "<b>outro</b>"),
                              (aberto, f"{IF} {expr} {THEN} {cmd}"),
                              ("", f"{IF} {expr} {THEN} {casado} {ELSE} {aberto}")])
    q.seta(X + 585, Y + 120, X + 628, Y + 120)
    q.cartao(X, Y + 290, 581, "Ideia", f"Entre um {THEN} e o seu {ELSE} só pode aparecer um comando <i>casado</i>: "
             f"aquele em que todo {THEN} já tem {ELSE}.", borda=None, fundo="fcinza", tam=15, tamtitulo=17.5)
    q.texto(X + 650, Y + 370, 750, [
        f"<i>casado</i>: nenhum {THEN} sem par.{NB * 2} <i>aberto</i>: sobra algum {THEN} sem {ELSE}.",
        {"t": f"Assim, um {ELSE} nunca consegue “pular” um {THEN} solto para casar com outro mais distante.",
         "cor": "cinza"}], tam=15, depois=8)

    # ------------------------------------------------------------------ recursão à esquerda
    q = d.quadro("Recursão à esquerda")
    X, Y = 90, 301

    def P(x, y):
        return X + 100 * x, Y - 100 * y

    q.texto(*P(0, .45), 620, f"<b><acento>O problema</acento></b>{NB * 2}<tam=15><i>E</i> → <i>E</i> + <i>T</i>: "
            "<i>E</i>( ) chama <i>E</i>( )</tam>", tam=17.5)
    for i in range(3):
        cx, cy = P(i * 1.75 + .75, -.7)
        q.caixa(cx - 70, cy - 28, 140, 56, "<i>E</i>( )", tam=15)
        q.seta(cx + 73, cy, cx + 102, cy)
    q.texto(cx + 110, cy - 16, 60, "…", tam=15, h=32, vert="m")
    q.texto(*P(.1, -1.2), 560, "Nenhum <i>token</i> é consumido entre uma chamada e outra: <i>loop</i> infinito.",
            tam=15, cor="verm")
    q.texto(*P(0, -1.95), 620, f"<b><acento>Antes</acento></b>{NB * 2}<tam=15><i>A</i> → <i>A</i>α | β</tam>", tam=17.5)

    def arv(dx, dy, nos, arestas):
        q.arvore({k: (P(dx + x, 0)[0], P(0, dy + y)[1], t) for k, (x, y, t) in nos.items()}, arestas, tam=17.5,
                 larg=50, alt=36)

    Ai, Al = "<i>A</i>", "<i>A</i>′"
    arv(0, -2.6, {"r": (2.0, 0, Ai), "a": (1.55, -.56, Ai), "x1": (2.45, -.56, "α"), "b": (1.1, -1.12, Ai),
                  "x2": (2.0, -1.12, "α"), "c": (1.1, -1.68, "β")},
        [("r", "a"), ("r", "x1"), ("a", "b"), ("a", "x2"), ("b", "c")])
    q.texto(P(4.3, 0)[0] - 100, P(0, -3.6)[1] - 16, 200, "gera βαα", tam=15, cor="cinza", alinh="c", h=32, vert="m")

    q.linha(*P(6.6, .5), *P(6.6, -4.9), cor="claro", esp=1.5)
    q.rot(*P(7.0, .45), 600, "A transformação", tam=17.5)
    x1, y1 = P(7.0, -.1)
    q.caixa(x1, y1, 270, 120, "<i>A</i> → <i>A</i>α | β", borda="claro", tam=17.5, alinh="e", margem=26)
    q.seta(*P(9.85, -.7), *P(10.55, -.7))
    x2, _ = P(10.7, -.1)
    q.caixa(x2, y1, 320, 120, borda="verde")
    gram(q, x2 + 20, y1 + 20, [(Ai, f"β{Al}"), (Al, f"α{Al} | ε")])
    q.texto(*P(7.0, -1.95), 600, f"<b><acento>Depois</acento></b>{NB * 2}<tam=15>recursão à direita</tam>", tam=17.5)
    arv(7.0, -2.6, {"r": (1.6, 0, Ai), "b": (1.15, -.56, "β"), "a1": (2.05, -.56, Al), "x1": (1.6, -1.12, "α"),
                    "a2": (2.5, -1.12, Al), "x2": (2.05, -1.68, "α"), "a3": (2.95, -1.68, Al), "e": (2.95, -2.24, "ε")},
        [("r", "b"), ("r", "a1"), ("a1", "x1"), ("a1", "a2"), ("a2", "x2"), ("a2", "a3"), ("a3", "e")])
    q.texto(P(10.5, 0)[0], P(0, -2.75)[1], 370, f"gera a mesma cadeia βαα,<br>mas lê β primeiro:<br>consome entrada "
            f"antes<br>de chamar {Al}", tam=15, cor="cinza")

    # ------------------------------------------------------------------ recursão imediata
    q = d.quadro("Eliminação da recursão à esquerda imediata")
    X, Y = 119, 284
    al = lambda i: f"α<sub>{i}</sub>"
    be = lambda i: f"β<sub>{i}</sub>"
    q.texto(X, Y - 30, 1390, f"<b><acento><tam=17.5>Regra geral</tam></acento></b>{NB * 2}"
            f"{Ai} → {Ai}{al(1)} | ⋯ | {Ai}{al('<i>m</i>')} | {be(1)} | ⋯ | {be('<i>n</i>')}{NB * 3}vira{NB * 3}"
            f"{Ai} → {be(1)}{Al} | ⋯ | {be('<i>n</i>')}{Al}{NB * 3}e{NB * 3}"
            f"{Al} → {al(1)}{Al} | ⋯ | {al('<i>m</i>')}{Al} | ε", tam=15)
    H = 107

    def linha(y, orig, alfa, beta, res, passo):
        cy = y + H / 2
        q.caixa(X, y, 341, H, orig, borda="claro", tam=17.5, alinh="e", margem=30, passo=passo)
        q.seta(X + 350, cy, X + 410, cy, passo=passo)
        for x, s, v in [(420, "α", alfa), (600, "β", beta)]:
            q.caixa(X + x, y, 160, H, [{"t": s, "tam": 15, "cor": "cinza"}, v], borda=None, fundo="fcinza", tam=17.5,
                    passo=passo)
        q.seta(X + 775, cy, X + 910, cy, passo=passo)
        q.caixa(X + 920, y, 441, H, borda="verde", passo=passo)
        gram(q, X + 942, y + 13, res, passo=passo)

    El, Tl = "<i>E</i>′", "<i>T</i>′"
    linha(Y + 50, "<i>E</i> → <i>E</i> + <i>T</i> | <i>T</i>", "+ <i>T</i>", "<i>T</i>",
          [("<i>E</i>", f"<i>T</i> {El}"), (El, f"+ <i>T</i> {El} | ε")], 0)
    linha(Y + 190, "<i>T</i> → <i>T</i> ∗ <i>F</i> | <i>F</i>", "∗ <i>F</i>", "<i>F</i>",
          [("<i>T</i>", f"<i>F</i> {Tl}"), (Tl, f"∗ <i>F</i> {Tl} | ε")], 1)
    y = Y + 330
    fprod = "<i>F</i> → ( <i>E</i> ) | <b>id</b>"
    q.caixa(X, y, 341, H, fprod, borda="claro", tam=17.5, alinh="e", margem=30, passo=2)
    q.texto(X + 420, y, 340, "sem recursão à esquerda:", tam=15, cor="cinza", h=H, vert="m", passo=2)
    q.seta(X + 775, y + H / 2, X + 910, y + H / 2, passo=2)
    q.caixa(X + 920, y, 441, H, fprod, borda="verde", tam=17.5, alinh="e", margem=30, passo=2)
    legenda(q, 764, "O resultado é a gramática <i>G</i><sub>2</sub>, usada na análise descendente da Parte 3. "
            "A linguagem gerada é a mesma.")

    # ------------------------------------------------------------------ recursão indireta
    q = d.quadro("Eliminação da recursão à esquerda indireta")
    X, Y = 90, 270
    Ax = lambda i: f"<i>A</i><sub><i>{i}</i></sub>"
    q.texto(X, Y, 430, [
        {"t": "O algoritmo", "b": True, "cor": "acento", "tam": 17.5, "depois": 10},
        "1. Ordene os não-terminais: <i>A</i><sub>1</sub>, …, <i>A</i><sub><i>n</i></sub>.",
        f"2. Para cada {Ax('i')}, nessa ordem:",
        f"{NB * 4}a) troque cada {Ax('i')} → {Ax('j')}γ com <i>j</i> &lt; <i>i</i> pelas alternativas de {Ax('j')} "
        "seguidas de γ;",
        {"t": f"{NB * 4}b) elimine a recursão imediata de {Ax('i')}.", "depois": 18},
        {"t": f"Ao final, toda produção {Ax('i')} → {Ax('j')}γ tem <i>j</i> &gt; <i>i</i>: não há como voltar ao mesmo "
              "não-terminal sem consumir entrada.", "cor": "cinza"}], tam=15)
    W, H = 397, 216
    xa, xb, ya, yb = X + 510, X + 975, Y, Y + 275
    Si = "<i>S</i>"
    q.cartao(xa, ya, W, "Gramática original", [], h=H, tamtitulo=15)
    gram(q, xa + 14, ya + 54, [(Si, "<i>Aa</i> | <i>b</i>"), (Ai, "<i>Ac</i> | <i>Sd</i> | ε")])
    q.texto(xa + 18, ya + 142, W - 36, "<i>S</i> ⇒ <i>Aa</i> ⇒ <i>Sda</i>", tam=15, cor="verm")
    q.seta(xa + W + 5, ya + 110, xb - 5, ya + 110, passo=1)
    q.cartao(xb, ya, W, "<i>i</i> = 1 (<i>S</i>)", "<i>S</i> não tem recursão imediata.<br>Nada muda.", h=H,
             tamtitulo=15, passo=1)
    q.poli([(xb + 195, ya + H + 4), (xb + 195, ya + H + 34), (xa + 200, ya + H + 34), (xa + 200, yb - 4)], seta=True,
           passo=2)
    q.cartao(xa, yb, W, "<i>i</i> = 2 (<i>A</i>), passo a", [
        {"t": "Troca <i>S</i> em <i>A</i> → <i>Sd</i>:", "depois": 10},
        {"t": "<i>A</i> → <i>Ac</i> | <i>Aad</i> | <i>bd</i> | ε", "tam": 17.5}], h=H, tamtitulo=15, passo=2)
    q.seta(xa + W + 5, yb + 110, xb - 5, yb + 110, passo=3)
    q.cartao(xb, yb, W, "<i>i</i> = 2 (<i>A</i>), passo b", [], borda="verde", h=H, tamtitulo=15, passo=3)
    gram(q, xb + 14, yb + 54, [(Si, "<i>Aa</i> | <i>b</i>"), (Ai, f"<i>bd</i>{Al} | {Al}"),
                               (Al, f"<i>c</i>{Al} | <i>ad</i>{Al} | ε")], passo=3)

    # ------------------------------------------------------------------ fatoração
    q = d.quadro("Fatoração à esquerda")
    X, Y = 90, 297

    def P(x, y):
        return X + 100 * x, Y - 100 * y

    h = q.texto(*P(0, .3), 630, [
        {"t": "O problema", "b": True, "cor": "acento", "tam": 17.5, "depois": 10},
        f"Ao ver o <i>token</i> {IF}, o analisador descendente não sabe qual produção escolher: as duas começam igual."],
        tam=15)
    pref = f"<verm>{IF} {expr} {THEN} {cmd}</verm>"
    gram(q, X, P(0, .3)[1] + h + 12, [(cmd, f"{pref} {ELSE} {cmd}"), ("", pref)])
    xr, yr = P(7.6, .3)
    h = q.texto(xr, yr, 640, [
        {"t": "A regra", "b": True, "cor": "acento", "tam": 17.5, "depois": 10},
        "Separa-se o prefixo comum α; o que muda vai para um novo não-terminal."], tam=15)
    av = "<verm>α</verm>"
    regra = f"{Ai} → {av}{be(1)} | {av}{be(2)}{NB * 4}vira"
    lr = largura_texto(regra, 17.5) + 30
    q.texto(xr, yr + h + 12, lr, regra, tam=17.5, h=80, vert="m")
    gram(q, xr + lr, yr + h + 12, [(Ai, f"{av}{Al}"), (Al, f"{be(1)} | {be(2)}")])
    q.linha(*P(0, -2.25), *P(14.2, -2.25), cor="claro", esp=1.5)
    q.texto(*P(0, -2.5), 1400, f"<b><acento>Exemplo</acento></b>{NB * 2}<tam=15><cinza><i>i</i>: {IF}{NB * 2} "
            f"<i>t</i>: {THEN}{NB * 2} <i>e</i>: {ELSE}{NB * 2} <i>a</i>: outro comando{NB * 2} <i>b</i>: expressão"
            "</cinza></tam>", tam=17.5)
    yc = P(0, -3.15)[1]
    iets = "<verm><i>i E t S</i></verm>"
    q.caixa(X, yc, 503, 157, borda="claro")
    gram(q, X + 24, yc + 38, [(Si, f"{iets} | {iets} <i>e S</i> | <i>a</i>"), ("<i>E</i>", "<i>b</i>")])
    q.seta(X + 520, yc + 78, X + 618, yc + 78)
    q.caixa(X + 630, yc, 470, 157, borda="verde")
    gram(q, X + 654, yc + 18, [(Si, f"{iets} <i>S</i>′ | <i>a</i>"), ("<i>S</i>′", "<i>e S</i> | ε"),
                               ("<i>E</i>", "<i>b</i>")])
    q.texto(X + 1130, yc + 2, 290, "Lê-se <i>i E t S</i> e só depois se decide: se vier <i>e</i>, usa "
            "<i>S</i>′ → <i>eS</i>; senão, <i>S</i>′ → ε.", tam=15, cor="cinza")

    # ------------------------------------------------------------------ não livres de contexto
    q = d.quadro("Construções que não são livres de contexto")
    X, Y = 100, 271
    W, H, CH = 670, 420, 14          # CH: largura de um caractere mono a 14 pt (px)

    def trecho(x0, cod, ca, cb, rotulo, marcas=()):
        """Linha de código + colchete vermelho ligando as colunas ca e cb (centros, em caracteres)."""
        yy = Y + 262
        q.texto(x0, yy, 520, {"t": cod, "codigo": True, "mono": True}, tam=14, h=30, vert="m")
        xa_, xb_ = x0 + ca * CH, x0 + cb * CH
        q.poli([(xa_, yy + 32), (xa_, yy + 56), (xb_, yy + 56), (xb_, yy + 32)], cor="verm", esp=1.6)
        q.texto((xa_ + xb_) / 2 - 150, yy + 62, 300, rotulo, tam=15, cor="verm", alinh="c")
        for c, t in marcas:
            q.texto(x0 + c * CH - 20, yy - 26, 40, f"<i>{t}</i>", tam=12, cor="cinza", alinh="c", h=22, vert="m")

    sup = lambda a, b: f"<i>{a}</i><sup><i>{b}</i></sup>"
    q.cartao(X, Y, W, "Declarar antes de usar", [
        {"t": "<i>L</i><sub>1</sub> = { <i>w c w</i> | <i>w</i> ∈ (<i>a</i> | <i>b</i>)<sup>∗</sup> }", "tam": 17.5,
         "depois": 10},
        "O primeiro <i>w</i> é a declaração de um identificador; o segundo, o seu uso. A gramática não consegue "
        "exigir que os dois sejam iguais."], h=H, tam=15, tamtitulo=17.5, margem=20)
    trecho(X + 40, "<t>int</t> <e>total</e>;    ...    <e>total</e> = <n>0</n>;", 6.5, 23.5, "mesmo nome",
           [(6.5, "w"), (15.5, "c"), (23.5, "w")])
    q.cartao(X + 730, Y, W, "Contar parâmetros e argumentos", [
        {"t": f"<i>L</i><sub>2</sub> = {{ {sup('a', 'n')}{sup('b', 'm')}{sup('c', 'n')}{sup('d', 'm')} | <i>n</i> ≥ 1, "
              "<i>m</i> ≥ 1 }", "tam": 17.5, "depois": 10},
        f"{sup('a', 'n')} e {sup('b', 'm')}: parâmetros nas declarações de duas funções. {sup('c', 'n')} e "
        f"{sup('d', 'm')}: argumentos nas chamadas. As quantidades precisam bater."], h=H, tam=15, tamtitulo=17.5,
        margem=20)
    trecho(X + 770, "<f>f</f>(<e>x, y</e>) {...}      <f>f</f>(<e>1, 2</e>);", 4, 23, "mesma quantidade")
    legenda(q, 740, "Essas verificações ficam para a <b>análise semântica</b>, que consulta a tabela de símbolos.")
