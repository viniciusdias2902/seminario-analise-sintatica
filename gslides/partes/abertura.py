"""Capa, roteiro e mapa dos métodos."""

GRUPO = [
    ("Francisco Tiago Freitas Lima", "franciscolima2004@aluno.uespi.br"),
    ("João Marcello Machado Braz", "joaobraz@aluno.uespi.br"),
    ("Maria Rita Lustosa da Silva Nascimento", "marianascimneto@aluno.uespi.br"),
    ("Olímpio de Carvalho Andrade", "olimpioandrade@aluno.uespi.br"),
    ("Pedro Gabryel Araújo do Nascimento", "pedronascimento2005@aluno.uespi.br"),
    ("Vinícius Magalhães Dias", "viniciusdias@aluno.uespi.br"),
    ("Wellyson dos Santos Silva", "wellysonsilva@aluno.uespi.br"),
]


def monta(d):
    # ---------------------------------------------------------------- capa
    q = d.livre()
    q.imagem("/img/uespi.png", 90, 105, h=100)
    q.texto(180, 110, 700, ["Universidade Estadual do Piauí", "Bacharelado em Ciência da Computação",
                            "Seminário da disciplina de Compiladores"], tam=15, cor="cinza", depois=2, h=90, vert="m")
    q.texto(90, 240, 920, "Análise sintática", tam=34, b=True)
    q.texto(90, 310, 900, "Gramáticas livres de contexto, análise descendente, análise ascendente e geradores "
            "de analisadores", tam=19, cor="cinza")
    q.caixa(90, 398, 130, 8, borda=None, fundo="acento", raio=0)
    q.tabela(90, 428, [490, 440], [[{"t": n, "b": True}, {"t": e, "cor": "cinza"}] for n, e in GRUPO],
             tam=14, alt=31, cab=0, grade=None, alinh="e", margem=0)
    q.texto(90, 668, 900, "Professora responsável pela disciplina", tam=15, cor="cinza")
    q.texto(90, 696, 900, "Dra. Cornélia Janayna Pereira Passarinho", tam=15, b=True)
    q.imagem("/img/capa_compiladores.png", 1045, 256, w=465)

    # ---------------------------------------------------------------- roteiro
    q = d.quadro("Roteiro do seminário", parte="")
    partes = [("Introdução e gramáticas livres de contexto", "acento"), ("Escrevendo uma gramática", "acento"),
              ("Análise descendente", "verde"), ("Análise ascendente", "laranja"),
              ("Análise LR simples: SLR", "laranja"), ("LR(1) canônico e LALR", "laranja"),
              ("Gramáticas ambíguas e Yacc", "verm")]
    x0, y0, passo, larg = 128, 330, 195, 175
    for i, (t, c) in enumerate(partes):
        x = x0 + i * passo
        q.caixa(x, y0, larg, 260, borda=c, esp=1.8, raio=0)
        q.caixa(x, y0, larg, 62, f"Parte {i + 1}", borda=c, fundo=c, cor="branco", tam=17, b=True, raio=0)
        q.texto(x + 10, y0 + 84, larg - 20, t, tam=15, b=True, alinh="c")
    for a, b, t, c in [(0, 1, "Gramáticas", "acento"), (2, 2, "Descendente", "verde"),
                       (3, 5, "Ascendente", "laranja"), (6, 6, "Geradores", "verm")]:
        xa, xb = x0 + a * passo, x0 + b * passo + larg
        q.poli([(xa, y0 - 25), (xa, y0 - 40), (xb, y0 - 40), (xb, y0 - 25)], cor=c, esp=1.8)
        q.texto(xa, y0 - 72, xb - xa, t, tam=15, cor=c, b=True, alinh="c")
    q.seta(x0, y0 + 305, x0 + 6 * passo + larg, y0 + 305, cor="cinza")
    q.texto(x0, y0 + 318, 400, "ordem de apresentação", tam=15, cor="cinza")

    # ---------------------------------------------------------------- mapa
    q = d.quadro("Mapa dos métodos de análise sintática", parte="")
    X, Y = 110, 235   # origem: TikZ (0, 0) -> (X, Y); 1 cm = 100 px

    def no(cx, cy, w, h, pars, **kw):
        q.caixa(X + cx * 100 - w / 2, Y - cy * 100 - h / 2, w, h, pars, **kw)

    def folha(cx, cy, t):
        no(cx, cy, 260, 80, t, borda=None, fundo="fcinza", tam=15)

    no(6.7, 0, 330, 80, "Análise sintática", fundo="acento", cor="branco", b=True, tam=17.5)
    no(2.4, -1.4, 350, 92, ["<b>Descendente</b>", {"t": "da raiz para as folhas", "tam": 15}], borda="verde", tam=17.5)
    no(9.9, -1.4, 350, 92, ["<b>Ascendente</b>", {"t": "das folhas para a raiz", "tam": 15}], borda="laranja", tam=17.5)
    folha(1.0, -2.9, "Descida recursiva<br>(com retrocesso)")
    folha(3.8, -2.9, "Preditiva LL(1)<br>(com tabela)")
    folha(9.9, -2.9, "<i>Shift-reduce</i>")
    folha(7.1, -4.3, "SLR")
    folha(9.9, -4.3, "LALR")
    folha(12.7, -4.3, "LR(1) canônico")

    def P(cx, cy):
        return X + cx * 100, Y - cy * 100

    # raiz -> grupos (cotovelos)
    q.poli([P(5.05, 0), P(2.4, 0), P(2.4, -0.94)], seta=True)
    q.poli([P(8.35, 0), P(9.9, 0), P(9.9, -0.94)], seta=True)
    q.seta(*P(2.0, -1.86), *P(1.2, -2.5)); q.seta(*P(2.8, -1.86), *P(3.6, -2.5))
    q.seta(*P(9.9, -1.86), *P(9.9, -2.5))
    q.seta(*P(9.3, -3.3), *P(7.6, -3.9)); q.seta(*P(9.9, -3.3), *P(9.9, -3.9)); q.seta(*P(10.5, -3.3), *P(12.2, -3.9))
    q.texto(X + 140, Y + 345, 200, "Parte 3", tam=15, cor="cinza", alinh="c")
    q.texto(X + 1130, Y + 277, 120, "Parte 4", tam=15, cor="cinza")
    q.texto(X + 440, Y + 417, 130, "Parte 5", tam=15, cor="cinza", alinh="d")
    q.texto(X + 1215, Y + 335, 120, "Parte 6", tam=15, cor="cinza")
    q.seta(X + 600, Y + 492, X + 1380, Y + 492, cor="cinza", esp=1.2)
    q.texto(X + 600, Y + 500, 780, "mais gramáticas aceitas, tabelas maiores", tam=15, cor="cinza", alinh="c")
    q.texto(90, Y + 400, 450, "Os dois grupos leem a entrada da esquerda para a direita. O Yacc (Parte 7) gera "
            "um analisador LALR.", tam=15, cor="cinza")
