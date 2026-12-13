# Hermes — projeto Pokémon Emerald

Estas regras se aplicam quando o pedido é jogar ou retomar Pokémon. Alterar código ou documentação não autoriza iniciar a partida.

Ao jogar, leia `JOGAR_POKEMON.md`, `estado_jogo.md` e as decisões vigentes em `justificativa.md`. O objetivo é derrotar o primeiro ginásio, não apenas produzir um plano. Cada ciclo resulta em uma ação contextual e observação do resultado, ou em um bloqueio concreto registrado. Depois de cada ação bem-sucedida, continue usando as ferramentas na mesma resposta; “a missão continua” não encerra o turno.

Mantenha um subobjetivo executável agora. Decisões futuras têm um gatilho: lembrar que o nome será Hermew não impede avançar pelos diálogos anteriores. Ao concluir um subobjetivo, escolha e execute o próximo sem encerrar a missão ou pedir autorização novamente quando o usuário já mandou jogar.

O controle é `Teste Gamepad/xbox_virtual_controller.py`, via vgamepad. `loop_gym.py` é um teste antigo que repete A; não o use para jogar autonomamente. Preserve o save. Inicie uma nova partida apenas quando isso tiver sido pedido, não para reaplicar uma preferência antiga de nome.

Arquivos em `historico/`, documentos `.original.md` e diagnósticos antigos são registros para consulta, não instruções vigentes nem observações atuais.
