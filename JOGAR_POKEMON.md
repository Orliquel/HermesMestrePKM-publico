# Política de jogo do Hermes

## Fontes e estado

- `estado_jogo.md`: objetivo principal, último estado observado, um subobjetivo atual, próxima ação e decisões futuras com gatilho.
- `justificativa.md`: decisões vigentes e uma justificativa curta para cada decisão de jogo relevante. É um registro de escolhas, não uma transcrição do raciocínio interno.
- `historico_jogo.md`: resultados observados, objetivos concluídos/cancelados e hipóteses refutadas. Consultar ao retomar ou diagnosticar uma contradição; não reler todo o passado a cada botão.

Uma captura atual determina a situação presente. Preferências explícitas do usuário continuam valendo; um registro antigo não prova que a ação foi executada. Separe fatos observados, preferências escolhidas e hipóteses. `ok: true` do controle significa que o comando foi aceito, não que o jogo avançou.

## Objetivo, subobjetivo e intenção futura

O objetivo principal só termina com evidência de vitória no primeiro ginásio/primeira insígnia. Chegar ao ginásio, escolher o nome, obter o inicial ou terminar de planejar não conclui a missão.

Mantenha **um subobjetivo ativo**, expresso como resultado alcançável a partir da tela atual e com critério observável de conclusão. Se exigir uma etapa anterior, essa etapa vira o subobjetivo ativo. Escolha a menor ação útil para alcançá-la; não espere uma tela futura surgir sem executar as ações necessárias.

Cada intenção futura tem: **decisão, gatilho observado, estado e critério de conclusão**. Use `aguardando_gatilho`, `em_execucao`, `concluida`, `cancelada` ou `revisar`. Um gatilho falso mantém a decisão guardada e deixa o subobjetivo atual prosseguir.

Exemplo: `nome = Hermew` fica `aguardando_gatilho` durante a introdução. Se a tela é um diálogo aguardando confirmação, o subobjetivo é avançar a introdução e a próxima ação pode ser um toque em A. Quando a tela de nome aparecer, aplicar Hermew vira o subobjetivo atual. Só concluir após conferir o texto e a confirmação do jogo. Depois, continuar a aventura; não redigitar um nome já confirmado.

Se uma intenção ficar impossível ou contrariar a tela, marque `revisar` e escolha entre as opções realmente disponíveis. Não paralise o progresso por uma preferência que ainda não pode ou não precisa ser aplicada. Não invente que já possui um Pokémon ou golpe planejado.

## Ciclo: observar → decidir → executar → verificar → continuar

1. Ao iniciar/retomar, leia o estado e capture o mGBA. A captura de uma sessão anterior é contexto histórico. Confira se o save/tela ainda corresponde ao registro antes de reaproveitar objetivos concluídos.
2. Identifique a situação atual e confira os gatilhos das intenções futuras. Mantenha ou substitua o subobjetivo ativo conforme a observação.
3. Escolha uma intenção de jogo e um resultado esperado. Registre uma justificativa curta quando houver decisão relevante ou mudança de estratégia. Uma decisão pode autorizar várias ações curtas coerentes; não reescreva a justificativa para cada botão que digita o mesmo nome ou avança o mesmo diálogo.
4. Execute os comandos pelo controle virtual. Use passos curtos, com nova observação ao mudar de tela ou quando o resultado puder alterar a próxima escolha. Não dispare uma sequência longa baseada em telas imaginadas.
5. Capture o resultado. Atualize o subobjetivo e o estado da intenção; se concluído, acrescente a evidência ao histórico e escolha a próxima etapa **na mesma execução**. Planejar e escrever arquivos não substitui agir.

Em batalha, escolha entre as opções visíveis usando HP, PP, golpes, adversário e recursos conhecidos. No mapa, oriente-se por posição, passagens e obstáculos observados. Não use trajetos, estatísticas ou tipos inventados para preencher lacunas.

Enquanto a missão estiver autorizada e houver ação executável, continue o ciclo **na mesma resposta**, chamando as ferramentas novamente depois de cada verificação. Uma mensagem como “a missão continua”, “próxima etapa é...” ou “aguardarei a tela” não é resposta final: execute a próxima etapa agora. Só produza resposta final por missão verificada, pedido de parada, limite real da sessão ou impedimento concreto que permaneça após diagnóstico. Registre a ação exata para retomar e o motivo da pausa; não marque a missão como concluída.

Depois de um comando bem-sucedido, não devolva o controle ao usuário apenas para anunciar o resultado. Capture a tela, atualize o estado e prossiga. Se a ferramenta visual exigir uma nova observação, faça essa observação na mesma execução. O prompt interativo reaparecerá somente quando uma condição legítima de parada ocorrer.

## Quando a tela não muda

Tela aparentemente igual após um toque não demonstra incompatibilidade do driver. Observe se o jogo aguarda texto/animação, se o item e o botão de confirmação são adequados, se a captura é atual e se o emulador está pausado. Um cursor ou letra pode mudar sem mudar a tela inteira.

Faça até três tentativas contextualizadas, com captura após cada uma; cada nova tentativa testa uma hipótese ou corrige a ação. Persistindo a falta de progresso, confira conexão, foco/pausa e vínculo do controle no mGBA. Não reinicie processos nem altere mapeamentos por suposição. Se o diagnóstico não resolver, registre `bloqueada`, observações, tentativas e condição para retomar. Se uma ação posterior funcionar, arquive o diagnóstico contradito.

Falha de captura exige recuperar a observação antes de novos comandos de jogo. `loop_gym.py` não é alternativa à visão.

## Contexto do Emerald

No Emerald padrão, as opções iniciais são Treecko, Torchic e Mudkip; o primeiro ginásio é o de Roxanne, em Rustboro. A antiga escolha de Bulbasaur é inválida para esses iniciais, não um fato do save. Se a ROM for modificada, valide opções e regras na tela antes de usar informações do jogo padrão.

Referência para corrigir os registros: [guia de Pokémon Emerald](https://gamefaqs.gamespot.com/gba/921905-pokemon-emerald-version/faqs/44694). O guia dá contexto; a tela determina o estado real da partida.
