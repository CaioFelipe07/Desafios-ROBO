"""Complete as funções e o gerenciador. Execute ensaios no modo grade."""
from infra.grade import vizinha


def escolher_saida_nova(celula, saidas, visitadas):
    """Primeiro passo pronto: retorna uma direção inédita ou None."""
    for direcao in saidas:
        if vizinha(celula, direcao) not in visitadas:
            return direcao
    return None


def direcao_para(celula, destino, saidas):
    """TODO: descubra a direção livre que leva a uma célula vizinha."""
    return None


def precisa_inspecionar(estacao, inspecionadas):
    """TODO: reconheça uma estação que ainda não foi inspecionada."""
    return False


class Gerenciador:
    def __init__(self):
        self.visitadas = set()
        self.caminho = []  # Uma lista pode guardar o caminho da base à célula atual.
        self.etapa = "explorar"

    def decidir(self, observacao):
        """Retorne N, L, S, O, INSPECIONAR, ENCERRAR ou PARAR."""
        celula = observacao["celula"]
        saidas = observacao["saidas"]
        self.visitadas.add(celula)

        # TODO: use a estação local e o resumo de inspeções.
        # TODO: guarde o caminho atual. Ao voltar, retire seu último passo.
        # TODO: quando A e B estiverem concluídas, retorne à base.
        direcao = escolher_saida_nova(celula, saidas, self.visitadas)
        if direcao is not None:
            return direcao

        # A versão inicial para com segurança quando não encontra saída nova.
        return "PARAR"
