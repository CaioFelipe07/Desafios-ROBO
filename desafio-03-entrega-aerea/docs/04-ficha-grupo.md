# Ficha de experimentação · Entrega aérea

**Grupo** Não informado  **Integrantes** Não informados

Antes de executar, prevejam o sinal do retorno vertical quando o drone estiver acima da altura desejada. Expliquem os sinais de vx e vy quando o destino estiver em x negativo e y positivo.

Acima da altura desejada, o erro vertical (desejada menos atual) é negativo, então `vz` pede descida. Para um destino com x negativo e y positivo, partindo da origem, `vx` é negativo e `vy` é positivo.

| Ensaio | Hipótese ou alteração | Modo | Última etapa e resultado | Nome dos arquivos |
| --- | --- | --- | --- | --- |
| 1 | Controle proporcional com ganho 4 e limites de velocidade do desafio. | Gazebo | Sucesso em 20,28 s; pairou, pousou e finalizou. Durante a estabilização, pequenos desvios de posição/velocidade reiniciaram a contagem algumas vezes. | `resultados/ensaio-01.json` e `resultados/ensaio-01.csv` |
| 2 | Comparação do ganho 1,5 com ganho 4; também foram avaliados ganhos 5 e 6 e destinos alternativos. | Matemático | Ganho 4 concluiu o destino de treino em 13,50 s (ganho 1,5: 14,45 s). Em `(-1.5, 1.2)` concluiu em 13,50 s e em `(3.5, 3.5)` em 17,50 s. Ganhos 5 e 6 não melhoraram esses tempos. | Execuções de comparação temporárias no contêiner; não foi salvo JSON/CSV desse ensaio. |

1. Como o controle reduz a velocidade ao se aproximar do alvo?  
   O comando é proporcional ao erro: quanto menor a diferença entre posição atual e alvo, menor a velocidade pedida. O comando também é limitado a ±0,50 m/s na horizontal e ±0,35 m/s na vertical.
2. A função de chegada verifica x, y e z?  
   Sim. Ela retorna `True` somente quando a diferença absoluta em cada um dos três eixos é menor ou igual à tolerância recebida.
3. O que aconteceu durante os dois segundos de estabilização?  
   O gerenciador exigiu que o drone ficasse dentro de 8 cm do alvo em cada eixo e com velocidade de até 0,08 m/s. No ensaio Gazebo registrado, pequenos desvios reiniciaram a contagem algumas vezes; depois o drone manteve as condições, completou a espera e pousou.
4. Qual alteração vocês fizeram e qual efeito observaram?  
   A comparação matemática indicou que aumentar o ganho de 1,5 para 4 reduziu o tempo do destino de treino em 0,95 s, sem falhar nos destinos alternativos testados. Ganhos 5 e 6 não trouxeram redução adicional. O ensaio Gazebo salvo terminou com sucesso em 20,28 s.

Arquivos preservados: `alunos/estrategia.py`, `resultados/ensaio-01.json` e `resultados/ensaio-01.csv`. O ensaio de comparação matemática foi temporário e não gerou arquivos permanentes. Uma decisão da estratégia que pode ser explicada é usar controle proporcional saturado: reage mais rápido quando o erro é grande e reduz o comando perto do alvo.
