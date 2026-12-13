# Por que o Hermes parava

O log da sessão mostra comandos executados e capturas corretas, mas também mostra o turno retornando ao prompt após um resumo como “a missão continua”. Isso é término do turno do agente, não conclusão da missão. `max-turns` limita iterações dentro de um turno; não transforma a conversa em um processo infinito. Uma frase do modelo não altera esse limite.

`jogar_continuamente.ps1` resolve essa camada: executa um turno, espera sua saída e chama novamente `hermes chat --resume latest` com a mesma missão. O contexto salvo da sessão e os arquivos de estado fazem a ponte entre turnos. O supervisor não aperta botões e não substitui a visão; cada turno continua responsável por observar, executar e verificar.

O supervisor para apenas quando o usuário pressionar Ctrl+C ou quando o processo for encerrado. Como o agente pode informar um bloqueio sem uma convenção de saída confiável, acompanhe a janela e pare manualmente se ele detectar uma condição que exige intervenção (por exemplo, ROM inválida, mGBA fechado ou confirmação do usuário).
