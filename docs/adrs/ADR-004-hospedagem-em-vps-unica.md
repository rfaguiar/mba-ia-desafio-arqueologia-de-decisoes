# ADR-004: Hospedagem de produção numa VPS única

- Status: Superseded
- Data: 2019-04-02
- Decisores: Rafael Lima (CTO), segundo a ata do kickoff ("uma VPS contratada pelo Rafael")
- Relações: superseded by [ADR-011](ADR-011-migracao-da-vps-para-a-aws.md)

## Contexto

Para o MVP de três meses (ADR-001), a ata do kickoff técnico registra, entre os "outros pontos de stack": "Hospedagem: uma VPS
contratada pelo Rafael; ele cuida do servidor e dos backups", e "Envio de e-mail: SMTP do provedor da VPS por enquanto".

## Opções consideradas

`Needs Input`: nenhuma fonte registra alternativas avaliadas (nuvem gerenciada, PaaS etc.) nem por que a VPS foi escolhida.
A ata só constata a escolha.

## Decisão

Produção numa única VPS, com nginx, PHP-FPM, PostgreSQL e o cron no mesmo servidor, e backup diário do banco feito pelo provedor
(`docs/ARQUITETURA.md`, seção "Infraestrutura"). O deploy era feito por SSH com `scripts/deploy.sh` (`48fa4b5`), e o cron do usuário
de deploy chamava `php artisan schedule:run` a cada minuto (`scripts/crontab`). Em 2020, o worker da fila passou a rodar na mesma VPS,
sob supervisor (`e4cf1d5`, `scripts/supervisor/horalis-worker.conf`).

`Needs Input`: por que uma VPS e não outra forma de hospedagem.

## Consequências

### Positivas

- `Needs Input`: as fontes não registram benefícios atribuídos à escolha.

### Negativas

Registradas no Slack enquanto a VPS esteve em uso (`contexto/slack/arquitetura.md`):

- recursos compartilhados: "o smtp da VPS fica lento de tarde" e o Postgres "já fica apertado na VPS de tarde" (2020-02-11 e 2020-02-12);
  o segundo motivo pesou contra a fila no banco (ADR-006);
- operação manual: disco a 85%, com dumps velhos limpos à mão (2020-05-06 e 2020-05-11);
- a fila na AWS (SQS) foi descartada em 2020 porque "a gente nem tá na aws" (2020-02-12).

## Substituição

Substituída pela [ADR-011](ADR-011-migracao-da-vps-para-a-aws.md): a migração para a AWS terminou no início de junho de 2021, e o script
de deploy, o crontab e a configuração do supervisor da VPS foram removidos em `cad4e26` (2021-06-08).

## Evidências

- Commits:
  - `48fa4b5` (2019-06-25): "script de deploy na vps" (cria `scripts/deploy.sh` e `scripts/crontab`).
  - `e4cf1d5` (2020-02-12): "redis e worker no docker-compose" (cria `scripts/supervisor/horalis-worker.conf`).
  - `cad4e26` (2021-06-08): "chore: remove script de deploy da vps" (fim da vigência).
- Arquivos: `scripts/deploy.sh`, `scripts/crontab`, `scripts/supervisor/horalis-worker.conf`, `docs/ARQUITETURA.md`.
- Rastros: `contexto/atas/2019-04-02-kickoff-tecnico.md` (seção 2), de 2019-04-02; `docs/ARQUITETURA.md` ("Infraestrutura");
  `contexto/slack/arquitetura.md` (2020-02-11, 2020-02-12, 2020-05-06, 2021-06-07).
