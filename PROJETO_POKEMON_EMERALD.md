# Projeto Pokémon Emerald — Hermes

Missão: jogar até derrotar o primeiro ginásio. O Hermes observa o jogo e toma decisões; `xbox_virtual_controller.py` recebe comandos e os executa por vgamepad/ViGEmBus.

## Entradas do projeto

- `HERMES.md`: instruções carregadas quando a sessão começa nesta pasta.
- `JOGAR_POKEMON.md`: ciclo de decisão, execução, verificação e continuidade.
- `estado_jogo.md`: objetivo, subobjetivo atual, próxima ação e intenções futuras.
- `justificativa.md`: escolhas vigentes com motivos curtos.
- `historico_jogo.md`: resultados verificados e hipóteses descartadas.
- `Teste Gamepad/xbox_virtual_controller.py`: controle funcional.
- `Memória/Pokémon Emerald/Time/`: registros do time, atualizados com dados observados.

## Abrir o Hermes neste projeto

```powershell
.\iniciar_hermes_pokemon.ps1
```

O inicializador abre o Hermes na pasta correta e pré-carrega a skill; não inicia a partida sozinho. Na sessão, peça para retomar o save atual, ler o estado e jogar até a missão. Para uma sessão já aberta, mande reler `JOGAR_POKEMON.md`, `estado_jogo.md` e `justificativa.md` antes de continuar; instruções antigas já carregadas não desaparecem apenas porque um arquivo mudou.

## Continuidade automática

Um turno do Hermes pode terminar por limite de ferramentas, timeout ou interrupção, mesmo quando a missão continua. Para retomar automaticamente o mesmo contexto após cada turno, use:

```powershell
.\jogar_continuamente.ps1
```

Se a política de execução do PowerShell bloquear arquivos `.ps1`, use o lançador que aplica bypass apenas a esta execução:

```powershell
.\jogar_continuamente.bat
```

Esse supervisor chama `hermes chat --resume latest` em série; ele não cria um jogador por script nem envia botões diretamente. Cada turno continua sujeito às regras de observação e verificação. Pressione Ctrl+C para parar o supervisor; o save e o estado permanecem no ponto observado.

## Botão da área de trabalho

Use o atalho `Hermes Pokémon Emerald` criado na área de trabalho. Ele verifica o controle na porta 18080, reutiliza uma instância funcional, encerra apenas processos antigos do controlador que não respondem, inicia um único servidor novo quando necessário e não abre um segundo supervisor do Hermes.

## Controle na instalação local original

A partir de `Teste Gamepad`, o servidor é iniciado com `.venv/Scripts/python.exe xbox_virtual_controller.py serve`. Mantê-lo em execução durante o jogo. A ponte de teclado é opcional. Em outro processo, envie `status`, `tap --target a --duration 0.12` e os demais comandos. `stop` encerra o servidor.

Não iniciar `loop_gym.py` para jogar: ele apenas repete A. Não reiniciar uma partida existente para aplicar um nome escolhido anteriormente. A tela atual determina a próxima ação; planos futuros só são aplicados no momento apropriado.
