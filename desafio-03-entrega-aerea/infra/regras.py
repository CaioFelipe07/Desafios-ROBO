"""Constantes e verificação independente da estratégia do grupo."""
ALTURA_VOO = 1.20
Z_SOLO = 0.12
LIMITE_S = 90.0


def dentro(posicao, destino, tolerancia):
    return all(abs(a - b) <= tolerancia for a, b in zip(posicao, destino))


def criar_avaliacao():
    return {"inicio_estavel": None, "pairou": False, "inicio_pouso": None}


def avaliar(observacao, avaliacao, armado, etapa):
    tempo = observacao["tempo"]
    posicao = observacao["posicao"]
    destino = observacao["destino"]
    velocidade = observacao["velocidade"]
    estavel = (dentro(posicao, (*destino, ALTURA_VOO), 0.08)
               and max(abs(v) for v in velocidade) <= 0.08)
    if estavel:
        if avaliacao["inicio_estavel"] is None:
            avaliacao["inicio_estavel"] = tempo
        if tempo - avaliacao["inicio_estavel"] >= 2.0:
            avaliacao["pairou"] = True
    else:
        avaliacao["inicio_estavel"] = None
    if etapa in ("pousar", "finalizar") and not avaliacao["pairou"]:
        return "pouso_antecipado"
    pousado = (not armado and avaliacao["pairou"]
               and dentro(posicao[:2], destino, 0.12)
               and -0.03 <= posicao[2] <= 0.04
               and max(abs(v) for v in velocidade) <= 0.06)
    if pousado:
        if avaliacao["inicio_pouso"] is None:
            avaliacao["inicio_pouso"] = tempo
        if tempo - avaliacao["inicio_pouso"] >= 1.0:
            return "sucesso"
    else:
        avaliacao["inicio_pouso"] = None
    if abs(posicao[0]) > 4 or abs(posicao[1]) > 4 or posicao[2] > 2.5 or posicao[2] < -0.10:
        return "fora_da_area"
    if tempo >= LIMITE_S:
        return "tempo_esgotado"
    return None
