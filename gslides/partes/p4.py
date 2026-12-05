"""Parte 4: análise sintática ascendente."""


def monta(d):
    d.abertura(4, "Análise sintática ascendente", [
        "Visão geral da análise ascendente", "Reduções e derivação mais à direita",
        "O <i>handle</i> e a sua poda", "O analisador <i>shift-reduce</i>",
        "Conflitos <i>shift/reduce</i> e <i>reduce/reduce</i>", "Analisadores LR e itens LR(0)"])

    # ------------------------------------------------------------------ árvore construída de baixo para cima
    q = d.quadro("Análise sintática ascendente")
    X, Y = 90, 275          # TikZ (x, y) -> (X + 100x, Y - 100y)

    def P(x, y):
        return X + 100 * x, Y - 100 * y

    # Nó: preto sempre, exceto no passo em que nasce (vermelho e negrito).
    def no(nome, x, y, t, nasce):
        cx, cy = P(x, y)
        q.texto(cx - 40, cy - 17, 80, f"<b><i>{t}</i></b>", tam=21.5, cor="verm", alinh="c", passo=nasce, ate=nasce, h=34, vert="m")
        q.texto(cx - 40, cy - 17, 80, f"<i>{t}</i>", tam=21.5, alinh="c", passo=nasce + 1, h=34, vert="m")

    def liga(a, b, passo):
        (x1, y1), (x2, y2) = P(*a), P(*b)
        q.linha(x1, y1 + 19, x2, y2 - 19, cor="cinza", esp=1.2, passo=passo)

    for x, t in [(1.9, "<b>id</b>"), (3.5, "∗"), (5.1, "<b>id</b>")]:
        cx, cy = P(x, -4.0)
        q.texto(cx - 40, cy - 17, 80, t, tam=21.5, alinh="c", h=34, vert="m")
    no("F1", 1.9, -3.0, "F", 1); liga((1.9, -3.0), (1.9, -4.0), 1)
    no("T1", 1.9, -2.0, "T", 2); liga((1.9, -2.0), (1.9, -3.0), 2)
    no("F2", 5.1, -2.0, "F", 3); liga((5.1, -2.0), (5.1, -4.0), 3)
    no("T2", 3.5, -1.0, "T", 4)
    for alvo in [(1.9, -2.0), (3.5, -4.0), (5.1, -2.0)]:
        liga((3.5, -1.0), alvo, 4)
    cx, cy = P(3.5, 0)
    q.texto(cx - 40, cy - 17, 80, "<b><i>E</i></b>", tam=21.5, cor="verm", alinh="c", passo=5, h=34, vert="m")
    liga((3.5, 0), (3.5, -1.0), 5)

    q.linha(*P(7.1, .5), *P(7.1, -4.8), cor="claro", esp=1.5)
    q.texto(P(7.6, 0)[0], P(0, .35)[1], 620, "<b><acento>Reduções para <b>id</b> ∗ <b>id</b></acento></b>  "
            "<tam=15><cinza>gramática <i>G</i><sub>1</sub></cinza></tam>", tam=17.5)
    q.texto(P(8.1, 0)[0], P(0, -.3)[1], 260, "produção usada", tam=15, cor="cinza")
    q.texto(P(10.7, 0)[0], P(0, -.3)[1], 200, "o que resta", tam=15, cor="cinza")
    linhas = [("<tam=15><cinza>entrada</cinza></tam>", "<b>id</b> ∗ <b>id</b>"),
              ("<i>F</i> → <b>id</b>", "<i>F</i> ∗ <b>id</b>"), ("<i>T</i> → <i>F</i>", "<i>T</i> ∗ <b>id</b>"),
              ("<i>F</i> → <b>id</b>", "<i>T</i> ∗ <i>F</i>"), ("<i>T</i> → <i>T</i> ∗ <i>F</i>", "<i>T</i>"),
              ("<i>E</i> → <i>T</i>", "<i>E</i>")]
    for i, (prod, resta) in enumerate(linhas):
        y = P(0, -.75 - .5 * i)[1]
        q.texto(P(8.1, 0)[0], y, 260, prod, tam=17.5, passo=i)
        q.texto(P(10.7, 0)[0], y, 200, resta, tam=17.5, passo=i)
        q.texto(P(7.6, 0)[0], y, 40, "▶", tam=15, cor="verm", passo=i, ate=i)   # marca o passo atual
    q.texto(P(7.6, 0)[0], P(0, -3.9)[1], 620, "Cada passo é uma <b>redução</b>: a subcadeia que casa com o corpo de "
            "uma produção é trocada pela cabeça. Termina quando resta só o símbolo inicial <i>E</i>.", tam=15, cor="cinza")

    # ------------------------------------------------------------------ reduções x derivação mais à direita
    q = d.quadro("Reduções e derivação mais à direita")
    X, Y = 110, 330
    formas = ["<b>id</b> ∗ <b>id</b>", "<i>F</i> ∗ <b>id</b>", "<i>T</i> ∗ <b>id</b>", "<i>T</i> ∗ <i>F</i>", "<i>T</i>", "<i>E</i>"]
    for i, t in enumerate(formas):
        q.caixa(X + i * 240, Y - 40, 180, 80, t, borda="acento" if i == 5 else "claro", tam=17.5)
    for i in range(5):
        xa, xb = X + i * 240 + 180, X + (i + 1) * 240
        q.seta(xa + 4, Y - 16, xb - 4, Y - 16, cor="laranja")
        q.seta(xb - 4, Y + 16, xa + 4, Y + 16, cor="azul")
    q.texto(X, Y - 100, 1100, "O analisador ascendente anda neste sentido: reduções", tam=15, cor="laranja", b=True)
    q.seta(X, Y - 60, X + 1380, Y - 60, cor="laranja", esp=2.4)
    q.seta(X + 1380, Y + 60, X, Y + 60, cor="azul", esp=2.4)
    q.texto(X, Y + 74, 1380, "A derivação mais à direita anda neste: <i>E</i> ⇒ <i>T</i> ⇒ <i>T</i> ∗ <i>F</i> ⇒ "
            "<i>T</i> ∗ <b>id</b> ⇒ <i>F</i> ∗ <b>id</b> ⇒ <b>id</b> ∗ <b>id</b>", tam=15, cor="azul", b=True, alinh="d")
    blocos = [("O que é reduzir", ["Trocar uma subcadeia igual ao corpo de uma produção pelo não-terminal da cabeça. "
                                    "É o inverso de um passo de derivação."]),
              ("As duas decisões", ["<b>Quando</b> reduzir (ou ler mais entrada)?", "<b>Qual</b> produção usar na redução?"]),
              ("Derivação mais à direita", ["A entrada é lida da esquerda para a direita, então as primeiras reduções "
                                            "acontecem à esquerda: são os últimos passos da derivação."])]
    for i, (t, ps) in enumerate(blocos):
        q.cartao(X + i * 475, Y + 175, 430, t, ps, borda=None, fundo="fcinza", h=200, tam=15, tamtitulo=19)

    # ------------------------------------------------------------------ handles
    q = d.quadro("<i>Handles</i>")

    def hd(t):
        return f"<verm><b><u>{t}</u></b></verm>"

    id1, id2 = "<b>id</b><sub>1</sub>", "<b>id</b><sub>2</sub>"
    q.tabela(90, 268, [400, 140, 200], [
        [{"t": "Forma sentencial à direita", "b": True}, {"t": "<i>Handle</i>", "b": True}, {"t": "Produção", "b": True}],
        [hd(id1) + f" ∗ {id2}", id1, "<i>F</i> → <b>id</b>"],
        [hd("<i>F</i>") + f" ∗ {id2}", "<i>F</i>", "<i>T</i> → <i>F</i>"],
        ["<i>T</i> ∗ " + hd(id2), id2, "<i>F</i> → <b>id</b>"],
        [hd("<i>T</i> ∗ <i>F</i>"), "<i>T</i> ∗ <i>F</i>", "<i>T</i> → <i>T</i> ∗ <i>F</i>"],
        [hd("<i>T</i>"), "<i>T</i>", "<i>E</i> → <i>T</i>"],
    ], tam=17.5, alt=49, alinh="e", fundocab=None)
    q.texto(90, 592, 750, "<b>Cuidado na terceira linha:</b> <i>T</i> casa com o corpo de <i>E</i> → <i>T</i>, mas "
            "<b>não</b> é o <i>handle</i>. Reduzir daria <i>E</i> ∗ <b>id</b><sub>2</sub>, que não pode ser derivada de "
            "<i>E</i>. <cinza>Podar <i>handles</i> até o símbolo inicial refaz a derivação mais à direita ao "
            "contrário.</cinza>", tam=15)

    q.rot(900, 268, 610, "Definição", tam=17.5)
    q.texto(900, 314, 610, "Se <i>S</i> ⇒<sup>∗</sup> α<i>Aw</i> ⇒ αβ<i>w</i> em uma derivação mais à direita, então β "
            "(naquela posição) é um <i>handle</i>: a subcadeia cuja redução para <i>A</i> é um passo dessa derivação "
            "ao contrário.", tam=15, esp=1.25)
    cx, sy = 1205, 520                      # S em (0, 0); 1 cm = 100 px
    by = sy + 190
    q.texto(cx - 30, sy - 15, 60, "<i>S</i>", tam=15, alinh="c", h=30, vert="m")
    q.poli([(cx, sy + 16), (cx - 240, by), (cx + 240, by)], cor="cinza", esp=1.2, fechado=True)
    q.linha(cx, sy + 16, cx + 8, sy + 64, cor="cinza", esp=1.2, tracejado=True)
    q.poli([(cx + 10, sy + 96), (cx - 55, by), (cx + 75, by)], cor="verm", esp=1.4, fundo="fverm", fechado=True)
    q.texto(cx - 20, sy + 65, 60, "<b><i>A</i></b>", tam=15, cor="acento", alinh="c", h=30, vert="m")
    q.texto(cx - 165, by + 6, 60, "α", tam=15, alinh="c", h=30, vert="m")
    q.texto(cx - 20, by + 6, 60, "<b>β</b>", tam=15, cor="verm", alinh="c", h=30, vert="m")
    q.texto(cx + 120, by + 6, 60, "<i>w</i>", tam=15, alinh="c", h=30, vert="m")
    q.texto(cx - 50, by + 38, 120, "<i>handle</i>", tam=12, cor="verm", alinh="c")
    q.texto(cx + 70, by + 38, 160, "só terminais", tam=12, cor="cinza", alinh="c")

    # ------------------------------------------------------------------ analisador shift-reduce
    q = d.quadro("O analisador <i>shift-reduce</i>")
    X, Y = 104, 367

    def celulas(q, x0, y0, limites, textos, borda, alt=62):
        """Fita de células lado a lado (limites em px a partir de x0)."""
        for (a, b), t in zip(zip(limites, limites[1:]), textos):
            q.caixa(x0 + a, y0, b - a, alt, t, borda=borda, raio=0, tam=17.5, margem=2)

    def legenda(q, y, t):
        q.texto(90, y, 1420, t, tam=16, cor="cinza")

    q.rot(X + 120, Y - 100, 200, "Pilha")
    celulas(q, X + 120, Y - 62, [0, 75, 150, 225], ["$", "<i>T</i>", "∗"], "acento")
    q.texto(X + 257, Y + 4, 100, "topo", tam=12, cor="cinza", alinh="c")
    q.rot(X + 490, Y - 100, 200, "Entrada")
    celulas(q, X + 490, Y - 62, [0, 75, 150], ["<b>id</b>", "$"], "cinza")
    q.seta(X + 483, Y - 31, X + 352, Y - 31, cor="laranja", esp=2.4)
    q.texto(X + 357, Y - 66, 120, "<b><i>shift</i></b>", tam=15, cor="laranja", alinh="c")
    q.texto(X + 760, Y - 105, 630, [
        "A pilha guarda os símbolos da gramática já reconhecidos; a entrada, o que falta ler.",
        "<cinza>Início: pilha $ e entrada <i>w</i> $.  Fim: pilha $ <i>S</i> e entrada $.</cinza>"], tam=15)
    acoes = [("<i>Shift</i> (transferir)", "Empilha o próximo símbolo da entrada.", "laranja"),
             ("<i>Reduce</i> (reduzir)", "O <i>handle</i> está no topo: desempilha o corpo da produção e empilha a cabeça.", "laranja"),
             ("Aceitar", "Pilha com o símbolo inicial e entrada vazia: análise concluída.", "verde"),
             ("Erro", "Nenhuma ação possível: chama a rotina de recuperação.", "verm")]
    for i, (t, txt, c) in enumerate(acoes):
        q.cartao(X + 355 * i, Y + 85, 327, t, txt, borda=c, cortitulo=c, h=250, tamtitulo=17.5, tam=15)
    legenda(q, Y + 370, "O <i>handle</i> sempre aparece no <b>topo</b> da pilha, nunca no meio. Por isso uma pilha basta.")

    # ------------------------------------------------------------------ exemplo: id * id
    q = d.quadro("Exemplo: análise de id ∗ id")
    sh = "<laranja><i>shift</i></laranja>"

    def rdz(p):
        return f"<acento>reduz por {p}</acento>"

    conf = [("$", f"{id1} ∗ {id2} $", sh),
            (f"$ {id1}", f"∗ {id2} $", rdz("<i>F</i> → <b>id</b>")),
            ("$ <i>F</i>", f"∗ {id2} $", rdz("<i>T</i> → <i>F</i>")),
            ("$ <i>T</i>", f"∗ {id2} $", sh),
            ("$ <i>T</i> ∗", f"{id2} $", sh),
            (f"$ <i>T</i> ∗ {id2}", "$", rdz("<i>F</i> → <b>id</b>")),
            ("$ <i>T</i> ∗ <i>F</i>", "$", rdz("<i>T</i> → <i>T</i> ∗ <i>F</i>")),
            ("$ <i>T</i>", "$", rdz("<i>E</i> → <i>T</i>")),
            ("$ <i>E</i>", "$", "<verde><b>aceita</b></verde>")]
    linhas = [["", {"t": "Pilha", "b": True}, {"t": "Entrada", "b": True}, {"t": "Ação", "b": True}]]
    for i, (p, e, a) in enumerate(conf):
        linhas.append([{"t": str(i + 1), "cor": "cinza"}, p, e, a])
    for k in range(9):      # uma tabela por clique: as linhas aparecem uma a uma
        q.tabela(90, 262, [50, 170, 180, 330], linhas, tam=17.5, alt=54, fundocab=None, margem=10,
                 alinhs=["d", "e", "d", "e"], passos=[0] + list(range(9)), passo=k, ate=k, grade=None)
    q.linha(90, 316, 820, 316, cor="cinza", esp=1.5)     # régua do cabeçalho
    q.rot(970, 262, 540, "Observações", tam=17.5)
    q.texto(970, 304, 540, [
        f"<b>Linha 2:</b> {id1} é o <i>handle</i> e está no topo.",
        "<b>Linha 4:</b> <i>T</i> no topo poderia ser reduzido por <i>E</i> → <i>T</i>, mas não é <i>handle</i>; "
        "o certo é ler o ∗.",
        "<b>Linha 7:</b> o <i>handle</i> <i>T</i> ∗ <i>F</i> ocupa três posições do topo; todas saem e entra <i>T</i>.",
        {"t": "<b>Linha 8:</b> agora sim <i>T</i> é <i>handle</i>, porque a entrada acabou.", "depois": 26},
        "<cinza>O topo da pilha fica à direita. Como o analisador sabe a diferença entre as linhas 4 e 8? "
        "É o que a análise LR resolve (Parte 5).</cinza>"], tam=15, depois=12)

    # ------------------------------------------------------------------ conflito shift/reduce
    q = d.quadro("Conflito <i>shift/reduce</i>")
    X, Y = 100, 364
    q.texto(X, Y - 122, 1400, "<i>cmd</i> → <b>if</b> <i>expr</i> <b>then</b> <i>cmd</i>  |  <b>if</b> <i>expr</i> "
            "<b>then</b> <i>cmd</i> <b>else</b> <i>cmd</i>  |  <b>outro</b>", tam=15, cor="cinza")
    q.rot(X, Y - 80, 200, "Pilha")
    celulas(q, X, Y - 42, [0, 100, 190, 310, 440, 600],
            ["$ ···", "<b>if</b>", "<i>expr</i>", "<b>then</b>", "<i>cmd</i>"], "acento")
    q.rot(X + 700, Y - 80, 200, "Entrada")
    celulas(q, X + 700, Y - 42, [0, 120, 300], ["<verm><b>else</b></verm>", "··· $"], "cinza")
    q.seta(X + 300, Y + 26, X + 300, Y + 94)
    q.seta(X + 760, Y + 26, X + 900, Y + 94)
    q.cartao(X, Y + 100, 660, "Opção 1: reduzir", "Tratar <b>if</b> <i>expr</i> <b>then</b> <i>cmd</i> como um comando "
             "completo e reduzir para <i>cmd</i>. O <b>else</b> fica para um <b>if</b> mais externo.",
             borda="laranja", cortitulo="laranja", h=220, tamtitulo=17.5, tam=15)
    q.cartao(X + 740, Y + 100, 660, "Opção 2: <i>shift</i>", [
        "Empilhar o <b>else</b> e continuar: ele passa a pertencer a este <b>if</b>, o mais próximo.",
        "<b>É a escolha usual</b>, e dá a árvore preferida da Parte 2."],
        borda="verde", cortitulo="verde", h=220, tamtitulo=17.5, tam=15)
    legenda(q, Y + 350, "O analisador conhece toda a pilha e o próximo <i>token</i>, e mesmo assim não sabe se transfere "
            "ou reduz. Acontece porque a gramática é ambígua: gramáticas ambíguas nunca são LR.")

    # ------------------------------------------------------------------ conflito reduce/reduce
    q = d.quadro("Conflito <i>reduce/reduce</i>")
    X, Y = 90, 371
    y = Y - 125
    y += q.rot(X, y, 460, "Situação", tam=17.5) + 8
    y += q.texto(X, y, 460, "Uma linguagem em que <m>p(i, j)</m> pode ser chamada de procedimento ou acesso a arranjo. "
                 "O léxico devolve <b>id</b> para todos os nomes.", tam=15) + 18
    y += q.gram(X, y, [("cmd", "<b>id</b> ( <i>lista_param</i> )"), ("param", "<verm><b>id</b></verm>"),
                       ("expr", "<b>id</b> ( <i>lista_expr</i> ) | <verm><b>id</b></verm>")], tam=15) + 18
    q.texto(X, y, 460, "O <i>handle</i> é claro (<b>id</b> no topo), mas duas produções têm esse mesmo corpo: "
            "por qual reduzir?", tam=15, cor="cinza")
    q.rot(X + 560, Y - 90, 200, "Pilha")
    celulas(q, X + 560, Y - 52, [0, 110, 195, 270, 370], ["$ ···", "<b>id</b>", "(", "<verm><b>id</b></verm>"], "acento")
    q.rot(X + 1010, Y - 90, 200, "Entrada")
    celulas(q, X + 1010, Y - 52, [0, 65, 140, 205, 380], [",", "<b>id</b>", ")", "··· $"], "cinza")
    q.seta(X + 850, Y + 16, X + 760, Y + 84)
    q.seta(X + 910, Y + 16, X + 1150, Y + 84)
    q.cartao(X + 560, Y + 90, 405, "Reduzir por <i>param</i> → <b>id</b>", "se <m>p</m> for um procedimento",
             borda="laranja", cortitulo="laranja", h=135, tamtitulo=16, tam=15)
    q.cartao(X + 1005, Y + 90, 405, "Reduzir por <i>expr</i> → <b>id</b>", "se <m>p</m> for um arranjo",
             borda="laranja", cortitulo="laranja", h=135, tamtitulo=16, tam=15)
    q.nota(X + 560, Y + 255, 850, [
        {"t": "Solução", "b": True, "cor": "verde", "tam": 17.5},
        "O analisador léxico consulta a tabela de símbolos e devolve <b>procid</b> para nomes de procedimento. "
        "A pilha passa a ter <b>procid</b> ( <b>id</b>, e o símbolo que está <b>dentro</b> da pilha decide a redução."],
        fundo="fverde")

    # ------------------------------------------------------------------ analisadores LR
    q = d.quadro("Analisadores LR")
    X, Y = 100, 243
    letras = [(65, "L", "lê a entrada da esquerda para a direita (<i>left to right</i>)"),
              (540, "R", "constrói uma derivação mais à direita ao contrário (<i>rightmost</i>)"),
              (1015, "<i>k</i>", "usa <i>k</i> símbolos de <i>lookahead</i>; na prática, <i>k</i> = 0 ou <i>k</i> = 1")]
    for x, l, t in letras:
        q.caixa(X + x - 62, Y - 7, 125, 125, l, borda=None, fundo="acento", tam=30, cor="branco", b=True)
        q.texto(X + x + 80, Y - 7, 285, t, tam=15, h=125, vert="m")
    motivos = [(0, 170, "<b>Abrangente:</b> reconhece praticamente todas as construções das linguagens de programação."),
               (475, 170, "<b>Eficiente:</b> é o método <i>shift-reduce</i> sem retrocesso mais geral que se conhece."),
               (0, 355, "<b>Erros cedo:</b> detecta o erro no primeiro <i>token</i> que não pode continuar uma cadeia válida."),
               (475, 355, "<b>Mais que LL:</b> toda gramática LL(<i>k</i>) é LR(<i>k</i>), mas não o contrário.")]
    for x, y, t in motivos:
        q.nota(X + x, Y + y, 440, t, h=160)
    ex, ey = X + 1180, Y + 320
    q.elipse(ex - 220, ey - 155, 440, 310, borda="laranja", fundo="flaranja", esp=1.8)
    q.elipse(ex - 145, ey - 40, 240, 150, "<b>LL(1)</b>", borda="verde", fundo="fverde", esp=1.8, tam=15, cor="verde")
    q.texto(ex - 50, ey - 110, 160, "<b>LR(1)</b>", tam=15, cor="laranja", alinh="c")
    legenda(q, Y + 535, "A desvantagem: montar a tabela à mão é trabalhoso demais. Por isso existem geradores como o "
            "Yacc (Parte 7).")

    # ------------------------------------------------------------------ itens LR(0)
    q = d.quadro("Itens LR(0)")
    X, Y = 90, 334
    q.texto(X, Y - 75, 1360, "Um <b>item</b> é uma produção com um ponto em alguma posição do corpo. O estado do "
            "analisador é um <b>conjunto de itens</b>: ele registra em que ponto de quais produções a análise pode estar.",
            tam=17.5)
    itens = [("", 24, "<i>E</i> + <i>T</i>", 124, "Nada foi visto ainda. Espera-se uma cadeia derivável de <i>E</i> + <i>T</i>."),
             ("<i>E</i>", 56, "+ <i>T</i>", 90, "Já se viu uma cadeia derivável de <i>E</i>. Espera-se um + e depois um <i>T</i>."),
             ("<i>E</i> +", 90, "<i>T</i>", 56, "Já se viu <i>E</i> +. Espera-se uma cadeia derivável de <i>T</i>."),
             ("<i>E</i> + <i>T</i>", 124, "", 24, "Todo o corpo foi visto: pode ser a hora de <b>reduzir</b> por "
              "<i>E</i> → <i>E</i> + <i>T</i>.")]
    for i, (visto, lv, esperado, le, exp) in enumerate(itens):
        y = Y + 75 + 90 * i
        q.texto(X, y - 22, 95, "<i>E</i> →", tam=21.5, h=44, vert="m", passo=i)
        q.caixa(X + 100, y - 31, lv, 62, visto or None, borda=None, fundo="fverde", raio=0, tam=21.5, margem=2, passo=i)
        q.texto(X + 100 + lv + 4, y - 22, 30, "•", tam=24, cor="verm", alinh="c", h=44, vert="m", passo=i)
        q.caixa(X + 100 + lv + 38, y - 31, le, 62, esperado or None, borda=None, fundo="fcinza", raio=0, tam=21.5,
                margem=2, passo=i)
        q.texto(X + 510, y - 16, 900, exp, tam=15, h=32, vert="m", passo=i)
    y = Y + 430
    q.caixa(X, y - 10, 30, 20, borda=None, fundo="fverde", raio=0)
    q.texto(X + 36, y - 15, 290, "já visto (está na pilha)", tam=15, h=30, vert="m")
    q.caixa(X + 330, y - 10, 30, 20, borda=None, fundo="fcinza", raio=0)
    q.texto(X + 366, y - 15, 420, "ainda esperado (virá da entrada)", tam=15, h=30, vert="m")
    q.texto(X + 800, y - 15, 620, "A produção <i>A</i> → ε gera um único item: <i>A</i> → <verm>•</verm>", tam=15,
            cor="cinza", h=30, vert="m")
