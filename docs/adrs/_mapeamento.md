# Mapeamento de candidatos a ADR

Artefato intermediário (fora do padrão `ADR-*`). Cada candidato traz data, commits, arquivos, rastro e o que as
fontes dizem do porquê. O que nenhuma fonte responde aparece como `Needs Input`.

Fontes lidas: `contexto/LEIA-ME.md`, `contexto/atas/2019-04-02-kickoff-tecnico.md`,
`contexto/atas/2022-05-20-reuniao-tenancy.md`, `contexto/emails/2022-05-03-dpo-criptografia.md`,
`contexto/slack/arquitetura.md`, `contexto/slack/geral.md`, `docs/ARQUITETURA.md`,
`docs/postmortems/2022-04-12-deploy-travado.md`, mais `git log --stat` dos 163 commits até `683762f`.

Convenções: hash curto de 7 caracteres; datas de commit em `--date=short` (data do autor).

## Candidatos

| # | Candidato | 1º registro | Commits | Arquivos-chave | Rastro | Porquê nas fontes |
|---|---|---|---|---|---|---|
| C01 | Monólito Laravel com telas Blade, sem SPA | 2019-04-01 (`c5c258b`) | `c5c258b`, `92b00f0` | `composer.json`, `resources/views/layouts/painel.blade.php` | ata kickoff 2019-04-02, seção 2 | time domina PHP/Laravel; prazo de 3 meses; telas simples. Alternativa Node + React descartada |
| C02 | PostgreSQL como banco | 2019-04-01 (`c5c258b`, `DB_CONNECTION=pgsql`) | `c5c258b` | `config/database.php`, `.env.example` | ata kickoff 2019-04-02 ("Rafael já deixou configurado") | **Needs Input**: nenhuma fonte diz por que Postgres nem quais alternativas houve |
| C03 | Isolamento multi-tenant por schema por clínica | 2019-04-02 (ata) | `3b304c1`, `7a4da6a`, `797ec44`, `47031f4`, `a9fcba1` | `app/Http/Middleware/DefinirSchemaTenant.php`, `app/Console/Commands/TenantsMigrate.php`, `app/Tenancy/GerenciadorSchemas.php` | ata kickoff seção 3; `docs/ARQUITETURA.md` | LGPD, orientação do advogado: isolamento mais forte viável. Alternativa `clinica_id` descartada (risco de vazamento) |
| C04 | Hospedagem numa VPS única | 2019-04-02 (ata) | `48fa4b5`, `e4cf1d5` (supervisor na VPS) | `scripts/deploy.sh`, `scripts/crontab` | ata kickoff ("uma VPS contratada pelo Rafael"); `docs/ARQUITETURA.md` (Infraestrutura) | **Needs Input**: por que VPS e quais alternativas |
| C05 | Lembretes por comando agendado, envio síncrono por SMTP | 2019-04-02 (ata: "comando agendado no cron") | `2187466`, `4115d91` | `app/Console/Commands/EnviarLembretes.php`, `app/Console/Kernel.php` | slack #arquitetura 2019-06-03 ("por enquanto síncrono mesmo, são 3 clínicas") | volume pequeno (3 clínicas). Alternativas: **Needs Input** |
| C06 | Fila no Redis com worker dedicado | 2020-02-11 (slack) | `e4cf1d5`, `2fb26b9`, `d79772d`, `8142e75`, `6252025` | `app/Jobs/EnviarLembreteAgendamento.php`, `app/Console/Commands/EnfileirarLembretes.php`, `docker-compose.yml`, `config/queue.php` | slack #arquitetura 2020-02-11/12 | comando de 14 min sobrepondo execuções → lembretes duplicados. Database descartado (polling/lock no Postgres, dúvida de schema); SQS descartado (não estavam na AWS) |
| C07 | Interface `CanalLembrete` (canal de envio plugável) | 2020-03-10 (slack) | `850b301` | `app/Lembretes/CanalLembrete.php`, `app/Lembretes/Canais/EmailCanal.php` | slack #arquitetura 2020-03-10 | preparar a entrada de novos canais (WhatsApp) sem o job chamar o provedor direto |
| C08 | SMS via Twilio como canal dos lembretes | 2020-03-10 (slack) | `8aad430`, `ecca671`, `13eb367` | `app/Lembretes/Canais/SmsTwilio.php`, `config/lembretes.php` | slack #arquitetura 2020-03-10 a 03-16 | pacientes não leem e-mail; faltas de 22% numa clínica. Alternativa "só e-mail com mais envios" descartada; WhatsApp adiado (burocrático); Twilio: API simples e número brasileiro |
| C09 | API REST no monólito, versão na URL (`/api/v1`) | 2021-02-17 (slack) | `c1f87bc`, `5d1b376`, `b267361`, `4f09b9c` | `routes/api.php`, `app/Http/Controllers/Api/V1/HorarioController.php` | slack #arquitetura 2021-02-17; 2023-08-01 (app 3.0 ainda em v1) | app de loja não força atualização, então o contrato não pode quebrar; versão na URL é mais fácil de ver no log e de rotear. Header descartado. Diverge do plano de 2019 (GraphQL, `docs/ARQUITETURA.md`) |
| C10 | Autenticação do app com Sanctum (token opaco) | 2021-02-17 (slack) | `4381c6b`, `e75f608`, `9356b12` | `config/sanctum.php`, `app/Http/Controllers/Api/V1/AuthController.php` | slack #arquitetura 2021-02-17/18 | revogar = apagar linha; oficial do Laravel. JWT (pacote tymon/jwt-auth) descartado: difícil de revogar |
| C11 | Migração da VPS para a AWS (RDS, ElastiCache) | 2021-05-11 (`69b2887`) | `69b2887`, `cad4e26` | `app/Http/Middleware/TrustProxies.php`, `scripts/deploy.sh` (removido) | slack #arquitetura 2021-06-07 (só o anúncio); postmortem 2022 (infra) | **Needs Input**: nenhuma fonte diz por que a AWS nem que alternativas houve |
| C12 | Anexos no S3 com URL pré-assinada | 2021-08-10 (slack) | `72295a3`, `1eec607`, `220dd2e`, `6ac7756`, `e1f518b` | `app/Anexos/ArmazenamentoAnexos.php`, `config/filesystems.php`, `app/Console/Commands/MigrarAnexosParaS3.php` | slack #arquitetura 2021-08-10 a 08-19 | 2ª instância no balanceador → anexo gravado no disco de uma instância dava 404 na outra. URL temporária: arquivo nunca público |
| C13 | Sessão no Redis | 2021-08-10 (slack) | `4e96d46` | `config/session.php` | slack #arquitetura 2021-08-10 | mesmo incidente (sessão em arquivo por instância) |
| C14 | Criptografia de campo (`cpf`, `notas_clinicas`) + `cpf_hash` (HMAC) | 2022-05-03 (e-mail) | `1be1d22`, `98ff77d`, `1896d92`, `0b019de` | `app/Models/Paciente.php`, `app/Models/Agendamento.php`, `app/Criptografia/HashCpf.php`, `app/Console/Commands/CriptografarDadosPacientes.php` | e-mail DPO 2022-05-03/04; ata 2022-05-20 ("Condição para a migração") | orientação da DPO para a unificação; criptografia de disco do RDS não basta; busca por CPF via hash com chave |
| C15 | Schema único com `tenant_id` e escopo global | 2022-04-14 (postmortem, ação "avaliar o modelo") | `396964c`, `e75b0d0`, `08fab1a`, `f60eb60`, `f61f605`, `827b1b7`, `9356b12`, `d7a7363` | `app/Tenancy/BelongsToTenant.php`, `app/Tenancy/TenantScope.php`, `app/Http/Middleware/IdentificarTenant.php`, `database/migrations/2022_06_09_162000_add_tenant_id_to_tabelas_da_clinica.php` | postmortem 2022-04-12; ata 2022-05-20; slack 2022-06-27; slack #geral 2023-10-17 | ata: tempo de migration cresce com o nº de clínicas e há estado misto no deploy. Descartadas: (a) migrations em paralelo, (b) banco por clínica, (c) RLS. **Divergência**: #geral 2023-10-17 diz que foi para economizar RDS |
| C16 | Busca de pacientes com Scout + Meilisearch | 2023-05-09 (slack #geral) | `a08461f`, `0494bd3`, `8629f57`, `c99efbb`, `307e564`, `a9de541` | `config/scout.php` (removido), `app/Http/Controllers/PacienteController.php` | slack #geral 2023-05-09, 05-24, 06-06 | teste de 2 semanas; revertido: mais um serviço para manter, ganho pequeno para o volume (≈ 30 mil pacientes na maior clínica) |
| C17 | WhatsApp (Cloud API da Meta) como canal principal, SMS de fallback, com opt-in | 2023-09-05 (`174d1ba`) | `174d1ba`, `e1dc55f`, `16d93d2`, `0e38e8f` | `app/Lembretes/Canais/WhatsAppCloud.php`, `app/Lembretes/CanalComFallback.php`, `app/Lembretes/FabricaDeCanais.php`, `config/lembretes.php` | slack #geral 2023-09-12 | piloto: faltas de 18% → 11%; SMS caro e pouco lido. BSP descartado (custo por mensagem, mais um intermediário com dado de paciente) |
| C18 | Remoção do canal de e-mail | 2023-12-05 | `5b4aca3` | `app/Lembretes/Canais/EmailCanal.php` (removido) | nenhum | **Needs Input** (sem rastro); classe sem uso desde `16d93d2` (`config/lembretes.php` lista só whatsapp e sms) |
| C19 | Scheduler em contêiner próprio (`schedule:work`) | 2021-06-15 | `d93c79b` | `docker-compose.yml` | nenhum | **Needs Input**; muda o ambiente de dev depois de `cad4e26` tirar o `scripts/crontab` |
| C20 | Evento `AgendamentoStatusAlterado` com listeners | 2022-10-04 | `8aad4ed`, `9c5c3ab`, `3f24942` | `app/Events/AgendamentoStatusAlterado.php`, `app/Providers/EventServiceProvider.php` | nenhum | **Needs Input** |
| C21 | Upgrades de framework (Laravel 6, 8, 9, 10; PHP 7.4 → 8.2) | 2019-12-10 | `5f57d55`, `2069974`, `9cae2ef`, `40d1dc9` | `composer.json` | slack #arquitetura 2023-07-05 | manutenção de rotina |
| C22 | php-cs-fixer → Pint | 2023-01-10 | `d747518`, `d179407`, `97ab0bf` | `pint.json` | slack #geral 2023-01-10 | formatador oficial do Laravel |
| C23 | Versões de Postgres e Redis, tags fixas de imagem | 2022-01-18 | `ea99585`, `3962b4f`, `c83bd4a`, `989d7cc` | `docker-compose.yml` | slack #arquitetura 2024-02-07 (atualização do RDS) | bump de versão |
| C24 | Timeout, tries e backoff dos jobs | 2024-03-12 | `83763e2` | `app/Jobs/EnviarLembreteAgendamento.php` | slack #arquitetura 2024-03-12 | ajuste de configuração depois da instabilidade do Twilio |
| C25 | Itens menores de infraestrutura de dev | 2021-06-22 | `3f8c39d` (health check), `9ca4b39` (sai mailhog), `239b90b` (gzip), `eff7ee9` (entrypoint migra), `23ac85a` (minio → s3mock) | `docker-compose.yml`, `docker/nginx/default.conf`, `docker/entrypoint.sh` | slack #arquitetura 2025-03-11 | ambiente/configuração |
| C26 | Extração do serviço de disponibilidade | 2025-01-21 | `e3b2252`, `a09664a`, `8cd4f7d` | `app/Agenda/Disponibilidade.php` | nenhum | refatoração interna |
| C27 | Planos de 2019: app em React Native com GraphQL e agenda como microsserviço | 2019-07-03 (`dd800dc`) | `fd9a487`, `dd800dc` | `docs/ARQUITETURA.md` | `docs/ARQUITETURA.md`, "Próximos passos" | intenção nunca implementada (a API saiu REST, C09; continua monólito) |
| C28 | Deploy fora do horário comercial e congelamentos de fim de ano | 2022-04-14 | `a3612e0` | `docs/postmortems/2022-04-12-deploy-travado.md` | postmortem (ações); slack 2022-12-15, #geral 2024-12-13 | processo, não arquitetura |

## Triagem pelos 3 Es

Estrutural = muda a forma do sistema (containers, dados, integrações, contratos) e não só um detalhe local.
Evidente = há registro de que foi uma escolha (commit que implementa mais rastro, ou um conjunto de commits que não deixa dúvida).
Estável = valeu por um período relevante, ou foi substituída por outra decisão registrada. Experimento temporário revertido não é estável.

### Viram ADR (15)

| ADR | Candidato | Data adotada | Fonte da data | Status | Relações |
|---|---|---|---|---|---|
| 001 | C01 Monólito Laravel + Blade | 2019-04-01 | `c5c258b` / `92b00f0` | Accepted | relates to 009 |
| 002 | C02 PostgreSQL | 2019-04-01 | `c5c258b` | Accepted | — |
| 003 | C03 Schema por clínica | 2019-04-02 | ata kickoff | Superseded | superseded by 014 |
| 004 | C04 VPS única | 2019-04-02 | ata kickoff | Superseded | superseded by 011 |
| 005 | C05 Lembretes síncronos por comando agendado | 2019-06-03 | slack #arquitetura | Superseded | superseded by 006 |
| 006 | C06 Fila Redis + worker | 2020-02-12 | slack #arquitetura | Accepted | supersedes 005 |
| 007 | C07 Interface `CanalLembrete` | 2020-03-10 | slack #arquitetura / `850b301` | Accepted | depends on 006 |
| 008 | C08 SMS via Twilio | 2020-03-10 | slack #arquitetura | Accepted | depends on 007; amended by 015 |
| 009 | C09 API REST `/api/v1` | 2021-02-17 | slack #arquitetura | Accepted | relates to 001 |
| 010 | C10 Sanctum | 2021-02-17 | slack #arquitetura | Accepted | depends on 009 |
| 011 | C11 VPS → AWS | 2021-06-07 | slack #arquitetura | Accepted | supersedes 004 |
| 012 | C12 Anexos no S3 | 2021-08-10 | slack #arquitetura / `72295a3` | Accepted | depends on 011 |
| 013 | C14 Criptografia de campo | 2022-05-03 | e-mail da DPO | Accepted | — |
| 014 | C15 Schema único com `tenant_id` | 2022-05-20 | ata tenancy | Accepted | supersedes 003; depends on 013 |
| 015 | C17 WhatsApp com fallback SMS | 2023-09-12 | slack #geral / `16d93d2` | Accepted | amends 008; depends on 007 |

Critério de data: a data do primeiro registro da decisão nas fontes **citado na ADR** (a ata, o Slack ou o primeiro commit), que
fica antes do último commit que a implementa. Nas ADR-001 e 002, o primeiro registro é o commit `c5c258b` (2019-04-01), um dia antes
da ata do kickoff. Por isso a data é a do commit, e não a da ata.

Divergências a registrar:

- ADR-014: motivo da unificação. A ata de 2022-05-20 diz que foi o deploy (tempo de migration e estado misto) e que economia
  "não foi motivo da escolha". O slack #geral de 2023-10-17 (Helena/Thiago) diz que foi para economizar no RDS. Adota-se a ata:
  é registro formal, do dia da decisão e escrito por quem decidiu. A mensagem de 2023 é de memória, 17 meses depois, e de quem não decidiu.
- ADR-009: `docs/ARQUITETURA.md` (2019) previa o app em React Native consumindo GraphQL; a API saiu REST. Nenhuma fonte explica
  o abandono do GraphQL → `Needs Input`.
- ADR-012: o rastro de 2021-08-10 fala em "minio no compose de dev" (confirmado em `72295a3`); hoje o compose usa s3mock (`23ac85a`).
  Não é divergência de motivo, mas o HLD precisa descrever o estado atual.

### Não viram ADR (vão para o índice como descartados)

| Candidato | Evidência | Qual E falha | Justificativa |
|---|---|---|---|
| C13 Sessão no Redis | `4e96d46`; slack 2021-08-10 | Estrutural | troca de driver por configuração (4 linhas). O que mudou a arquitetura naquele dia foi tirar o estado local da instância, registrado na ADR-012 |
| C16 Scout + Meilisearch (teste) | `a08461f`, `0494bd3`, `8629f57`; reverts `c99efbb`, `307e564`, `a9de541`; slack #geral 2023-05-09 a 2023-06-07 | Estável, Estrutural | teste de duas semanas, revertido em 2023-06-06; nada dele ficou no código (era a ADR-015 `Rejected`, retirada na correção do desafio) |
| C18 Remoção do canal de e-mail | `5b4aca3` | Estrutural, Evidente | apaga uma classe sem uso desde `16d93d2`; a decisão de canal está nas ADR-008 e 015; não há rastro de discussão |
| C19 Scheduler em contêiner próprio | `d93c79b` | Evidente | só muda o compose de dev, sem rastro; aparece como consequência da ADR-011 |
| C20 Evento de status com listeners | `8aad4ed`, `9c5c3ab`, `3f24942` | Estrutural, Evidente | padrão interno do Laravel dentro do mesmo processo, sem rastro de discussão nem de alternativas |
| C21 Upgrades de Laravel/PHP | `5f57d55`, `2069974`, `9cae2ef`, `40d1dc9` | Estrutural | manutenção de rotina; o slack de 2023-07-05 confirma que "a api não mudou nada pra fora" |
| C22 php-cs-fixer → Pint | `d179407`, `97ab0bf`; slack #geral 2023-01-10 | Estrutural | estilo de código e ferramenta de formatação |
| C23 Versões de Postgres/Redis e tags de imagem | `ea99585`, `3962b4f`, `c83bd4a`, `989d7cc` | Estrutural | bump de versão sem mudar a forma do sistema |
| C24 Timeout/tries/backoff dos jobs | `83763e2`; slack 2024-03-12 | Estrutural | ajuste de configuração de uma decisão existente (ADR-006) |
| C25 Health check, mailhog, gzip, entrypoint, minio → s3mock | `3f8c39d`, `9ca4b39`, `239b90b`, `eff7ee9`, `23ac85a` | Estrutural | ambiente de desenvolvimento e configuração |
| C26 Extração do serviço de disponibilidade | `e3b2252`, `8cd4f7d` | Estrutural | refatoração interna sem efeito fora do módulo |
| C27 GraphQL e microsserviço de agenda (planos de 2019) | `dd800dc`; `docs/ARQUITETURA.md` | Evidente, Estável | intenção sem nenhum commit que a implemente; o caminho real está nas ADR-001 e 009 |
| C28 Janela de deploy e congelamentos | `a3612e0`; postmortem 2022-04-12 | Estrutural | regra de processo, não de arquitetura |
| C29 Versionar o `composer.lock` | `40d1dc9`; slack 2023-07-05 | Estrutural | gestão de dependências (incluído na auditoria final) |
| C30 Convenção de nome de branch | slack 2021-07-14 | Estrutural, Estável | convenção de equipe pouco seguida (incluído na auditoria final) |
