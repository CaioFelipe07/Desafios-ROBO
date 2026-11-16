# Instalação e execução

## 1. Abra o ambiente

Use o Docker Desktop já preparado no desafio anterior. Extraia este pacote em uma pasta própria. Abra dois terminais na pasta que contém `compose.yaml`. No primeiro terminal:

```sh
docker compose up -d --build
docker compose ps
```

O primeiro preparo baixa a imagem e pode demorar. O pacote usa a arquitetura nativa do computador. Em sessões posteriores, basta `docker compose up -d`. O navegador mostra a tela local do ambiente.

## 2. Abra o Gazebo

No terminal A:

```sh
docker compose exec sim bash scripts/iniciar.sh
```

Abra [a tela da ronda](http://localhost:6081/vnc.html?autoconnect=true&resize=scale). O desafio usa a porta **6081**. A base é verde, A é amarela e B é roxa. Procure o modelo `ronda` na árvore de entidades. Confira Play se o tempo simulado estiver parado.

## 3. Execute o código

No terminal B, na mesma pasta:

```sh
docker compose exec sim bash scripts/executar.sh --saida resultados/ensaio-01.json
```

Cada linha mostra célula, saídas locais, estação e ação. O JSON inclui o histórico e o estado final. Escolha um nome novo para preservar registros anteriores. O robô pode levar alguns segundos para concluir cada giro e deslocamento.

Para repetir no Gazebo, encerre o controlador no terminal B e feche o mundo no terminal A com Ctrl+C. Abra o cenário novamente e depois rode a estratégia. Use um único controlador por vez. Se o controlador parar de responder, pause o Gazebo e feche o cenário antes de iniciar outra tentativa.

## 4. Diagnóstico

| Sintoma | O que conferir |
| --- | --- |
| Docker não conecta | Abra Docker Desktop e aguarde o mecanismo iniciar. |
| Navegador sem cenário | Confira a porta 6081 e se iniciar.sh está em execução. |
| Sem pose recente | Confira Play, o terminal A e o mundo escolhido. |
| ação inválida | Confira se o retorno é uma string do contrato e se a direção está em saidas. |
| parada_sem_concluir | Confira a última observação. É esperado no primeiro beco com o código inicial. |
| erro de movimento ou contato | Guarde o JSON e as mensagens do Gazebo. Repita em um mundo recém-aberto e compare com o modo grade. |

Para encerrar o ambiente depois de fechar os programas, execute `docker compose down`. Resultados e alterações ficam na pasta do computador.
