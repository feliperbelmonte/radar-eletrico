# Desativação do Radar Elétrico (16/12/2026)

- Decisão do Felipe: "pode desativar o radar eletrico, nao estou usando mais ele".
- Origem: uma janela preta piscava no PC. Causa provável: tarefa do Agendador do Windows `radar-eletrico push` (`cmd /c cd /d "...\Documents\radar-eletrico" && git push`).
- Pasta local conferida em 16/12: sem alterações nem commits pendentes de envio.
- Workflow `radar.yml` (licitações PNCP): já estava desativado no GitHub (`disabled_manually`).
- Tarefa do Windows: o Felipe desativa no PowerShell; não dá para fazer pelo Claude.
  - Desativar: `Disable-ScheduledTask -TaskName "radar-eletrico push"`
  - Reativar: `Enable-ScheduledTask -TaskName "radar-eletrico push"`
- Não alterados: workflow `leads.yml` (prospecção, semanal) e tarefas agendadas da Workana.
