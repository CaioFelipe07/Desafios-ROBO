"""Regras da grade. O controlador recebe exclusivamente um recorte local."""
import json
from pathlib import Path

DELTA = {"N": (0, 1), "L": (1, 0), "S": (0, -1), "O": (-1, 0)}
PASSO = 1.2
BASE = (0, 0)
INSPECAO_S = 2.0
LIMITE_S = 360.0
LIMITE_MOVIMENTOS = 60


def vizinha(celula, direcao):
    x, y = celula
    dx, dy = DELTA[direcao]
    return x + dx, y + dy


class Mapa:
    def __init__(self, arquivo):
        dados = json.loads(Path(arquivo).read_text())
        self.arestas = {
            frozenset(tuple(c) for c in aresta) for aresta in dados["passagens"]
        }
        self.estacoes = {tuple(c): nome for nome, c in dados["estacoes"].items()}

    def saidas(self, celula):
        return [d for d in DELTA if frozenset((celula, vizinha(celula, d))) in self.arestas]

    def observar(self, celula, rumo, inspecionadas):
        return {
            "celula": celula,
            "rumo": rumo,
            "saidas": self.saidas(celula),
            "estacao": self.estacoes.get(celula),
            "inspecionadas": sorted(inspecionadas),
            "base": BASE,
        }
