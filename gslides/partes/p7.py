"""Parte 7: gramáticas ambíguas e o Yacc."""
import lib

ID = "<b>id</b>"


def monta(d):
    d.abertura(7, "Gramáticas ambíguas e o Yacc", [
        "Uso de gramáticas ambíguas", "Precedência e associatividade",
        "O <i>else</i> vazio em um analisador LR", "Recuperação de erros na análise LR",
        "O gerador Yacc, com exemplos", "Resumo"])

    # ------------------------------------------------------------------ G1 contra G3
    q = d.quadro("Uso de gramáticas ambíguas")
    X, Y = 88, 336          # TikZ (x, y) -> (X + 100x, Y - 100y)

    def P(x, y):
        return X + 100 * x, Y - 100 * y

    def arv(dx, dy, nos, arestas):
        q.arvore({k: (P(v[0] + dx, v[1] + dy) + tuple(v[2:])) for k, v in nos.items()}, arestas,
                 tam=17.5, larg=60, alt=42)

    q.texto(90, 261, 1400, "<b><acento>Gramática <i>G</i><sub>1</sub>, não ambígua</acento></b>   <tam=15>"
            f"<i>E</i> → <i>E</i> + <i>T</i> | <i>T</i>    <i>T</i> → <i>T</i> ∗ <i>F</i> | <i>F</i>    "
            f"<i>F</i> → (<i>E</i>) | {ID}</tam>", tam=17.5)
    arv(.3, 0, {
        "E": (2.2, 0, "<i>E</i>"),
        "E1": (.6, -.75, "<i>E</i>"), "p": (2.2, -.75, "+"), "T": (3.8, -.75, "<i>T</i>"),
        "T1": (.6, -1.5, "<i>T</i>", 0, "verm"), "T2": (3.0, -1.5, "<i>T</i>"), "m": (3.8, -1.5, "∗"),
        "F3": (4.6, -1.5, "<i>F</i>"),
        "F1": (.6, -2.25, "<i>F</i>", 0, "verm"), "F2": (3.0, -2.25, "<i>F</i>", 0, "verm"), "i3": (4.6, -2.25, ID),
        "i1": (.6, -3.0, ID), "i2": (3.0, -3.0, ID)},
        [("E", "E1"), ("E", "p"), ("E", "T"), ("E1", "T1"), ("T1", "F1"), ("F1", "i1"), ("T", "T2"), ("T", "m"),
         ("T", "F3"), ("T2", "F2"), ("F2", "i2"), ("F3", "i3")])
    q.texto(90, 668, 620, "8 reduções; 3 delas só trocam um<br>não-terminal por outro (<i>E</i> → <i>T</i>, "
            "<i>T</i> → <i>F</i>)", tam=15, cor="verm")
    q.linha(*P(6.6, .2), *P(6.6, -4.4), cor="claro", esp=1.5)

    q.texto(P(7.0, 0)[0], 316, 720, "<b><acento>Gramática <i>G</i><sub>3</sub>, ambígua</acento></b>   <tam=15>"
            f"<i>E</i> → <i>E</i> + <i>E</i> | <i>E</i> ∗ <i>E</i> | (<i>E</i>) | {ID}</tam>", tam=17.5)
    arv(7.2, -.35, {
        "E": (1.6, 0, "<i>E</i>"),
        "E1": (.4, -.75, "<i>E</i>"), "p": (1.6, -.75, "+"), "E2": (2.8, -.75, "<i>E</i>"),
        "i1": (.4, -1.5, ID), "E3": (2.0, -1.5, "<i>E</i>"), "m": (2.8, -1.5, "∗"), "E4": (3.6, -1.5, "<i>E</i>"),
        "i2": (2.0, -2.25, ID), "i3": (3.6, -2.25, ID)},
        [("E", "E1"), ("E", "p"), ("E", "E2"), ("E1", "i1"), ("E2", "E3"), ("E2", "m"), ("E2", "E4"),
         ("E3", "i2"), ("E4", "i3")])
    q.texto(1228, 366, 282, ["<b>Mais curta e natural.</b>", "<b>Menos reduções:</b> 5 em vez de 8.",
                             "<b>Flexível:</b> muda-se a precedência sem tocar nas produções."], tam=15, depois=10)
    q.nota(P(7.0, 0)[0], 650, 722, "<b>Custo:</b> a tabela LR tem conflitos. Eles são resolvidos com regras de "
           "<b>precedência</b> e <b>associatividade</b>, que escolhem uma única árvore.", tam=15, fundo="flaranja")

    # ------------------------------------------------------------------ precedência e associatividade
    q = d.quadro("Precedência e associatividade na solução de conflitos")
    X, Y = 119, 341
    PT = "<verm>•</verm>"

    def estado(x, y, w, h, n, itens):
        q.texto(x, y - 38, 80, f"<b><i>I</i><sub>{n}</sub></b>", tam=13.5, cor="acento")
        q.caixa(x, y, w, h, itens, borda="acento", esp=1.3, raio=4, tam=17, alinh="e", margem=(12, 6, 8, 6),
                depois=0)

    estado(X, Y - 30, 256, 126, 7, [f"<i>E</i> → <i>E</i> + <i>E</i> {PT}", f"<i>E</i> → <i>E</i> {PT} + <i>E</i>",
                                    f"<i>E</i> → <i>E</i> {PT} ∗ <i>E</i>"])
    estado(X, Y + 220, 256, 126, 8, [f"<i>E</i> → <i>E</i> ∗ <i>E</i> {PT}", f"<i>E</i> → <i>E</i> {PT} + <i>E</i>",
                                     f"<i>E</i> → <i>E</i> {PT} ∗ <i>E</i>"])
    q.texto(X + 390, Y - 90, 470, "próximo <i>token</i>: +", tam=15, cor="acento", b=True, alinh="c")
    q.texto(X + 890, Y - 90, 470, "próximo <i>token</i>: ∗", tam=15, cor="acento", b=True, alinh="c")
    q.texto(X + 262, Y + 32, 113, ["pilha", "<i>⋯ E + E</i>"], tam=15, cor="acento", b=True, alinh="d", depois=0)
    q.texto(X + 262, Y + 272, 113, ["pilha", "<i>⋯ E ∗ E</i>"], tam=15, cor="acento", b=True, alinh="d", depois=0)

    def dec(x, y, acao, cor, motivo, exemplo, passo):
        q.cartao(X + 100 * x, Y - 100 * y, 470, acao, [motivo, {"t": exemplo, "cor": "cinza"}], borda=cor,
                 cortitulo=cor, tam=15, tamtitulo=17.5, h=211, margem=18, passo=passo)

    dec(3.9, .45, "Reduz", "acento", "+ é associativo à esquerda: o primeiro + se resolve antes.",
        f"{ID} + {ID} + {ID} = ({ID} + {ID}) + {ID}", 0)
    dec(8.9, .45, "<i>Shift</i>", "laranja", "∗ tem precedência maior que +: o ∗ precisa ser reduzido primeiro.",
        f"{ID} + {ID} ∗ {ID} = {ID} + ({ID} ∗ {ID})", 1)
    dec(3.9, -1.95, "Reduz", "acento", "∗ tem precedência maior que +.",
        f"{ID} ∗ {ID} + {ID} = ({ID} ∗ {ID}) + {ID}", 2)
    dec(8.9, -1.95, "Reduz", "acento", "∗ é associativo à esquerda.",
        f"{ID} ∗ {ID} ∗ {ID} = ({ID} ∗ {ID}) ∗ {ID}", 3)
    q.texto(90, 783, 1420, "Cada estado tem um item completo (reduzir) e itens com o ponto antes de + e ∗ "
            "(<i>shift</i>): a regra escolhe uma ação só.", tam=15, cor="cinza")

    # ------------------------------------------------------------------ else vazio
    q = d.quadro("O <i>else</i> vazio em um analisador LR")
    q.texto(90, 264, 568, "<b><acento>Gramática</acento></b>  <tam=15><cinza><i>i</i>: if expr then   <i>e</i>: else   "
            "<i>a</i>: outros</cinza></tam>", tam=17.5)
    q.tabela(90, 308, [58, 52, 220], [
        ["", "<i>S</i>′", "→  <i>S</i>"],
        ["(1)", "<i>S</i>", "→  <i>i S e S</i>"],
        ["(2)", "<i>S</i>", "→  <i>i S</i>"],
        ["(3)", "<i>S</i>", "→  <i>a</i>"]], tam=17.5, alt=39, cab=0, grade=None, alinhs=["e", "d", "e"], margem=4)
    q.texto(94, 488, 80, "<b><i>I</i><sub>4</sub></b>", tam=13.5, cor="acento")
    q.caixa(94, 526, 240, 88, [f"<i>S</i> → <i>i S</i> {PT} <i>e S</i>", f"<i>S</i> → <i>i S</i> {PT}"],
            borda="acento", esp=1.3, raio=4, tam=17, alinh="e", margem=(12, 6, 8, 6), depois=0)
    q.texto(362, 500, 296, "Com <i>e</i> na entrada:<br><i>shift</i> (1º item) ou reduz por <i>S</i> → <i>iS</i>, "
            "pois <i>e</i> está em FOLLOW(<i>S</i>)?", tam=15)
    q.texto(90, 692, 568, "<b><verde>Resolução: <i>shift</i>.</verde></b> O <b>else</b> fica com o <b>then</b> mais "
            "próximo, como as linguagens exigem.", tam=15)

    def sh(n):
        return f"<laranja><i>shift</i> {n}</laranja>"

    def rdz(p):
        return f"<acento>reduz por {p}</acento>"

    Sa, SiSeS, SiS = "<i>S</i> → <i>a</i>", "<i>S</i> → <i>iSeS</i>", "<i>S</i> → <i>iS</i>"
    dados = [
        ("0", "", "<i>i i a e a</i> $", sh(2)),
        ("0 2", "<i>i</i>", "<i>i a e a</i> $", sh(2)),
        ("0 2 2", "<i>i i</i>", "<i>a e a</i> $", sh(3)),
        ("0 2 2 3", "<i>i i a</i>", "<i>e a</i> $", rdz(Sa)),
        ("0 2 2 4", "<i>i i S</i>", "<i>e a</i> $", sh(5) + "  <verde><b>conflito resolvido</b></verde>"),
        ("0 2 2 4 5", "<i>i i S e</i>", "<i>a</i> $", sh(3)),
        ("0 2 2 4 5 3", "<i>i i S e a</i>", "$", rdz(Sa)),
        ("0 2 2 4 5 6", "<i>i i S e S</i>", "$", rdz(SiSeS)),
        ("0 2 4", "<i>i S</i>", "$", rdz(SiS)),
        ("0 1", "<i>S</i>", "$", "<verde><b>aceita</b></verde>")]
    linhas = [["", {"t": "Pilha", "b": True}, {"t": "Símbolos", "b": True}, {"t": "Entrada", "b": True},
               {"t": "Ação", "b": True}]]
    for i, r in enumerate(dados):
        l = [{"t": str(i + 1), "cor": "cinza"}] + [{"t": c} for c in r]
        if i == 4:
            for c in l:
                c["fundo"] = "fverde"
        linhas.append(l)
    q.tabela(700, 264, [42, 150, 145, 120, 353], linhas, tam=15, alt=36, cab=1, grade="h", fundocab=None,
             alinhs=["d", "e", "e", "d", "e"])
    q.texto(700, 682, 810, "Entrada <i>i i a e a</i>: <b>if</b> … <b>then if</b> … <b>then</b> <i>a</i> <b>else</b> "
            "<i>a</i>. Na linha 8, o <i>e</i> é reduzido junto com o segundo <i>i</i>: o <b>else</b> ficou com o "
            "<b>if</b> de dentro. Na linha 9, com $, o estado 4 reduz normalmente.", tam=15, cor="cinza")

    # ------------------------------------------------------------------ recuperação de erros
    q = d.quadro("Recuperação de erros na análise LR")
    X, Y = 125, 327

    def fita(x, cels, passo):
        """Fita de células: tabela de uma linha; c = 1 (riscada, vermelha) ou 2 (verde)."""
        fundo = {0: None, 1: "fverm", 2: "fverde"}
        q.tabela(x, Y - 5, [80] * len(cels), [[{"t": t, "fundo": fundo[c]} for t, c in cels]], tam=15, alt=60,
                 cab=0, grade="tudo", passo=passo)
        for i, (_, c) in enumerate(cels):
            if c == 1:
                q.linha(x + 80 * i + 15, Y + 45, x + 80 * i + 65, Y + 5, cor="verm", esp=1.8, passo=passo)

    q.texto(X, Y - 85, 1380, "<b><acento>Modo pânico</acento></b>  <tam=15>o erro aparece quando ACTION[topo, "
            "<i>token</i>] está vazia</tam>", tam=17.5)
    q.texto(X, Y - 39, 200, "pilha", tam=15, cor="acento", b=True)
    fita(X, [("<i>s</i><sub>0</sub>", 0), ("⋯", 0), ("<i>s</i>", 2), ("⋯", 1), ("<i>s<sub>m</sub></i>", 1)], 0)
    q.texto(X, Y + 68, 420, "<b>1.</b> Desempilha até achar um estado <i>s</i> com GOTO para algum não-terminal "
            "<i>A</i> (expressão, comando, bloco).", tam=15)
    q.texto(X + 500, Y - 39, 200, "entrada", tam=15, cor="acento", b=True, passo=1)
    fita(X + 500, [("·", 1), ("·", 1), ("·", 1), ("<i>a</i>", 2), ("⋯", 0), ("$", 0)], 1)
    q.texto(X + 500, Y + 68, 440, "<b>2.</b> Descarta <i>tokens</i> até achar um <i>a</i> que possa vir depois de "
            "<i>A</i> (por exemplo <m>;</m> ou <m>}</m>).", tam=15, passo=1)
    q.texto(X + 1040, Y - 10, 345, [
        "<b>3.</b> Empilha GOTO(<i>s</i>, <i>A</i>) e continua, como se tivesse reconhecido um <i>A</i>.",
        {"t": "O trecho com erro é tratado como um <i>A</i> mal formado e pulado.", "cor": "cinza"}],
        tam=15, depois=10, passo=2)
    q.linha(X, 540, 1510, 540, cor="claro", esp=1.5, passo=2)

    q.texto(X, 552, 1380, "<b><acento>Nível de frase</acento></b>  <tam=15>cada célula vazia da tabela aponta para "
            "uma rotina de erro</tam>", tam=17.5)
    rotinas = [("e1", "falta operando", f"Esperava {ID} ou ( e veio +, ∗ ou $. Empilha o estado de um {ID} fictício."),
               ("e2", ") sobrando", "Veio ) sem abertura. Remove o ) da entrada."),
               ("e3", "falta operador", f"Esperava operador e veio {ID} ou (. Empilha o estado de um +."),
               ("e4", "falta fechar", "A entrada acabou com ( aberto. Empilha o estado de um ).")]
    for i, (e, t, txt) in enumerate(rotinas):
        q.nota(X + 353 * i, 612, 320, [f"<b><acento><tam=17.5>{e}</tam></acento>  {t}</b>", txt], tam=15, h=195)

    # ------------------------------------------------------------------ Yacc
    q = d.quadro("O gerador de analisadores Yacc")
    X, Y = 32, 299
    xa, xb, xc, xd = X + 60, X + 360, X + 640, X + 960      # seta entra, caixa, caixa, seta sai

    def etapa(k, caixa_kw, texto, esq, dir_, baixo=None):
        y = Y + 170 * k
        q.caixa(xb, y - 50, xc - xb, 100, texto, tam=17.5, passo=k, **caixa_kw)
        q.seta(xa, y, xb - 2, y, passo=k)
        q.seta(xc + 2, y, xd, y, passo=k)
        q.texto(xa, y - 36, xb - xa - 10, esq, tam=15, alinh="c", passo=k)
        q.texto(xc, y - 36, xd - xc - 10, dir_, tam=15, alinh="c", passo=k)
        if baixo:
            q.texto(xa, y + 6, xb - xa - 10, baixo, tam=15, alinh="c", passo=k)

    etapa(0, dict(borda="acento", fundo="acento", cor="branco", b=True), "Yacc",
          "<cinza>especificação</cinza>", "<tam=14><m>y.tab.c</m></tam>", "<tam=14><m>translate.y</m></tam>")
    etapa(1, dict(borda="acento", b=True), "Compilador C", "<tam=14><m>y.tab.c</m></tam>",
          "<tam=14><m>a.out</m></tam>")
    etapa(2, dict(borda="verde"), "<m>a.out</m>", "<cinza>entrada</cinza>", "<cinza>saída</cinza>")
    q.texto(X + 1020, Y - 50, 400, [
        {"t": "O que é", "b": True, "cor": "acento", "tam": 17.5, "depois": 6},
        {"t": "<i>Yet another compiler-compiler</i>: recebe uma gramática com ações em C e gera um analisador "
              "<b>LALR</b>, em C.", "depois": 20},
        {"t": "Comandos", "b": True, "cor": "acento", "tam": 17.5, "depois": 6},
        {"t": "<m>yacc translate.y<br>cc y.tab.c -ly</m>", "tam": 14, "depois": 20},
        {"t": "<m>y.tab.c</m> contém a tabela LALR e o programa de análise LR da Parte 5. <m>-ly</m> liga a "
              "biblioteca do Yacc. O Bison é a versão livre mais usada hoje.", "cor": "cinza"}], tam=15)

    # ------------------------------------------------------------------ estrutura de um programa Yacc
    q = d.quadro("Estrutura de um programa Yacc")
    q.codigo(90, 262, 830, r"""
%{
<p>#include &lt;ctype.h&gt;</p>
%}
<p>%token</p> <n>DIGIT</n>
<p>%%</p>
line   : expr <s>'\n'</s>        { <f>printf</f>(<s>"%d\n"</s>, <v>$1</v>); } ;
expr   : expr <s>'+'</s> term    { <v>$$</v> = <v>$1</v> + <v>$3</v>; }
       | term ;
term   : term <s>'*'</s> factor  { <v>$$</v> = <v>$1</v> * <v>$3</v>; }
       | factor ;
factor : <s>'('</s> expr <s>')'</s>     { <v>$$</v> = <v>$2</v>; }
       | <n>DIGIT</n> ;
<p>%%</p>
<f>yylex</f>() {
  <t>int</t> c = <f>getchar</f>();
  <k>if</k> (<f>isdigit</f>(c)) { <v>yylval</v> = c - <s>'0'</s>; <k>return</k> <n>DIGIT</n>; }
  <k>return</k> c;
}
""", tam=13.5, numeros=True, esp=1.04)

    def cab(t, linhas=None):
        return {"t": f"<b><acento><tam=17.5>{t}</tam></acento></b>" + (f"  <cinza>{linhas}</cinza>" if linhas else ""),
                "depois": 4}

    q.texto(945, 266, 565, [
        cab("1. Declarações", "linhas 1 a 4"),
        {"t": "Código C copiado como está (entre <m>%{</m> e <m>%}</m>) e os <i>tokens</i> da gramática "
              "(<m>%token</m>).", "depois": 24},
        cab("2. Regras de tradução", "linhas 6 a 12"),
        {"t": "Cada produção com a sua ação semântica entre chaves. É a gramática <i>G</i><sub>1</sub>, com "
              "<m>DIGIT</m> no lugar de <b>id</b>. Caracteres entre aspas simples são terminais.", "depois": 24},
        cab("3. Rotinas de suporte em C", "linhas 14 a 18"),
        {"t": "No mínimo o analisador léxico <m>yylex()</m>: devolve o próximo <i>token</i> e deixa o valor dele "
              "em <m>yylval</m>.", "depois": 24},
        {"t": "Calculadora de mesa. As partes são separadas por <m>%%</m> (linhas 5 e 13).", "cor": "cinza"}],
        tam=15)

    # ------------------------------------------------------------------ ações semânticas
    q = d.quadro("Ações semânticas: <m>$$</m> e <m>$1</m>, <m>$2</m>, <m>$3</m>")
    X, Y = 89, 312

    def P(x, y):
        return X + 100 * x, Y - 100 * y

    # Anatomia da regra: uma linha em fonte mono (15 pt = 15 px por caractere) e colchetes por coluna.
    C = 15
    q.texto(90, Y - 16, 640, "<m>expr : expr '+' term  { $$ = $1 + $3; }</m>", tam=15)
    for c0, c1, rot, cor in [(0, 4, "$$", "verm"), (7, 11, "$1", "acento"), (12, 15, "$2", "cinza"),
                             (16, 20, "$3", "acento")]:
        xa, xb = 90 + c0 * C, 90 + c1 * C
        q.poli([(xa, Y + 16), (xa, Y + 28), (xb, Y + 28), (xb, Y + 16)], cor=cor, esp=1.6)
        q.texto((xa + xb) / 2 - 30, Y + 34, 60, f"<m>{rot}</m>", tam=15, cor=cor, alinh="c")
    q.texto(90, Y + 100, 570, [
        "<m>$$</m> é o valor do não-terminal da cabeça. <m>$i</m> é o valor do <i>i</i>-ésimo símbolo do corpo.",
        "A ação é executada no momento em que o analisador <b>reduz</b> por essa produção: os valores <m>$i</m> "
        "já estão na pilha, junto com os estados.",
        {"t": "Sem ação, o padrão é <m>$$ = $1</m>, como em <m>expr : term</m>.", "cor": "cinza"}], tam=15, depois=10)
    q.linha(*P(6.6, .5), *P(6.6, -4.6), cor="claro", esp=1.5)

    q.texto(P(7.0, 0)[0], Y - 50, 700, "Entrada <m>2+3*4</m>: valores de baixo para cima", tam=17.5, cor="acento",
            b=True)
    # nome: (x, y, rótulo, valor, passo do valor)
    nos = {"L": (2.6, 0, "line", None, 0), "E": (2.6, -.7, "expr", "14", 5),
           "E1": (.6, -1.4, "expr", "2", 1), "p": (2.6, -1.4, "+", None, 0), "T": (4.6, -1.4, "term", "12", 4),
           "T1": (.6, -2.1, "term", "2", 1), "T2": (3.4, -2.1, "term", "3", 2), "m": (4.6, -2.1, "*", None, 0),
           "F3": (5.8, -2.1, "factor", "4", 3),
           "F1": (.6, -2.8, "factor", "2", 1), "F2": (3.4, -2.8, "factor", "3", 2), "D3": (5.8, -2.8, "DIGIT", "4", 0),
           "D1": (.6, -3.5, "DIGIT", "2", 0), "D2": (3.4, -3.5, "DIGIT", "3", 0)}
    pos = {k: P(7.2 + v[0], -.35 + v[1]) for k, v in nos.items()}
    q.arvore({k: (pos[k][0], pos[k][1], v[2]) for k, v in nos.items()},
             [("L", "E"), ("E", "E1"), ("E", "p"), ("E", "T"), ("E1", "T1"), ("T1", "F1"), ("F1", "D1"), ("T", "T2"),
              ("T", "m"), ("T", "F3"), ("T2", "F2"), ("F2", "D2"), ("F3", "D3")], tam=15, larg=80, alt=38)
    for k, v in nos.items():
        if v[3]:
            lx = lib.largura_texto(v[2], 15)
            q.texto(pos[k][0] + lx / 2 + 5, pos[k][1] - 14, 44, v[3], tam=15, cor="verm", b=True, passo=v[4],
                    h=28, vert="m")
    q.texto(P(7.0, 0)[0], Y + 412, 700, "Em vermelho: o valor guardado para cada nó. Ao reduzir para <m>line</m>, "
            "a ação imprime 14.", tam=15, cor="cinza")

    # ------------------------------------------------------------------ Yacc com gramática ambígua
    q = d.quadro("Yacc com gramática ambígua: <m>%left</m>, <m>%right</m> e <m>%prec</m>")
    q.codigo(90, 262, 760, r"""
<p>%token</p> <n>NUMBER</n>
<p>%left</p> <s>'+'</s> <s>'-'</s>
<p>%left</p> <s>'*'</s> <s>'/'</s>
<p>%right</p> <n>UMINUS</n>
<p>%%</p>
lines : lines expr <s>'\n'</s>  { <f>printf</f>(<s>"%g\n"</s>, <v>$2</v>); }
      | lines <s>'\n'</s>
      | <c>/* vazio */</c>
      ;
expr  : expr <s>'+'</s> expr    { <v>$$</v> = <v>$1</v> + <v>$3</v>; }
      | expr <s>'-'</s> expr    { <v>$$</v> = <v>$1</v> - <v>$3</v>; }
      | expr <s>'*'</s> expr    { <v>$$</v> = <v>$1</v> * <v>$3</v>; }
      | expr <s>'/'</s> expr    { <v>$$</v> = <v>$1</v> / <v>$3</v>; }
      | <s>'('</s> expr <s>')'</s>     { <v>$$</v> = <v>$2</v>; }
      | <s>'-'</s> expr <p>%prec</p> <n>UMINUS</n>  { <v>$$</v> = - <v>$2</v>; }
      | <n>NUMBER</n>
      ;
""", tam=13.5, numeros=True)
    q.texto(885, 266, 625, [
        cab("Declarando precedência", "linhas 2 a 4"),
        {"t": "Cada linha é um nível; as de baixo têm precedência <b>maior</b>. <m>%left</m> e <m>%right</m> dão a "
              "associatividade.", "depois": 16},
        cab("Como o Yacc decide um <i>shift/reduce</i>"),
        {"t": "Compara a produção a reduzir (precedência do seu último terminal) com o próximo <i>token</i>:",
         "depois": 4},
        {"t": "<b>reduz</b> se a produção tem precedência maior, ou igual com <m>%left</m>; <b><i>shift</i></b> "
              "nos demais casos.", "depois": 16},
        cab("<m>%prec</m>", "linha 15"),
        {"t": "O menos unário usa o caractere do binário; <m>%prec UMINUS</m> dá a essa produção a precedência "
              "mais alta.", "depois": 16},
        {"t": "Sem declarações: <i>shift</i> no <i>shift/reduce</i>; primeira produção listada no "
              "<i>reduce/reduce</i>.", "cor": "cinza"}], tam=15)

    # ------------------------------------------------------------------ Yacc com Lex e erros
    q = d.quadro("Yacc com Lex e recuperação de erros")
    xe, xd, w, wd = 90, 785, 650, 725
    q.rot(xe, 250, w, "O analisador léxico feito pelo Lex", tam=17.5)
    y = 294 + q.codigo(xe, 294, w, r"""
number  [0-9]+\.?|[0-9]*\.[0-9]+
<p>%%</p>
[ ]       { <c>/* ignora espaços */</c> }
{number}  { <f>sscanf</f>(<v>yytext</v>, <s>"%lf"</s>, &amp;<v>yylval</v>);
            <k>return</k> <n>NUMBER</n>; }
\n|.      { <k>return</k> <v>yytext</v>[0]; }
""", tam=13) + 12
    y += q.texto(xe, y, w, "O Lex gera <m>lex.yy.c</m> com a função <m>yylex()</m>. Na terceira parte do arquivo "
                 "Yacc entra <m>#include \"lex.yy.c\"</m>.", tam=15) + 10
    y += q.texto(xe, y, w, "<m>lex first.l; yacc second.y; cc y.tab.c -ly -ll</m>", tam=13.5) + 44
    q.caixa(150, y, 150, 56, "<m>yylex()</m>", borda="acento", tam=15)
    q.caixa(540, y, 170, 56, "<m>yyparse()</m>", borda="acento", fundo="acento", cor="branco", tam=15)
    q.seta(302, y + 16, 538, y + 16)
    q.seta(538, y + 40, 302, y + 40)
    q.texto(300, y - 18, 240, "<cinza><i>token</i>, <m>yylval</m></cinza>", tam=15, alinh="c")

    q.rot(xd, 250, wd, "Produções de erro", tam=17.5)
    y = 294 + q.codigo(xd, 294, wd, r"""
lines : lines expr <s>'\n'</s>  { <f>printf</f>(<s>"%g\n"</s>, <v>$2</v>); }
      | lines <s>'\n'</s>
      | <c>/* vazio */</c>
      | <e>error '\n'</e>  { <f>yyerror</f>(<s>"redigite a linha:"</s>);
                      <v>yyerrok</v>; }
      ;
""", tam=13) + 12
    q.texto(xd, y, wd, [
        "<m>error</m> é uma palavra reservada do Yacc. Ao encontrar um erro de sintaxe, o analisador:",
        "<b>1.</b> desempilha estados até achar um que tenha um item com o ponto antes de <m>error</m>;",
        "<b>2.</b> transfere o <i>token</i> fictício <m>error</m> para a pilha;",
        "<b>3.</b> descarta entrada até poder continuar (aqui, até o <m>'\\n'</m>);",
        "<b>4.</b> reduz pela produção de erro e executa a ação. <m>yyerrok</m> volta ao modo normal. É o modo "
        "pânico, com o sincronismo escolhido por quem escreve a gramática."], tam=15, esp=1.0, depois=6)

    # ------------------------------------------------------------------ resumo
    q = d.quadro("Resumo")
    X, Y = 90, 437
    W = 280

    def bloco(cx, cy, h, parte, titulo, sub, borda):
        x, y = X + 100 * cx - W / 2, Y - 100 * cy - h / 2
        q.caixa(x, y, W, h, [f"<b>{titulo}</b>", sub], borda=borda, tam=15, margem=8, depois=0, espl=1.0)
        q.caixa(x, y - 27, lib.largura_texto(parte, 12, b=True) + 16, 23, parte, borda=None, fundo="cinza",
                cor="branco", tam=12, b=True, raio=3, margem=0)
        return x, y

    bloco(1.45, 0, 150, "Parte 1", "Gramática livre de contexto", "derivações, árvores, ambiguidade", "acento")
    bloco(5.25, 0, 150, "Parte 2", "Ajustes na gramática", "recursão à esquerda, fatoração", "acento")
    bloco(9.05, 1.0, 135, "Parte 3", "Descendente LL(1)", "FIRST, FOLLOW, tabela preditiva", "verde")
    bloco(9.05, -1.0, 135, "Parte 4", "Ascendente", "<i>handles</i>, <i>shift-reduce</i>", "laranja")
    bloco(12.75, -1.0, 135, "Partes 5 e 6", "LR", "SLR, LALR, LR(1) canônico", "laranja")
    bloco(12.75, -3.0, 150, "Parte 7", "Yacc", "gera a tabela LALR e aceita gramáticas ambíguas", "verm")
    xg, xa1, xa2, xl, xs2, xr = X + 285, X + 385, X + 665, X + 765, X + 1045, X + 1135
    q.seta(xg + 2, Y, xa1 - 2, Y)
    q.poli([(xa2 + 2, Y), (xa2 + 42, Y), (xa2 + 42, Y - 100), (xl - 2, Y - 100)], seta=True)
    q.poli([(xa2 + 42, Y), (xa2 + 42, Y + 100), (xl - 2, Y + 100)], seta=True)
    q.seta(xs2 + 2, Y + 100, xr - 2, Y + 100)
    q.seta(X + 1275, Y + 169, X + 1275, Y + 223)
    q.lista(90, 647, 1060, [
        "O analisador sintático verifica a estrutura e constrói a árvore de derivação.",
        "Descendentes: partem da raiz; pedem gramática fatorada e sem recursão à esquerda.",
        "Ascendentes: reduzem <i>handles</i> a partir das folhas; o LR usa estados e <i>lookahead</i>.",
        "SLR, LALR e LR(1): mesmo programa, tabelas diferentes (tamanho contra alcance)."], tam=15)

    # ------------------------------------------------------------------ referência
    q = d.quadro("Referência", parte="")
    q.imagem("/img/capa_livro.jpg", 90, 290, h=450)
    q.texto(510, 296, 960, "AHO, Alfred V.; LAM, Monica S.; SETHI, Ravi; ULLMAN, Jeffrey D. <b>Compiladores</b>: "
            "princípios, técnicas e ferramentas. 2. ed. São Paulo: Pearson Addison-Wesley, 2008.", tam=17.5)
    q.texto(510, 452, 960, "Livro usado como base do seminário (capítulo 4). As gramáticas e os exemplos seguem a "
            "notação do livro.", tam=15, cor="cinza")
    q.texto(510, 590, 960, "Perguntas?", tam=34, b=True)
    q.caixa(510, 690, 130, 8, borda=None, fundo="acento", raio=0)
