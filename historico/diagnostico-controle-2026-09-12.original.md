# Pitfall — Controle virtual OK mas jogo não muda

Contexto: projeto Pokémon Emerald com vgamepad + ViGEmBus.

Sintoma: `xbox_virtual_controller.py status` retorna `connected: true`, `tap` retorna `ok: true`, mas a tela do mGBA não muda após START/A.

Causa confirmada (não suposição): o SDL do mGBA não traduz input sintético do vgamepad para ações no jogo. Mesmas evidências:
- `SendInput` com `keyA=74` (J) também não avança o jogo.
- `delivery_mode="foreground"` + captura pós-tap confirmam que o input chega, mas a tela permanece estática (NEW GAME / OPTION visível).
- Não é erro do usuário (não usou "AAAAA"); é limitação técnica do emulador com input sintético.

Regra para sessões futuras:
1. Sempre capturar a tela do mGBA após o `tap`; nunca confiar só no retorno `ok` do controle.
2. Se a tela não mudou após 1 tentativa, registrar em `justificativa.md` e diagnosticar `vgamepad` vs SDL — não repetir `tap` sem verificação.
3. O arquivo `justificativa.md` deve conter "Por quê?" para cada decisão (nick, Pokémon inicial, ataque) antes de qualquer execução.
4. Nunca executar `.exe` do jogo diretamente no host; sandbox obrigatório para novos testes.
