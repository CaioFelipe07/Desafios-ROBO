# Desafio 02 · Ronda de inspeção

A missão é sair da base, **encontrar e inspecionar as estações A e B em qualquer ordem** e voltar à base. Vocês conhecem os identificadores das estações. A localização de cada uma será descoberta durante a exploração.

O robô circular tem duas rodas motrizes e um apoio esférico traseiro. Ele vira e avança entre centros de células vizinhas. A infraestrutura executa esses movimentos no Gazebo. Vocês escrevem a estratégia que escolhe cada ação.

![Vista superior do robô circular e seus três apoios](../assets/robo.svg)

## O que o robô sabe

O mapa é uma grade de corredores conectados, com bifurcações, becos e circuitos. Um circuito pode levar de volta a uma célula que vocês já visitaram por outro caminho. O programa recebe somente informações da célula atual. As saídas e os identificadores de estação são **sensores didáticos** obtidos do cenário pela infraestrutura. A estação só é anunciada quando o robô chega à célula correspondente.

```python
{
    "celula": (0, 1),
    "rumo": "N",
    "saidas": ["N", "L", "S"],
    "estacao": None,
    "inspecionadas": [],
    "base": (0, 0),
}
```

Norte soma 1 ao segundo eixo, leste soma 1 ao primeiro, sul subtrai 1 do segundo e oeste subtrai 1 do primeiro. Por exemplo, ir para leste de `(0, 1)` leva a `(1, 1)`. A função pronta `vizinha(celula, direcao)` calcula isso. As direções são fixas no cenário e independem de onde a frente do robô aponta.

| Retorno de decidir | Efeito |
| --- | --- |
| N, L, S ou O | Gira quando necessário e vai à célula vizinha. Escolha uma direção presente em saidas. |
| INSPECIONAR | Mantém o robô parado por 2 s simulados. A próxima observação já registra a estação. |
| ENCERRAR | Solicita conclusão. Só dá sucesso após as duas inspeções e o retorno à base. |
| PARAR | Encerra a tentativa sem concluir a missão. Útil nos primeiros testes. |

A missão deve terminar antes do limite de 360 s simulados e antes de acumular 60 deslocamentos, sem contato físico. No modo grade, o tempo é didático e vale apenas o limite de deslocamentos. As cores no piso ajudam quem observa a simulação. O código não deve ler as coordenadas dos arquivos do mundo, nem seguir uma sequência fixa de direções. A avaliação muda o cenário.

## Primeiro ensaio

Edite apenas `alunos/estrategia.py`. O código inicial marca a célula atual como visitada, escolhe a primeira saída que leva a uma célula nova e devolve `PARAR` quando encontra um beco. Rode antes de editar e observe o registro no terminal.

```sh
python3 -m infra.executar --modo grade
```

No Windows, em uma instalação local de Python, você pode usar `py -3` no lugar de `python3`. No Docker, na pasta que contém `compose.yaml`, use:

```sh
docker compose exec sim bash scripts/executar.sh --modo grade
```

No treino, a versão inicial vai ao norte três vezes e termina com `parada_sem_concluir`. O ensaio serve para localizar o próximo problema de programação.

## Como desenvolver a estratégia

![Esquema de retorno de um beco até a bifurcação](../assets/bifurcacao.svg)

1. Complete `direcao_para`. Percorra as saídas e compare a célula vizinha de cada direção com a célula de destino.
2. Mantenha dois registros. `visitadas` lembra tudo que já foi explorado. `caminho` guarda só o percurso atual da base até o robô. Teste se o robô consegue voltar um passo após o beco. Quando um circuito oferecer uma saída para uma célula já visitada, preserve o caminho ativo e continue procurando saídas inéditas.
3. Complete `precisa_inspecionar`. Verifique se há uma estação na célula atual e se ela já aparece em `inspecionadas`.
4. Integre as decisões em `Gerenciador.decidir`. Pense em qual regra precisa ter prioridade quando viu uma estação nova, quando há saídas inéditas e quando a missão já pode retornar à base.

Invariante para depurar. Antes de escolher uma ação, o primeiro item de `caminho` deve ser a base e o último deve ser a célula atual. Ao avançar para uma célula inédita, acrescente o destino. Ao voltar, retire a célula que está deixando. Mantenha as células já visitadas no conjunto. Na volta à base, use a própria lista de passos guardada pelo gerenciador.

![Exemplo de circuito com uma saída para a base e outra para uma célula inédita](../assets/circuito.svg)

Organizem grupos de 3 ou 4. Alternem quem edita, quem testa e quem lê o registro. Guardem três ensaios, incluindo um beco e uma missão completa, se alcançada. Entreguem o código, os JSONs dos ensaios e uma explicação breve de como o gerenciador evita repetir inspeções e recupera a rota de volta.
