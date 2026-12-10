# Instalação e execução

## Abrir o ambiente

Extraia o pacote em uma pasta própria. Abra Docker Desktop e aguarde o mecanismo iniciar. Abra um terminal na pasta que contém `compose.yaml`.

```sh
docker compose up -d --build
```

O pacote usa Gazebo Harmonic e a arquitetura nativa do computador. A primeira construção exige internet e pode demorar. Nas sessões seguintes, use `docker compose up -d`.

A tela deste desafio usa a porta **6082**. O compartilhamento da pasta permite editar `alunos/estrategia.py` no editor do seu computador. Salve o arquivo e reinicie o executor para carregar a alteração.

## Conferir as funções

Com o serviço sim ativo, execute:

```sh
docker compose exec sim python3 -m alunos.testar_funcoes
docker compose exec sim bash scripts/executar.sh --modo matematico
```

Esses comandos funcionam antes de abrir o cenário. O teste de funções mostra entradas e saídas escolhidas. O modo matemático executa a missão com as mesmas funções e o mesmo gerenciador.

## Abrir o Gazebo

No terminal A:

```sh
docker compose exec sim bash scripts/iniciar.sh
```

No navegador, abra [a tela da entrega aérea](http://localhost:6082/vnc.html?autoconnect=true&resize=scale). Localize a base azul, o drone e a área verde. A carga é a caixa amarela sobre o corpo. Confira Play no canto inferior esquerdo. O terminal A permanece ocupado com o Gazebo aberto.

## Executar no simulador

Abra um terminal B na mesma pasta:

```sh
docker compose exec sim bash scripts/executar.sh --saida resultados/ensaio-01.json
```

O terminal informa as mudanças de etapa e a posição. O JSON resume o resultado. O CSV registra as posições, a etapa e os comandos durante o ensaio. Para preservar registros, mude o nome final para ensaio-02.json na execução seguinte.

## Recomeçar

1. Encerre o executor com Ctrl+C no terminal B.
2. Feche o Gazebo com Ctrl+C no terminal A.
3. Abra novamente o cenário e aguarde a posição inicial.
4. Confira Play e execute o controlador no terminal B.

Use um controlador por vez. O executor pede velocidade zero ao encerrar uma tentativa interrompida. Um drone no ar pode continuar pairando até você fechar o mundo. Pause ou feche o Gazebo se precisar interromper imediatamente o movimento.

Ao encerrar a sessão, feche os programas e execute `docker compose down`. Se a tela não reabrir em uma sessão posterior, recrie o contêiner com `docker compose up -d --force-recreate sim`. Os arquivos e resultados salvos na pasta compartilhada permanecem no computador.

## Diagnóstico

| Sintoma | O que conferir |
| --- | --- |
| Docker não conecta | Docker Desktop deve estar aberto e iniciado. |
| Navegador sem cenário | Confira a porta 6082 e a execução de iniciar.sh. |
| Sem pose recente | Confira o mundo escolhido e Play. |
| Drone não sobe | Confira o sinal de vz e se a função ainda retorna zero. |
| Drone vai para o lado errado | Calcule desejado menos atual em cada eixo. |
| Velocidade inválida | Confira os limites, o tipo numérico e a tupla do controle horizontal. |
| pouso_antecipado | Confira se chegou_ao_destino respeita todos os eixos e a tolerância recebida. |
| tempo_esgotado | Use o CSV para identificar a etapa em que a missão ficou. |

Problemas de ambiente devem ser diagnosticados antes de avaliar a estratégia. Ao pedir ajuda, envie o comando, a mensagem completa, o sistema do computador e o arquivo JSON do ensaio.
