---
name: xbox-virtual-controller
description: Controla jogos no Windows via Xbox 360 virtual (vgamepad/ViGEmBus). Ao jogar Pokémon Emerald, carrega objetivos, decisões futuras e verificação visual do projeto.
version: 1.2.0
author: Orliquel
---
# Controle virtual e Pokémon Emerald

O servidor executa comandos; o agente decide a intenção de jogo antes de enviá-los.

## Ao jogar ou retomar Pokémon

Leia [references/loop-mission.md](references/loop-mission.md) e depois os arquivos operacionais do projeto. Alterar documentação não autoriza iniciar uma partida.

Use a raiz do projeto selecionada pelo usuário. Se a sessão foi aberta fora dela, localize a pasta que contém `JOGAR_POKEMON.md` e `Teste Gamepad/`. Mantenha os arquivos de estado na raiz da partida em uso.

Quando o pedido disser apenas jogar/retomar sem selecionar outra raiz, use a raiz da partida em andamento. Leia nela `JOGAR_POKEMON.md`, `estado_jogo.md` e `justificativa.md`. Carregue o histórico para retomar ou investigar contradições.

## Controle

- Script relativo à raiz: `Teste Gamepad/xbox_virtual_controller.py`.
- Use o Python do ambiente virtual conforme o README. Se o ambiente estiver na pasta do controle, use `Teste Gamepad/.venv/Scripts/python.exe`. Use aspas em caminhos com espaços.
- `serve` mantém o servidor em `127.0.0.1:18080`. Inicie em segundo plano quando for necessário manter a sessão livre; não inicie outro servidor se o existente já funciona.
- Comandos: `tap`, `press`, `release`, `dpad`, `trigger`, `axis`, `map`, `unmap`, `bridge`, `reset`, `status`, `stop`.
- `dpad` sem `--duration` mantém a direção; para um toque curto use `dpad --direction <direção> --duration 0.12`, que solta automaticamente. Na tela de nome, prefira `grid_move --from H --target E` para calcular a rota na grade de 7 colunas. Não use `press --target dpad`.
- A ponte de teclado é opcional; comandos por socket usam vgamepad sem ela. `stop` desconecta o controle; `bridge --enabled false` só desliga a ponte.
- Para input dentro do jogo, use o controle virtual. Para observar ou operar menus nativos do emulador, use a ferramenta visual disponível. Não suponha que o gamepad controla o menu Arquivo do Windows.

## Captura visual (computer use)

A observação do jogo é obrigatória antes de qualquer comando contextual. Use a ferramenta `computer_use` fornecida pelo CUA Driver para localizar a janela do mGBA (`list_windows`/`get_accessibility_tree`) e capturá-la (`get_window_state` ou `get_desktop_state`). Não substitua a captura por texto do estado, tentativa cega ou uma sequência fixa de botões.

O CUA Driver precisa estar na mesma versão no cliente e no daemon. Se uma captura retornar `contract version ... does not match SDK`, `permission denied` ou `capture failed`, trate como falha de infraestrutura: verifique `cua-driver status` e `cua-driver health_report --json`, reinicie o daemon atualizado com `cua-driver stop` seguido de `cua-driver serve --permission-mode standard`, e tente a captura novamente. Só registre bloqueio concreto depois de uma nova tentativa com o daemon saudável. No Windows, `screen_capture_capability` e `ax_capability` devem estar como `pass` no relatório.

Depois de cada input, capture novamente a janela do mGBA e só então escolha o próximo subobjetivo. Se a janela não estiver visível, use `list_windows`/`bring_to_front` para encontrar o mGBA; não envie `tap` sem verificação visual, exceto quando o usuário autorizar explicitamente uma ação de recuperação.

Consulte [references/mgbamapping.md](references/mgbamapping.md) para distinguir botões do controle de teclas/índices do emulador. Se um input não produzir o resultado esperado, leia [references/pitfall-mgba-sdl.md](references/pitfall-mgba-sdl.md); não conclua incompatibilidade a partir de um toque sem efeito.
