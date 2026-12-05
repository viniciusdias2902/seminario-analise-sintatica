"""Gera o .pptx. Uso: python gerar.py [abertura p1 p2 ...]  (sem argumentos: deck completo)."""
import importlib
import sys

from lib import Deck

TODAS = ["abertura", "p1", "p2", "p3", "p4", "p5", "p6", "p7"]
nomes = sys.argv[1:] or TODAS
d = Deck()
for n in nomes:
    importlib.import_module("partes." + n).monta(d)
saida = "saida/" + ("seminario" if nomes == TODAS else "_".join(nomes)) + ".pptx"
print(saida, d.salvar(saida), "slides")
