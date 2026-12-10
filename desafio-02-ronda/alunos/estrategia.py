"""Complete as funções marcadas com TODO e teste no modo grade."""

from functools import partial
from types import SimpleNamespace

from infra.grade import vizinha


# ================================================================
# ÁREA DOS ALUNOS — implemente as funções marcadas com TODO.
# Mantenha os nomes e parâmetros. Use return para devolver a resposta.
# ================================================================


def escolher_saida_nova(celula, saidas, visitadas):
    # Entrada: célula atual (x, y), lista de direções livres e conjunto
    # de células já visitadas.
    # Saída: a primeira direção que leva a uma célula inédita, ou None.
    # Exemplo pronto: use-o como modelo para escrever as outras funções.
    for direcao in saidas:
        if vizinha(celula, direcao) not in visitadas:
            return direcao
    return None


def direcao_para(celula, destino, saidas):
    # Entrada: célula atual (x, y), célula de destino (x, y) e lista
    # de direções livres, com valores "N", "L", "S" ou "O".
    # Saída: a direção que leva ao destino em um passo, ou None se
    # nenhuma saída livre levar até lá.
    # Exemplo: direcao_para((0, 1), (0, 0), ["N", "S"]) devolve "S".
    # TODO: percorra as saídas e compare vizinha(celula, direcao) com destino.
     # Entrada: cÃ©lula atual (x, y), cÃ©lula de destino (x, y) e lista
    # de direÃ§Ãµes livres, com valores "N", "L", "S" ou "O".
    # SaÃ­da: a direÃ§Ã£o que leva ao destino em um passo, ou None se
    # nenhuma saÃ­da livre levar atÃ© lÃ¡.
    # Exemplo: direcao_para((0, 1), (0, 0), ["N", "S"]) devolve "S".
    
    for direcao in saidas:
        if vizinha(celula, direcao) == destino:
            return direcao
    return None


def precisa_inspecionar(estacao, inspecionadas):
    # Entrada: identificador da estação atual ("A", "B" ou None) e
    # lista de estações já inspecionadas.
    # Saída: True se a estação atual existe e precisa ser inspecionada.
    # Devolva False se não há estação ou se a inspeção já aconteceu.
    # TODO: verifique a estação e consulte a lista de inspeções.
    #Entrada: identificador da estaÃ§Ã£o atual ("A", "B" ou None) e
    # lista de estaÃ§Ãµes jÃ¡ inspecionadas.
    # SaÃ­da: True se a estaÃ§Ã£o atual existe e precisa ser inspecionada.
    # Devolva False se nÃ£o hÃ¡ estaÃ§Ã£o ou se a inspeÃ§Ã£o jÃ¡ aconteceu.
    return estacao is not None and estacao not in inspecionadas


def deve_voltar_a_base(inspecionadas):
    # Entrada: lista de identificadores das estações já inspecionadas.
    # Saída: True se A e B já foram inspecionadas. Caso contrário, False.
    # Exemplo: deve_voltar_a_base(["B", "A"]) devolve True.
    # TODO: verifique se as duas estações aparecem na lista.
    return "A" in inspecionadas and "B" in inspecionadas


# ================================================================
# GERENCIADOR PRONTO — leia para acompanhar o fluxo.
# Esta parte liga as funções ao simulador. Não altere daqui em diante.
# ================================================================


def decidir(observacao, visitadas, caminho):
    # Entrada: observação do simulador, conjunto de células visitadas
    # e lista de células do caminho ativo, da base até a posição atual.
    # Saída: "N", "L", "S", "O", "INSPECIONAR", "ENCERRAR" ou "PARAR".
    # Atualiza visitadas e caminho para preservar a memória entre passos.
    celula = observacao["celula"]
    saidas = observacao["saidas"]
    inspecionadas = observacao["inspecionadas"]

    if not caminho:
        caminho.append(celula)
    visitadas.add(celula)

    # 1. Inspeciona a estação local antes de escolher outro movimento.
    if precisa_inspecionar(observacao["estacao"], inspecionadas):
        return "INSPECIONAR"

    # 2. Com as duas inspeções concluídas, encerra ao chegar à base.
    voltando = deve_voltar_a_base(inspecionadas)
    if voltando and celula == observacao["base"]:
        return "ENCERRAR"

    # 3. Durante a exploração, tenta uma célula inédita e guarda o passo.
    if not voltando:
        direcao = escolher_saida_nova(celula, saidas, visitadas)
        if direcao is not None:
            caminho.append(vizinha(celula, direcao))
            return direcao

    # 4. Em um beco ou na volta à base, recupera a célula anterior.
    # O caminho encolhe, mas a memória das células visitadas é preservada.
    if len(caminho) > 1:
        anterior = caminho[-2]
        direcao = direcao_para(celula, anterior, saidas)
        if direcao is not None:
            caminho.pop()
            return direcao

    # Enquanto direcao_para estiver incompleta, o robô para no beco.
    return "PARAR"


def Gerenciador():
    # Entrada: nenhuma. O executor chama esta função no início da missão.
    # Saída: adaptador pronto que oferece decidir(observacao) ao executor.
    # Cada chamada cria uma memória independente para a nova missão.
    return SimpleNamespace(decidir=partial(decidir, visitadas=set(), caminho=[]))
