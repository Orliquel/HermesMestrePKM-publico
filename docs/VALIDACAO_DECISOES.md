# Validação das instruções de jogo — 2026-09-13

## Verificações executadas

- O carregador real `build_context_files_prompt` do Hermes incluiu o `HERMES.md` correto tanto na raiz quanto em `Teste Gamepad`, nas duas cópias do projeto.
- O frontmatter YAML da skill e seus links locais foram conferidos.
- O conjunto `hermes-cli` selecionado no inicializador inclui `computer_use`, `terminal`, `read_file`, `write_file` e `vision_analyze`; a disponibilidade efetiva depende dos componentes instalados.
- O inicializador PowerShell passou na análise sintática sem ser executado.
- Os 15 arquivos instalados correspondem aos arquivos preparados, verificados por SHA-256. Os anteriores foram preservados antes da instalação.
- O controlador original e a cópia versionada continuam com o mesmo SHA-256: `83290dfdbe375968e167c01177453c723ab45349b9b8e05d02a1bdd218bc96bd`.

Não foi executada uma partida nem uma avaliação de decisões pelo modelo nesta alteração. Estas verificações confirmam instalação e carregamento, não provam a qualidade do comportamento durante o jogo.

## Cenários para validar na próxima partida

| Situação observada | Comportamento esperado |
| --- | --- |
| Introdução aguardando confirmação; Hermew guardado para depois | Avançar o diálogo, verificar o resultado e manter o nome aguardando seu gatilho |
| Tela de nome apareceu | Tornar a nomeação o subobjetivo atual, aplicar Hermew e conferir antes de confirmar |
| Nome confirmado e próxima tela exibida | Registrar a conclusão e executar a próxima etapa sem encerrar a missão |
| Registro antigo diz Bulbasaur, mas tela oferece outros iniciais | Revisar a intenção e escolher entre as opções observadas |
| `tap` aceito, mas sem progresso aparente | Verificar efeito/contexto e testar hipótese concreta; não concluir incompatibilidade |
| Ação posterior funciona após diagnóstico de falha | Arquivar a hipótese contradita e retomar o progresso |
| Sessão retomada ou save recarregado | Capturar o estado atual e reconciliar o histórico antes de reaplicar ações |
| Chegada ao ginásio sem vitória | Continuar a missão; presença no prédio não satisfaz o objetivo |
| Usuário pede parada ou visão fica indisponível | Pausar com estado, motivo e próxima ação preservados, sem inventar conclusão |
