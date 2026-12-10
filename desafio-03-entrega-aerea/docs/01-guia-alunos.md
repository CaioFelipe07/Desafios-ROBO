# Desafio 03 · Entrega aérea

A missão é decolar, navegar até uma área de entrega conhecida, permanecer sobre ela por dois segundos e pousar. O drone leva uma carga representada pela caixa amarela. A entrega é concluída com o pouso na área verde.

Este desafio pode ser desenvolvido em uma sessão de 60 a 80 minutos, com o ambiente já preparado. Vocês completam três funções Python. O gerenciador fornecido coordena as etapas e guarda a memória da missão.

![As etapas da entrega aérea](../assets/missao.svg)

## A missão em números

| Etapa | Condição |
| --- | --- |
| Decolagem | Subir até 1,20 m acima da posição de pouso. |
| Navegação | Aproximar-se do destino informado, mantendo a altura. |
| Estabilização | Ficar a até 8 cm do alvo em cada eixo, com velocidades de até 0,08 m/s por eixo, durante 2 s simulados consecutivos. |
| Pouso | Terminar com os motores desarmados, a até 12 cm do destino em x e y, altura de até 4 cm e velocidades de até 0,06 m/s. O avaliador confirma essas condições durante 1 s. |
| Prazo da missão | Concluir em até 90 s de simulação. |

A altura zero corresponde ao drone apoiado no piso. No treino, o destino é (1.5, 1.0). Os eixos são fixos no cenário. x e y representam deslocamentos horizontais e z cresce para cima. O avaliador encerra tentativas que saem da faixa de -4 a +4 m em x ou y, ultrapassam 2,5 m de altura ou produzem contato do corpo do drone com o piso.

A estabilização do equilíbrio e o acionamento das hélices estão preparados. O programa do grupo decide as velocidades de deslocamento. O Gazebo aplica as forças dos motores e calcula o voo. O cenário é aberto, com um único destino por tentativa.

## As três funções

Editem somente os TODOs de `alunos/estrategia.py`. Os comentários de cada função documentam entrada, saída e unidades.

| Função | Entrada | Saída |
| --- | --- | --- |
| controlar_altura | Altura atual e desejada | vz entre -0.35 e +0.35 m/s |
| controlar_posicao | Posição atual (x, y) e destino (x, y) | Tupla (vx, vy), cada componente entre -0.50 e +0.50 m/s |
| chegou_ao_destino | Posição atual (x, y, z), alvo (x, y, z) e tolerância | True se todos os eixos estão dentro da tolerância, ou False |

O gerenciador chama as funções a cada nova leitura. Ele usa o mesmo controle de altura para subir, manter o voo e descer. A função de posição horizontal também permanece ativa durante o pouso. Quando o drone fica muito perto do piso e do destino, o gerenciador desarma os motores. O avaliador confirma a parada.

![Os sinais dos eixos orientam o controle](../assets/eixos.svg)

## Um começo para o algoritmo

Comecem calculando a diferença entre o valor desejado e o atual.

```python
erro = altura_desejada - altura_atual
```

Um erro positivo indica a necessidade de subir. Um erro negativo indica a necessidade de descer. Pensem no que retornar quando esse erro estiver próximo de zero e como manter o comando dentro do limite permitido.

Façam o mesmo raciocínio separadamente para x e y. Para verificar a chegada, usem o valor absoluto da diferença em cada um dos três eixos. A tolerância é um parâmetro, pois o gerenciador usa faixas diferentes em cada etapa.

Usem os valores de destino recebidos. Os cenários de avaliação incluem posições negativas e outras distâncias.

## Desenvolvimento em três passos

1. Completem o controle de altura e confiram os sinais para subir e descer.
2. Completem o controle horizontal e testem destinos em lados diferentes da base.
3. Completem o teste de chegada e executem a missão inteira.

O código inicial retorna velocidades zero e informa que ainda não chegou. Por isso ele não conclui a decolagem e termina por tempo. A função `decidir` já vem pronta na seção GERENCIADOR e deve ser usada como fornecida.

## Dois modos de experimentar

O modo matemático usa um modelo simplificado de posição e velocidade e termina rapidamente. Ele serve para conferir sinais, limites, tolerâncias e a sequência das etapas. No Gazebo, as forças das hélices, a gravidade e a inércia participam do movimento.

Na pasta do pacote, com Python 3.9 ou superior:

```sh
python3 -m alunos.testar_funcoes
python3 -m infra.executar --modo matematico
```

No Windows com Python instalado, `py -3` pode substituir `python3`. Também é possível executar os testes usando o Python do contêiner, conforme o próximo capítulo.

## Trabalho do grupo

Trabalhem em grupos de 3 ou 4 e guardem dois ensaios com alterações identificadas. Entreguem `estrategia.py`, os JSONs/CSVs dos ensaios e uma explicação breve de como escolheram a velocidade e verificaram a chegada. Todos devem conseguir explicar uma das funções. O professor informará o prazo e o canal de entrega.
