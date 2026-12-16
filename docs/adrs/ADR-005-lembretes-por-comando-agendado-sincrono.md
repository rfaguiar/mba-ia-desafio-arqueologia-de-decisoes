# ADR-005: Lembretes enviados por comando agendado, de forma síncrona, por e-mail

- Status: Superseded
- Data: 2019-06-03
- Decisores: Juliana Prado (implementação) e Rafael Lima (CTO), segundo o #arquitetura
- Relações: superseded by [ADR-006](ADR-006-fila-redis-com-worker-dedicado.md)

## Contexto

O lembrete do atendimento por e-mail fazia parte do escopo do MVP. A ata do kickoff já previa "Lembretes: comando agendado no cron
(detalhes com a Juliana)" e "Envio de e-mail: SMTP do provedor da VPS por enquanto" (`contexto/atas/2019-04-02-kickoff-tecnico.md`).
Na época eram três clínicas parceiras.

## Opções consideradas

1. **Comando agendado que envia na hora (síncrono)**, a cada 10 minutos.
2. `Needs Input`: as fontes não registram outra opção discutida em 2019 (por exemplo, fila). O único registro de ponderação é o "por
   enquanto síncrono mesmo, são 3 clínicas" do Rafael (2019-06-03), que indica que o envio assíncrono era conhecido e foi adiado.

## Decisão

Opção 1. O comando `lembretes:enviar` roda a cada 10 minutos pelo scheduler do Laravel (`app/Console/Kernel.php`, chamado pelo cron
do servidor a cada minuto). Ele busca, em todas as clínicas, os agendamentos das próximas 24 horas que ainda não tiveram lembrete,
envia o e-mail na hora pelo SMTP do `.env` e grava `lembrete_enviado_em` (`2187466`; `docs/ARQUITETURA.md`, seção "Lembretes").

Motivo registrado: o volume era pequeno ("por enquanto síncrono mesmo, são 3 clínicas", Rafael, `contexto/slack/arquitetura.md`, 2019-06-03).

## Consequências

### Positivas

- Implementação simples, sem nenhum serviço novo além do cron já existente na VPS (ADR-004).

### Negativas

- O tempo do comando cresce com o número de agendamentos e com a lentidão do SMTP. Em 2020-02-10, a execução das 18h levou 14 minutos.
  Como o cron chama a cada 10 minutos, duas execuções pegaram os mesmos agendamentos e pacientes receberam o lembrete duas ou três vezes
  (`contexto/slack/arquitetura.md`, 2020-02-11). Juliana: "quando eu escrevi isso eram 3 clínicas e rodava em 20 segundos".

## Substituição

Substituída pela [ADR-006](ADR-006-fila-redis-com-worker-dedicado.md) (2020-02-12): o comando passa a só enfileirar, e um worker
dedicado envia. `lembretes:enviar` virou `lembretes:enfileirar` em `d79772d` (2020-02-17).

## Evidências

- Commits:
  - `2187466` (2019-06-04): "lembrete de consulta por email" (cria `EnviarLembretes`, `LembreteConsulta`, `lembrete_enviado_em`).
  - `4115d91` (2019-07-05): "nao mandar lembrete pra agendamento cancelado".
  - `d79772d` (2020-02-17): "lembretes:enviar vira lembretes:enfileirar" (fim da vigência).
- Arquivos: `app/Console/Commands/EnviarLembretes.php`, `app/Console/Kernel.php`, `app/Mail/LembreteConsulta.php`,
  `database/migrations/2019_06_04_151000_add_lembrete_enviado_em_to_agendamentos_table.php`, `docs/ARQUITETURA.md`.
- Rastros: `contexto/atas/2019-04-02-kickoff-tecnico.md` (seção 2); `contexto/slack/arquitetura.md` (2019-06-03, decisão do envio síncrono;
  2020-02-11, problema da duplicação).
