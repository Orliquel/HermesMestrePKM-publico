# Missão Pokémon: execução orientada ao estado

Na raiz da partida em uso, leia `JOGAR_POKEMON.md`, `estado_jogo.md` e `justificativa.md`. Esses arquivos separam objetivo principal, subobjetivo atual, intenções com gatilho e histórico.

O objetivo é derrotar o primeiro ginásio. Guardar “nome = Hermew” não é uma ação imediata enquanto a tela de nome não aparece: avance a situação atual e aplique a intenção quando seu gatilho for observado.

Cada ciclo: observar a tela → escolher um subobjetivo executável → registrar a decisão relevante e o resultado esperado → enviar comandos curtos → observar o resultado → atualizar o estado → executar a próxima etapa. Concluir um subobjetivo não encerra a missão. Continue esse ciclo na mesma resposta enquanto houver ação executável. Frases de status como “a missão continua” ou “próxima etapa” exigem outra chamada de ferramenta, não um retorno ao prompt do usuário.

`loop_gym.py` é um experimento de repetição de A, sem visão ou planejamento; não usá-lo como jogador. O ciclo pertence à sessão do Hermes usando ferramentas visuais e o controle virtual.

Na retomada, capture o estado atual antes de reaplicar ações. Não reinicie o save nem tente redigitar um nome cuja tela já passou. Se o usuário mandou parar, mantenha a execução pausada até receber nova instrução para jogar.
