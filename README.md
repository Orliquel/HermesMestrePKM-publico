# HermesMestrePKM

Controle virtual para o Hermes jogar Pokémon Emerald no mGBA. Objetivo do projeto: derrotar o primeiro ginásio.

## Funcionamento

```text
Hermes decide a ação
    → comando CLI ou JSON por socket TCP local
    → processo Python em 127.0.0.1:18080
    → vgamepad / ViGEmBus
    → controle Xbox 360 virtual reconhecido pelo mGBA
```

O servidor roda no próprio computador, no processo Python iniciado com `serve`. `127.0.0.1` aponta para a própria máquina; não existe servidor na nuvem. A porta padrão é 18080. O processo permanece aberto para manter o controle virtual conectado. O parâmetro `serve` não coloca o processo em segundo plano automaticamente.

O script não vê a tela, não consulta uma IA e não escolhe estratégias. A escolha da ação pertence ao Hermes. O bridge opcional repassa teclas físicas para botões do controle; o Hermes pode enviar comandos por socket sem habilitá-lo.

## Executar no Windows

Pré-requisitos: Python, driver ViGEmBus instalado e botões configurados no mGBA. A dependência Python observada no ambiente original é `vgamepad 0.1.0`; o driver é instalado separadamente.

Na raiz do repositório, em PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe "Teste Gamepad/xbox_virtual_controller.py" serve
```

Em outro terminal:

```powershell
.\.venv\Scripts\python.exe "Teste Gamepad/xbox_virtual_controller.py" status
.\.venv\Scripts\python.exe "Teste Gamepad/xbox_virtual_controller.py" tap --target a --duration 0.12
.\.venv\Scripts\python.exe "Teste Gamepad/xbox_virtual_controller.py" tap --target up --duration 0.12
.\.venv\Scripts\python.exe "Teste Gamepad/xbox_virtual_controller.py" reset
.\.venv\Scripts\python.exe "Teste Gamepad/xbox_virtual_controller.py" stop
```

`tap` aperta e solta; `press` mantém pressionado até `release`; `dpad` mantém a direção até outra direção ou `none`. Também existem `axis`, `trigger`, `map`, `unmap` e `bridge`. `reset` solta as entradas; `stop` encerra o servidor e desconecta o controle.

### Protocolo local

O comando `tap --target a --duration 0.12` abre uma conexão TCP, envia uma linha UTF-8 e aguarda uma linha de resposta:

```json
{"cmd":"tap","button":"a","duration":0.12}
```

Cada JSON termina com uma quebra de linha (`\n`). A resposta é:

```json
{"ok":true,"action":"tap","target":"a","duration":0.12}
```

O cliente de terminal abre uma conexão para cada comando; o processo servidor permanece ativo. Para reduzir o custo de iniciar Python a cada ação, um cliente já em execução pode enviar o mesmo protocolo diretamente.

### Bridge opcional

Inicie com `serve --bridge-on-serve` ou envie `bridge --enabled true`. O mapeamento padrão usa WASD para os direcionais, J/K/U/I para A/B/X/Y, Enter para Start e Backspace para Select. Consulte `status` para o mapeamento completo.

O bridge consulta as teclas aproximadamente a cada 10 ms, mas a versão otimizada só envia um relatório ao controle quando os botões ou direcionais mudam. O bridge atual processa botões e D-pad; `trigger` e `axis` são comandos separados. Setas do teclado não são mapeadas automaticamente.

## Arquivos

- `Teste Gamepad/xbox_virtual_controller.py`: servidor e cliente do controle, versão otimizada.
- `Teste Gamepad/Novo(a) Arquivo Fonte Python.py`: teste original; aperta A repetidamente por 20 segundos e mantém o controle conectado por mais 40 segundos.
- `Teste Gamepad/loop_gym.py`: experimento antigo que repete A a cada oito segundos. Não interpreta o jogo e não é o cérebro do Hermes.
- `Teste Gamepad/skill.json`: catálogo de comandos, com instruções de execução relativas ao repositório.
- `skills/xbox-virtual-controller/`: instruções atualizadas do controle e do ciclo de jogo.
- `Memória/`: arquivos iniciais do acompanhamento do time.
- `docs/PROJETO_POKEMON_EMERALD.original.md`: documento histórico fornecido no início do trabalho; contém caminhos e descrições desatualizados. Use este README para executar o controle.
- `tests/`: testes com controle simulado e implementação anterior como referência de compatibilidade.

## Otimizações e validação

A refatoração reduziu o arquivo de 585 para 554 linhas. Removeu aliases redundantes e duplicação entre pressionar/soltar, eliminou relatórios ociosos da ponte e corrigiu o uso de várias teclas para um botão. Botões mantidos pelo teclado e pelo socket passam a preservar a entrada um do outro.

```powershell
python -m unittest discover -s tests -v
```

Os 10 testes verificam aliases, CLI, respostas e estados do controle, ponte ociosa, remapeamento, coexistência de entradas, limites de duração, erros e comunicação TCP. Não criam um controle físico/virtual real. A validação da refatoração dentro do mGBA ainda está pendente.

## Consumo medido

Medição local em 12/09/2026, Windows, Python 3.14.3 e vgamepad 0.1.0: servidor real com controle virtual conectado, bridge desativado e sem comandos de jogo, durante 10,017 segundos. Foram incluídos o inicializador do ambiente virtual e o processo Python dono da porta TCP.

| Medida | Resultado |
| --- | --- |
| RAM residente total (working set) | 30,172 MiB |
| Memória privada comprometida | 16,539 MiB |
| Soma dos picos de RAM dos processos | 30,945 MiB |
| Tempo de CPU observado no intervalo | 0,000 s |
| CPU no intervalo | abaixo da resolução da medição |

Esses números descrevem repouso com o bridge desativado, não uso sob carga. Não incluem o Hermes/modelo, o emulador ou a memória do driver no kernel. O teste usou temporariamente a porta local 18081 e encerrou o processo ao terminar; a porta padrão do script permanece 18080. Dados completos em `docs/consumo-local.json`.

## Decisões e continuidade do Hermes

As instruções de jogo separam **objetivo principal**, **um subobjetivo atual**, **intenções futuras com gatilho** e **resultados verificados**. O nome Hermew fica guardado até a tela adequada; enquanto isso, o agente avança o diálogo atual. Concluir uma etapa leva à próxima ação na mesma execução, sem encerrar a missão.

`HERMES.md` encaminha a sessão para `JOGAR_POKEMON.md`. `estado_jogo.md` é o quadro operacional; `justificativa.md` guarda escolhas e motivos curtos; `historico_jogo.md` guarda resultados. Os registros anteriores foram preservados em `historico/`, sem autoridade sobre a execução atual. O estado versionado é uma fotografia da migração; a partida original continua usando os arquivos em sua própria pasta.

Para abrir uma nova sessão na raiz correta e carregar a skill instalada:

```powershell
.\iniciar_hermes_pokemon.ps1
```

O inicializador não inicia o jogo sozinho. Na sessão, peça para retomar o save atual seguindo `JOGAR_POKEMON.md`. Uma sessão já aberta precisa reler as novas instruções. A alteração é no contexto e na memória operacional do agente; não troca o modelo nem implementa um jogador automático no controlador.

Se um turno terminar, `jogar_continuamente.ps1` retoma a sessão dedicada `HermesMestrePKM-Pokemon-Visual`, criando-a quando necessário para carregar a skill visual atualizada. O supervisor repete a instrução após cada turno e para após três falhas consecutivas do processo ou ao detectar bloqueio visual/rate limit. Use Ctrl+C para encerrar o supervisor, inclusive quando a missão estiver concluída: ele ainda não interpreta automaticamente a vitória registrada pelo agente.

Se a execução de scripts estiver desabilitada no Windows, execute `jogar_continuamente.bat`; ele usa bypass temporário para esse arquivo e não muda a política do sistema.

Para uso diário, o atalho `Hermes Pokémon Emerald` chama `iniciar_pokemon.bat`. O lançador mantém Hermes e supervisor na mesma janela e bloqueia novos supervisores enquanto ela estiver ativa. Ele verifica o GamePad pelo protocolo TCP real, preserva o servidor funcional e seu inicializador Python, e remove instâncias antigas do mesmo controlador e porta. Processos de outros programas não são encerrados.

A saída fica visível e é registrada em `iniciar_pokemon.log`; erros mantêm a janela aberta. `iniciar_pokemon.bat -Diagnostico` verifica arquivos, executa a ajuda do Hermes e consulta o controle sem iniciar uma partida. Os testes do lançador usam um Hermes simulado, incluindo caminhos com espaços, erros, cliques repetidos e limpeza seletiva de processos.

O repositório não inclui ambientes virtuais, credenciais, executáveis, ROMs ou saves.
