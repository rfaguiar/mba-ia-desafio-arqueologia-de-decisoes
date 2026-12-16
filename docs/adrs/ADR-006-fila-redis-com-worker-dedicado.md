# ADR-006: Fila no Redis com worker dedicado para o envio de lembretes

- Status: Accepted
- Data: 2020-02-12
- Decisores: Rafael Lima (CTO), Marcos Teixeira e Juliana Prado, no #arquitetura
- Relações: supersedes [ADR-005](ADR-005-lembretes-por-comando-agendado-sincrono.md)

## Contexto

O envio síncrono da ADR-005 passou a durar mais que o intervalo do cron: 14 minutos às 18h de 2020-02-10, com o comando chamado a cada
10 minutos. Duas execuções pegavam os mesmos agendamentos, e pacientes recebiam o lembrete duas ou três vezes (reclamação da Clínica
Movimento, `contexto/slack/arquitetura.md`, 2020-02-11). Um `withoutOverlapping` sozinho "resolve a duplicação, não o tempo": a execução
seguinte só pula e os lembretes atrasam (Juliana). Rafael decidiu "tirar o envio de dentro do comando", com o `withoutOverlapping` junto.

## Opções consideradas

Discussão de 2020-02-12 no #arquitetura:

1. **Driver `database`** do Laravel: "o mais fácil, não precisa subir nada novo, só a tabela jobs" (Marcos). Descartado por Rafael:
   o worker faria polling e lock na tabela `jobs` o tempo todo, pesando no Postgres, "que já fica apertado na VPS de tarde". Havia ainda
   "a dúvida de em qual schema essa tabela ficaria" (ADR-003).
2. **Amazon SQS**: descartado porque a empresa não estava na AWS ("não vou abrir conta na aws só pra ter fila. se um dia a gente for pra
   lá a gente revê").
3. **Redis**, num contêiner na VPS, com o worker em contêiner separado: "redis eu topo, é leve" (Juliana).

## Decisão

Opção 3: "redis + worker dedicado" (Rafael, 2020-02-12).

- O comando vira `lembretes:enfileirar`: só seleciona o que tem que sair e despacha um job por lembrete (`d79772d`), com
  `withoutOverlapping` no scheduler.
- Job `EnviarLembreteAgendamento` na fila `notificacoes`, separada da `default` "pq vai ter outras coisas lá" (`2fb26b9`).
- Trava no cache por agendamento para não despachar o mesmo lembrete duas vezes se o worker atrasar (pedido da Juliana; `8142e75`).
- Redis e worker no `docker-compose.yml` (`e4cf1d5`), com supervisor reiniciando o worker se cair (Slack, 2020-02-17).

## Consequências

### Positivas

- O enfileiramento caiu para cerca de 3 segundos ("o enfileirar tá rodando em 3 segundos agora", 2020-02-17) e não houve mais reclamação
  de duplicado (2020-02-18).
- O Redis passou a ser infraestrutura do sistema: depois serviu à sessão (2021, ver ADR-012) e ao cache das travas de lembrete.
- No incidente de 2022-04-12, os jobs que falharam ficaram no Redis e puderam ser reprocessados (postmortem, "O que funcionou").

### Negativas

- Mais dois componentes para operar (Redis e worker). O worker precisou ser pausado à mão no incidente de 2022, e o postmortem registra
  que não havia procedimento para isso.
- Os parâmetros do job e do worker exigem ajuste fino: em 2024-03-12, com o Twilio instável, o timeout do job (120 s) era maior que o do
  worker (60 s), e houve jobs presos e SMS repetidos, corrigidos em `83763e2` (`contexto/slack/arquitetura.md`).

## Evidências

- Commits:
  - `e4cf1d5` (2020-02-12): "redis e worker no docker-compose".
  - `2fb26b9` (2020-02-13): "job de envio do lembrete" (`QUEUE_CONNECTION=redis`).
  - `d79772d` (2020-02-17): "lembretes:enviar vira lembretes:enfileirar" (com `withoutOverlapping`).
  - `6252025` (2020-02-19): "tabela de failed jobs".
  - `8142e75` (2020-02-27): "evita lembrete duplicado na fila".
- Arquivos: `app/Jobs/EnviarLembreteAgendamento.php`, `app/Console/Commands/EnfileirarLembretes.php`, `app/Console/Kernel.php`,
  `config/queue.php`, `docker-compose.yml`, `scripts/supervisor/horalis-worker.conf`.
- Rastros: `contexto/slack/arquitetura.md` (2020-02-11, problema; 2020-02-12, decisão; 2020-02-17 e 2020-02-18, resultado; 2024-03-12, ajuste);
  `docs/postmortems/2022-04-12-deploy-travado.md`.
