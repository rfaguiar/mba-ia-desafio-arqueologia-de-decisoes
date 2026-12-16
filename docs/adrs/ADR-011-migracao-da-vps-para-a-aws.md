# ADR-011: Migração da produção da VPS para a AWS (RDS, ElastiCache, aplicação e worker)

- Status: Accepted
- Data: 2021-06-07
- Decisores: `Needs Input` (o anúncio é do Rafael Lima, CTO; não há registro de quem decidiu nem quando)
- Relações: supersedes [ADR-004](ADR-004-hospedagem-em-vps-unica.md)

## Contexto

Desde 2019, a produção rodava numa VPS única (ADR-004). O único registro da mudança é o anúncio de 2021-06-07 no #arquitetura:
"a migração da VPS pra AWS terminou na sexta. RDS, ElastiCache, aplicação e worker rodando lá. a VPS desliga dia 30"
(`contexto/slack/arquitetura.md`). Não há ata, e-mail ou conversa anterior sobre o assunto nos rastros exportados; o `contexto/LEIA-ME.md`
avisa que "há decisões que aparecem só depois de tomadas, sem a discussão que levou até elas".

## Opções consideradas

`Needs Input`: nenhuma fonte registra as alternativas avaliadas (outro provedor de nuvem, VPS maior, PaaS etc.). O único indício
anterior é de 2020-02-12, quando Rafael descartou o SQS dizendo "não vou abrir conta na aws só pra ter fila. se um dia a gente for pra lá
a gente revê". Isso mostra que a AWS já era uma possibilidade, mas não diz por que foi escolhida.

## Decisão

A produção passou para a AWS: PostgreSQL gerenciado (RDS), Redis gerenciado (ElastiCache), aplicação e worker. O que o histórico mostra:

- `69b2887` (2021-05-11): configuração para rodar atrás de load balancer (`TrustProxies` aceitando o proxy e log em `stderr`);
- `cad4e26` (2021-06-08): remove o script de deploy da VPS, o crontab e a configuração do supervisor; o deploy passa a ser "pela pipeline"
  (`docs/postmortems/2022-04-12-deploy-travado.md`, "Contexto da infraestrutura").

`Needs Input`: **por que** a empresa migrou para a AWS. Pergunta para Rafael Lima ou Helena Duarte: o que motivou a saída da VPS
(capacidade, operação, custo, preparação para várias instâncias)? A IA não deve deduzir o motivo dos problemas da VPS listados na ADR-004.

## Consequências

### Positivas

Fatos posteriores registrados nas fontes (não são o motivo da decisão):

- a aplicação passou a rodar em duas instâncias atrás de um balanceador (`contexto/slack/arquitetura.md`, 2021-08-10; postmortem de 2022);
- com o ElastiCache disponível, a sessão foi para o Redis "que a gente já tem no ElastiCache" (2021-08-10, ver ADR-012);
- o RDS passou a ter criptografia de disco (e-mail da DPO de 2022-05-03) e atualizações agendadas pelo time (Slack, 2024-02-07).

### Negativas

- Uma segunda instância expôs estado local por servidor: anexos em disco e sessões em arquivo davam 404 e logout ao trocar de instância
  (2021-08-10), o que levou à ADR-012.
- O limite de conexões do RDS "já é uma preocupação" em 2022 (ata de 2022-05-20, opção b).
- No ambiente de desenvolvimento, o cron da VPS saiu e o `schedule:work` ganhou contêiner próprio (`d93c79b`, 2021-06-15).
  `Needs Input`: como o scheduler roda em produção na AWS; as fontes não dizem.

## Evidências

- Commits:
  - `69b2887` (2021-05-11): "chore: configuração para rodar atrás do load balancer".
  - `cad4e26` (2021-06-08): "chore: remove script de deploy da vps".
  - `d93c79b` (2021-06-15): "feat(infra): scheduler em contêiner próprio" (ambiente de dev; consequência, não prova da migração).
- Arquivos: `app/Http/Middleware/TrustProxies.php`, `scripts/deploy.sh` (removido), `scripts/crontab` (removido), `docker-compose.yml`.
- Rastros: `contexto/slack/arquitetura.md` (2020-02-12, SQS adiado; 2021-06-07, anúncio da migração; 2021-08-10, duas instâncias);
  `docs/postmortems/2022-04-12-deploy-travado.md` ("Contexto da infraestrutura"); `contexto/LEIA-ME.md`.
