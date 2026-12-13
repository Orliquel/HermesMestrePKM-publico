# Input aceito, resultado ainda não confirmado

`connected: true` confirma a existência do controle virtual; `tap` com `ok: true` confirma a execução do comando. Só a observação posterior informa o efeito dentro do jogo.

O diagnóstico antigo de “incompatibilidade confirmada entre vgamepad e SDL” foi contradito pelo registro seguinte, que relata avanço para a introdução após START. A causa exata das tentativas anteriores continua desconhecida. Não usar essa hipótese antiga para desistir, trocar de driver ou reiniciar a partida.

Se não houver progresso, seguir “Quando a tela não muda” de `JOGAR_POKEMON.md`: captura atual, contexto/botão correto, animação, pausa/foco e vínculo do controle. Até três tentativas contextualizadas, com observação entre elas; depois diagnosticar ou registrar o bloqueio concreto. Se funcionar, atualizar o estado e continuar jogando.

Menos movimento na tela não implica ausência de efeito: conferir cursor, texto, letra, seleção e transições. Não operar menus nativos do emulador supondo que o controle GBA os navega.
