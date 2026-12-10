"""Exibe retornos de funções sem abrir o Gazebo ou comandar um drone."""
from alunos.estrategia import controlar_altura, controlar_posicao, chegou_ao_destino

print("Altura — observe o sinal e o limite de 0.35 m/s")
for atual, alvo in [(0.0,1.2),(1.2,1.2),(1.5,1.2)]:
    print(atual, "até", alvo, "->", controlar_altura(atual,alvo))

print("\nPosição — observe os dois eixos e o limite de 0.50 m/s")
for atual, alvo in [((0,0),(1.5,1.0)),((0,0),(-1.5,1.2)),((1,1),(1,1))]:
    print(atual, "até", alvo, "->", controlar_posicao(atual,alvo))

print("\nChegada — confira o resultado com a tolerância nos três eixos")
for posicao, esperado in [((1.02,.97,1.2),True),((1.2,1.0,1.2),False),((1,1,1.4),False)]:
    retorno = chegou_ao_destino(posicao,(1.0,1.0,1.2),.05)
    print(posicao, "->", retorno, "| esperado:", esperado)
