"""Complete três funções. O gerenciador ao final já coordena a missão."""


# ================================================================
# ÁREA DOS ALUNOS — complete somente as funções marcadas com TODO.
# Todas as posições são em metros e velocidades em metros por segundo.
# Os eixos x e y são fixos no cenário. z cresce para cima.
# ================================================================


def controlar_altura(altura_atual, altura_desejada):
    # Entrada: duas alturas em metros, medidas acima da posição de pouso.
    # Saída: velocidade vertical de -0.35 a +0.35 m/s.
    # Positivo sobe. Negativo desce. Zero pede manutenção de altura.
    erro = altura_desejada - altura_atual
    # O comando proporcional desacelera naturalmente ao chegar à altura-alvo.
    return max(-0.35, min(0.35, 4.0 * erro))


def controlar_posicao(posicao_atual, destino):
    # Entrada: duas tuplas (x, y), em metros.
    # Saída: tupla (vx, vy), cada componente entre -0.50 e +0.50 m/s.
    # Exemplo de entrada: (0.0, 0.0) e (1.5, -1.0).
    erro_x = destino[0] - posicao_atual[0]
    erro_y = destino[1] - posicao_atual[1]
    # Cada eixo é controlado de forma independente e limitado ao intervalo permitido.
    vx = max(-0.50, min(0.50, 4.0 * erro_x))
    vy = max(-0.50, min(0.50, 4.0 * erro_y))
    return vx, vy


def chegou_ao_destino(posicao_atual, destino, tolerancia):
    # Entrada: duas tuplas (x, y, z) e uma tolerância em metros.
    # Saída: True se a diferença absoluta de CADA eixo for <= tolerancia.
    # Exemplo: (1.02, 0.97, 1.20), (1.0, 1.0, 1.20), 0.05 -> True.
    return all(
        abs(atual - alvo) <= tolerancia
        for atual, alvo in zip(posicao_atual, destino)
    )


# ================================================================
# GERENCIADOR PRONTO — leia para acompanhar. NÃO ALTERE.
# A infraestrutura chama decidir repetidamente e fornece os dados.
# ================================================================


def criar_memoria():
    # Entrada: nenhuma.
    # Saída: dicionário novo, independente, com a etapa e o início da espera.
    return {"etapa": "decolar", "inicio_espera": None}


def decidir(observacao, memoria):
    # Entrada: observação com tempo, posição, velocidade e destino,
    # e o dicionário de memória preservado entre chamadas.
    # Saída: (vx, vy, vz, armado). O gerenciador atualiza a memória.
    x, y, z = observacao["posicao"]
    destino = observacao["destino"]
    altura = observacao["altura_voo"]
    tempo = observacao["tempo"]
    etapa = memoria["etapa"]
    if etapa == "decolar":
        # Mantém a projeção horizontal na base enquanto sobe.
        vx, vy = controlar_posicao((x, y), (0.0, 0.0))
        vz = controlar_altura(z, altura)
        if chegou_ao_destino((0, 0, z), (0, 0, altura), 0.08):
            memoria["etapa"] = "navegar"
        return vx, vy, vz, True

    if etapa in ("navegar", "estabilizar"):
        vx, vy = controlar_posicao((x, y), destino)
        vz = controlar_altura(z, altura)
        chegou = chegou_ao_destino((x, y, z), (*destino, altura), 0.08)
        lento = max(abs(v) for v in observacao["velocidade"]) <= 0.08
        if chegou and lento:
            memoria["etapa"] = "estabilizar"
            if memoria["inicio_espera"] is None:
                memoria["inicio_espera"] = tempo
            if tempo - memoria["inicio_espera"] >= 2.0:
                memoria["etapa"] = "pousar"
        else:
            memoria["inicio_espera"] = None
            memoria["etapa"] = "navegar"
        return vx, vy, vz, True

    if etapa == "pousar":
        vx, vy = controlar_posicao((x, y), destino)
        vz = controlar_altura(z, 0.0)
        perto_do_chao = chegou_ao_destino((x, y, z), (*destino, 0.0), 0.025)
        if perto_do_chao:
            memoria["etapa"] = "finalizar"
            return 0.0, 0.0, 0.0, False
        return vx, vy, vz, True

    # Finaliza com motores desarmados. O avaliador ainda confirma o pouso.
    return 0.0, 0.0, 0.0, False
