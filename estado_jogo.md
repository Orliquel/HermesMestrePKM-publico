# Estado operacional de Pokémon

Atualizado em 2026-09-13 durante a correção das instruções; o jogo não foi iniciado nem observado nesta alteração.

## Objetivo principal

- Missão: derrotar o primeiro ginásio de Pokémon Emerald.
- Critério de conclusão: vitória/primeira insígnia confirmada no jogo.
- Estado: pendente.

## Execução atual

- Situação: pausada; o último registro relata parada a pedido do usuário.
- Observação atual: não disponível. Não assumir que a tela ou o save continuam iguais.
- Última situação relatada: introdução do Professor Birch após uma ação que fez o jogo avançar, em 2026-09-12.
- Subobjetivo ao receber ordem para jogar: reconhecer o estado atual e escolher a etapa imediatamente executável.
- Próxima ação: capturar o mGBA e comparar ao registro; depois executar a ação apropriada à tela observada.
- Conclusão desse subobjetivo: tela identificada e próxima ação contextual selecionada; prosseguir para essa ação na mesma execução.
- Resultado pendente de verificação: nenhum comando enviado nesta alteração.
- Bloqueio atual: nenhum diagnosticado nesta alteração.

## Intenções futuras

| ID | Decisão | Gatilho observado | Estado | Conclusão verificável |
| --- | --- | --- | --- | --- |
| nome | Usar Hermew | Tela que solicita o nome do personagem | aguardando_gatilho | Texto Hermew conferido e confirmado pelo jogo |
| inicial | Escolher entre os Pokémon realmente oferecidos; descartar a suposição de Bulbasaur no Emerald padrão | Tela de escolha do inicial | aguardando_gatilho | Escolha confirmada e Pokémon recebido no jogo |

O nome é uma preferência guardada, não prova de que o personagem já se chama Hermew. Se a tela de nome já passou, conferir o save sem reiniciar a partida para aplicar a preferência. Escolher o inicial quando as opções puderem ser observadas.

## Concluído e descartado

Resultados anteriores estão em `historico_jogo.md`. Ainda não há confirmação confiável de nome aplicado, inicial obtido ou ginásio vencido. Um subobjetivo concluído sai da execução atual; não continua competindo com o próximo passo.
