# Projeto: Pokémon Emerald — Autoplay via Codex

## Visão Geral
Usar o Codex CLI para controlar Pokémon Emerald (GBA) em loop contínuo até derrotar o 1º ginásio (Professor Birch). O jogo roda no emulador mGBA, que **não aceita input de teclado simulado** (incompatível com `computer_use`).

**Solução:** criar um controle Xbox 360 virtual via **vgamepad/ViGEmBus** e enviar comandos para ele.

---

## Stack

| Componente | Ferramenta |
|---|---|
| Agente de código | Codex CLI (`codex exec`, `--sandbox workspace-write`, `pty=true`) |
| Controle virtual | vgamepad + ViGEmBus (`xbox_virtual_controller.py`) |
| Emulador | mGBA (Game Boy Advance) |
| Input | Comandos `tap`/`press` no controle virtual (não teclado) |
| Visão | Screenshot da tela do emulador para interpretação |
| Bridge | `serve --bridge-on-serve` (roda em background, host: 127.0.0.1:18080) |

---

## Mapeamento de Botões (Xbox 360 Virtual)

| Ação no Jogo | Botão Controle | Valor |
|---|---|---|
| Cima | Up | 0 |
| Baixo | Down | 1 |
| Esquerda | Left | 6 |
| Direita | Right | 7 |
| A | A | 2 |
| B | B | 3 |
| Select | Select | 5 |
| Start | Start | 4 |

---

## Estrutura de Diretórios

```
Área de trabalhoHermes/
├── PROJETO_POKEMON_EMERALD.md    ← este arquivo
├── Teste Gamepad/                 ← scripts do controle
│   ├── xbox_virtual_controller.py ← script principal (vgamepad)
│   ├── skill.json                 ← config da skill
│   └── .venv/                     ← ambiente Python
├── Memória/
│   └── Pokémon Emerald/           ← dados de jogo
│       └── Time/
│           ├── Pokémons/
│           │   └── index.md       ← status do time
│           ├── Capturados/
│           │   └── lista.md       ← pokémons capturados
│           ├── DEX/
│           │   └── checar.md      ← checklist DEX
│           └── Batalhas/          ← registros de batalha
├── loop_gym.py                    ← script de loop (decisão + input)
├── loop_gym_log.txt               ← log da sessão de loop
└── loop_gym_status.txt            ← status atual (missão, posição, pid)
```

---

## Como Iniciar

1. Iniciar bridge do controle (background):
   ```
   .venv/Scripts/python.exe xbox_virtual_controller.py serve --bridge-on-serve
   ```
   Status: `{"type": "ready", "host": "127.0.0.1", "port": 18080}`

2. Iniciar loop do jogo:
   ```
   python loop_gym.py
   ```

3. Para parar: matar processo do loop + `xbox_virtual_controller.py stop`

---

## Fluxo do Loop

```
Loop:
  1. Capturar screenshot da tela do emulador
  2. Interpretar estado (diálogo, batalha, menu, mapa)
  3. Decidir ação (qual botão pressionar)
  4. Enviar comando ao controle virtual (tap/press)
  5. Aguardar resultado na tela
  6. Repetir até derrotar 1º ginásio
```

---

## Regras

- Nunca executar `.exe` suspeitos direto no host (sandbox quando necessário)
- Não usar `computer_use` para input — usar apenas vgamepad
- Bridge roda em background; mantê-lo ativo durante todo o loop
- Salvar logs (`loop_gym_log.txt`, `loop_gym_status.txt`) ao parar
- Se PC desligar: reiniciar bridge + loop para continuar do último estado salvo
