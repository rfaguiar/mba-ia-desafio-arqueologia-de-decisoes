# HLD: Horalis como está hoje

**Retrato de alto nível da Horalis no HEAD do repositório, conferido no código**

|                |                                                                                              |
| -------------- | -------------------------------------------------------------------------------------------- |
| **Status**     | Descrição do estado atual (não é proposta)                                                   |
| **Base**       | HEAD do repositório em `683762f` (último commit do base, 2026-11-26); código de 2025-11-18 (`989d7cc`) |
| **Escopo**     | Painel web, API do app do paciente, lembretes, anexos, multi-tenancy, infraestrutura. Fora: funcionamento interno do app mobile |
| **Relacionados** | [Índice das ADRs](adrs/README.md) · Diagramas C4 em [docs/c4](c4/) (níveis 1, 2 e 3) |
| **Público**    | Quem chega ao time, humano ou agente de IA, antes de mexer no código                         |

Convenções de fonte: **[código]** = arquivo do repositório no HEAD; **[compose]** = `docker-compose.yml` (ambiente de desenvolvimento,
o único ambiente descrito no repositório); **[rastro]** = afirmação sobre produção que só existe em `contexto/` ou `docs/postmortems/`,
sem confirmação no código. O `docs/ARQUITETURA.md` é de 2019 e está **desatualizado** em vários pontos (seção 11).

---

## 1. Objetivo técnico

A Horalis é um SaaS multi-clínica de agendamento. Tecnicamente, o sistema precisa:

- servir o **painel web** da recepção, dos profissionais e do administrador de cada clínica (agenda do dia, agendamentos e status,
  pacientes, profissionais, lista de espera, anexos);
- expor uma **API versionada** para o app do paciente (login, horários livres, marcar, reagendar, listar e cancelar);
- enviar **lembretes automáticos** de consulta, com antecedência de 24 horas (`config/lembretes.php`, `antecedencia_horas`), por WhatsApp,
  com SMS de fallback;
- manter os dados de cada clínica **isolados** das outras e proteger dados sensíveis de saúde (LGPD);
- aguentar centenas de clínicas num único deploy (900 clínicas ativas em 2025-02-03, segundo `contexto/slack/geral.md` [rastro]).

## 2. Arquitetura geral

Um **monólito Laravel 10 / PHP 8.2** ([ADR-001](adrs/ADR-001-monolito-laravel-com-telas-blade.md)), com telas Blade renderizadas no
servidor, em três modos de execução da mesma imagem: atendimento HTTP (PHP-FPM atrás do nginx), **worker** de filas e **scheduler**. Estado
compartilhado em serviços externos ao processo: **PostgreSQL** ([ADR-002](adrs/ADR-002-postgresql-como-banco-de-dados.md)), **Redis**
(fila, cache e sessão, [ADR-006](adrs/ADR-006-fila-redis-com-worker-dedicado.md)) e armazenamento de objetos **S3**
([ADR-012](adrs/ADR-012-anexos-no-s3-com-url-pre-assinada.md)). Multi-tenancy por **coluna `tenant_id` num schema único**, com escopo
global na aplicação ([ADR-014](adrs/ADR-014-schema-unico-com-tenant-id.md)).

```mermaid
flowchart LR
    rec["Equipe da clínica<br/>(navegador)"] -->|HTTPS| nginx
    app_pac["App do paciente"] -->|HTTPS /api/v1| nginx
    subgraph Horalis
        nginx["nginx"] -->|FastCGI| app["app<br/>PHP-FPM + Laravel"]
        scheduler["scheduler<br/>schedule:work"] -->|enfileira| redis
        worker["worker<br/>queue:work redis"]
        app --> pg[("PostgreSQL")]
        app --> redis[("Redis")]
        app --> s3[("S3 / s3mock")]
        worker --> redis
        worker --> pg
        scheduler --> pg
    end
    worker -->|HTTPS| meta["WhatsApp Cloud API (Meta)"]
    worker -->|HTTPS| twilio["Twilio (SMS)"]
    app -->|HTTPS| sentry["Sentry"]
    worker -->|HTTPS| sentry
    rec -->|HTTPS URL pré-assinada| s3
```

### Containers de hoje

| Container | Tecnologia | Papel | Fonte |
|---|---|---|---|
| nginx | nginx 1.27 | Servidor web na porta 80 (8080 no host); arquivos de `public/`; repassa PHP por FastCGI para `app:9000`; gzip | [compose], `docker/nginx/default.conf` |
| app | PHP 8.2-FPM + Laravel 10 | Painel, API `/api/v1`, `/health`. Na primeira subida, roda `migrate` e `db:seed` (`docker/entrypoint.sh`) | [compose], `docker/Dockerfile` |
| worker | mesma imagem | `php artisan queue:work redis --queue=notificacoes,default --tries=3 --timeout=60` | [compose] |
| scheduler | mesma imagem | `php artisan schedule:work`: roda `lembretes:enfileirar` a cada 10 minutos | [compose], `app/Console/Kernel.php` |
| postgres | PostgreSQL 16 | Banco único `horalis` (e `horalis_test` para os testes) | [compose], `docker/postgres/criar-banco-testes.sql` |
| redis | Redis 7.2 | Fila, cache (travas de lembrete) e sessão | [compose], `.env.example` |
| s3 | s3mock 4.7 (dev) | Bucket `horalis-anexos`; em produção, Amazon S3 | [compose]; produção: [rastro] |

**Produção** [rastro]: AWS desde 2021 ([ADR-011](adrs/ADR-011-migracao-da-vps-para-a-aws.md)): RDS (PostgreSQL), ElastiCache (Redis),
bucket S3 privado e duas instâncias da aplicação atrás de um balanceador (`contexto/slack/arquitetura.md`, 2021-06-07 e 2021-08-18;
`docs/postmortems/2022-04-12-deploy-travado.md`). O repositório não tem infraestrutura de produção versionada. Pipeline, balanceador e a
forma como o scheduler roda em produção não aparecem no código: `Needs Input`.

## 3. Componentes (container `app`)

| Componente | Onde | Responsabilidade | ADR vigente |
|---|---|---|---|
| Controllers do painel | `app/Http/Controllers/` (`AgendaController`, `AgendamentoController`, `PacienteController`, `ProfissionalController`, `ListaEsperaController`, `AnexoController`, `app/Http/Controllers/Auth/LoginController.php`) | Telas Blade em `resources/views` | [ADR-001](adrs/ADR-001-monolito-laravel-com-telas-blade.md) |
| Controllers da API v1 | `app/Http/Controllers/Api/V1/` (`AuthController`, `HorarioController`, `AgendamentoController`) + `app/Http/Resources/AgendamentoResource.php` | JSON para o app | [ADR-009](adrs/ADR-009-api-rest-versionada-na-url.md), [ADR-010](adrs/ADR-010-autenticacao-da-api-com-sanctum.md) |
| Identificação do tenant | `app/Http/Middleware/IdentificarTenant.php` (alias `tenant`), `app/Tenancy/TenantContext.php` | Define a clínica da requisição pelo `tenant_id` do usuário ou do paciente dono do token | [ADR-014](adrs/ADR-014-schema-unico-com-tenant-id.md) |
| Escopo global de tenant | `app/Tenancy/BelongsToTenant.php`, `app/Tenancy/TenantScope.php` | Filtra toda consulta Eloquent por `tenant_id` e o preenche na criação | [ADR-014](adrs/ADR-014-schema-unico-com-tenant-id.md) |
| Serviço de disponibilidade | `app/Agenda/Disponibilidade.php` | Horários livres, conflito entre agendamentos, bloqueios e feriados (`config/feriados.php`); usado pelo painel e pela API | — (refatoração, sem ADR) |
| Armazenamento de anexos | `app/Anexos/ArmazenamentoAnexos.php` | Grava no disco `s3` e gera URL temporária de 10 minutos | [ADR-012](adrs/ADR-012-anexos-no-s3-com-url-pre-assinada.md) |
| Enfileiramento de lembretes | `app/Console/Commands/EnfileirarLembretes.php` (`lembretes:enfileirar`) | Por clínica, no fuso dela, seleciona agendamentos das próximas 24 h e despacha um job por agendamento, com trava no cache | [ADR-006](adrs/ADR-006-fila-redis-com-worker-dedicado.md) |
| Job de lembrete | `app/Jobs/EnviarLembreteAgendamento.php` | Fila `notificacoes`; 3 tentativas, timeout de 30 s, backoff de 30/120/300 s; grava `lembrete_enviado_em` | [ADR-006](adrs/ADR-006-fila-redis-com-worker-dedicado.md) |
| Canais de lembrete | `app/Lembretes/CanalLembrete.php`, `FabricaDeCanais`, `CanalComFallback`, `app/Lembretes/Canais/WhatsAppCloud.php`, `app/Lembretes/Canais/SmsTwilio.php`, `app/Lembretes/Canais/LogCanal.php` | Cadeia WhatsApp → SMS. Driver `log` em dev | [ADR-007](adrs/ADR-007-interface-de-canal-de-lembrete.md), [ADR-016](adrs/ADR-016-whatsapp-como-canal-principal-de-lembretes.md), [ADR-008](adrs/ADR-008-sms-via-twilio-para-lembretes.md) |
| Criptografia de campo | casts `encrypted` em `app/Models/Paciente.php` (`cpf`) e `app/Models/Agendamento.php` (`notas_clinicas`); `app/Criptografia/HashCpf.php` | CPF e notas cifrados; busca por CPF via HMAC-SHA256 (`cpf_hash`) | [ADR-013](adrs/ADR-013-criptografia-de-campos-sensiveis.md) |
| Eventos de status | `app/Events/AgendamentoStatusAlterado.php`; listeners `RegistrarMudancaDeStatus` e `AvisarListaEspera` | Log de auditoria da mudança de status; marca como avisadas as entradas da lista de espera do dia quando há cancelamento | — (sem ADR, ver descartados) |
| Comandos operacionais | `relatorios:faltas` (`app/Console/Commands/RelatorioFaltas.php`), `pacientes:criptografar` | Relatório de faltas por profissional (manual); conversão de dados para criptografia | — |
| Models Eloquent | `app/Models/` | `Tenant`, `User`, `Profissional`, `Servico`, `Disponibilidade`, `Bloqueio`, `Paciente`, `Agendamento`, `Anexo`, `ListaEspera` | — |

## 4. Fluxo de requisição

### 4.1 Painel (equipe da clínica)

1. Navegador → nginx (HTTPS em produção, HTTP 8080 em dev) → PHP-FPM do `app` por FastCGI.
2. Grupo de middleware `web`: cookies cifrados, **sessão no Redis** (`SESSION_DRIVER=redis`), CSRF.
3. `auth` (login por e-mail e senha da tabela `users`) → `tenant`: `IdentificarTenant` busca o `Tenant` do `tenant_id` do usuário, responde
   401 sem usuário e 403 sem clínica, e guarda a clínica no `TenantContext`.
4. Controller → models com `BelongsToTenant`: toda consulta Eloquent recebe `where tenant_id = ?`.
5. View Blade renderizada no servidor. Mudanças de status disparam o evento `AgendamentoStatusAlterado`.

### 4.2 API do app do paciente

```mermaid
sequenceDiagram
    participant App as App do paciente
    participant N as nginx
    participant L as Laravel (app)
    participant DB as PostgreSQL
    App->>N: POST /api/v1/auth/token {email, senha, clinica}
    N->>L: FastCGI
    L->>DB: tenant por slug, depois paciente por e-mail (escopo do tenant)
    L-->>App: 201 {token Bearer}
    App->>N: POST /api/v1/agendamentos (Authorization: Bearer)
    N->>L: FastCGI
    Note over L: throttle 60/min · auth:sanctum (token em personal_access_tokens) · tenant = paciente.tenant_id
    L->>DB: transação com lockForUpdate no profissional, checa conflita() e horariosLivres()
    alt horário ocupado
        L-->>App: 409
    else fora da agenda
        L-->>App: 422
    else ok
        L->>DB: insere agendamento (cancela o anterior se reagendar_de)
        L-->>App: 201 AgendamentoResource
    end
```

### 4.3 Lembretes (assíncrono)

1. `scheduler` roda `lembretes:enfileirar` a cada 10 minutos, com `withoutOverlapping`.
2. Para cada clínica, calcula "agora" **no fuso da clínica** (`Tenant::agora()`) e seleciona agendamentos `agendado`/`confirmado` sem
   `lembrete_enviado_em` nas próximas 24 h.
3. `Cache::add("lembretes:enfileirado:{id}")` (1 hora) impede despacho duplicado. Depois, o job `EnviarLembreteAgendamento` vai para a fila `notificacoes`.
4. O `worker` executa o job: recarrega o agendamento, descarta se inativo ou já lembrado e chama o `CanalLembrete` resolvido pela `FabricaDeCanais`.
5. `CanalComFallback`: tenta o **WhatsApp** (só para paciente com `aceita_whatsapp` e telefone). Se o paciente não aceitar ou o envio falhar,
   tenta o **SMS** (Twilio). Se tudo falhar, lança `FalhaNoEnvioDoLembrete` e a fila tenta de novo (backoff). Sucesso: grava `lembrete_enviado_em`.

### 4.4 Anexos

Upload (`POST /agendamentos/{id}/anexos`; pdf, jpg, png ou txt de até 10 MB) → `ArmazenamentoAnexos::guardar` grava em
`tenants/{tenant_id}/agendamentos/{id}/{uuid}.{ext}` no S3 e registra a linha em `anexos`. Download (`GET /anexos/{id}`): o Laravel confere login
e tenant e **redireciona** para uma URL pré-assinada válida por 10 minutos. O bucket não é público.

## 5. Modelo de dados

Um banco PostgreSQL, **schema `public` único**. Todas as tabelas da clínica têm `tenant_id` → `tenants.id`
(`database/migrations/2022_06_09_162000_add_tenant_id_to_tabelas_da_clinica.php`).

```mermaid
erDiagram
    tenants ||--o{ users : "equipe"
    tenants ||--o{ profissionais : ""
    tenants ||--o{ servicos : ""
    tenants ||--o{ pacientes : ""
    profissionais ||--o{ disponibilidades : "faixas por dia da semana"
    profissionais ||--o{ bloqueios : "folgas/férias"
    pacientes ||--o{ agendamentos : ""
    profissionais ||--o{ agendamentos : ""
    servicos ||--o{ agendamentos : "duração define o fim"
    agendamentos ||--o{ anexos : "arquivo no S3"
    pacientes ||--o{ lista_espera : ""
    pacientes ||--o{ personal_access_tokens : "tokens Sanctum"
```

| Tabela | Destaques |
|---|---|
| `tenants` | `nome`, `slug` (único, usado no login da API), `timezone` (padrão America/Sao_Paulo). A coluna `schema` foi removida em 2022 (`database/migrations/2022_06_28_113000_remove_schema_from_tenants_table.php`) |
| `users` | Equipe da clínica; `papel` em `admin`, `recepcao`, `profissional`; `tenant_id` |
| `pacientes` | `cpf` **cifrado** (cast `encrypted`), `cpf_hash` (HMAC para busca), `senha` do app (hash), `aceita_whatsapp`; único por (`tenant_id`, `email`) |
| `agendamentos` | `inicio`, `fim`, `status` (`agendado`, `confirmado`, `cancelado`, `faltou`, `realizado`), `convenio`, `link_teleconsulta`, `notas_clinicas` **cifradas**, `lembrete_enviado_em` |
| `profissionais`, `servicos`, `disponibilidades`, `bloqueios` | Agenda; bloqueios de vários dias (`data_fim`) |
| `anexos` | `caminho` no bucket, `nome_original`, `tipo`, `tamanho` |
| `lista_espera` | `data_desejada`, profissional/serviço opcionais, `avisado_em` |
| `personal_access_tokens` | Tokens Sanctum dos pacientes (um por dispositivo) |
| `failed_jobs` | Jobs que esgotaram as tentativas |

## 6. Interfaces públicas

### 6.1 API do app (`routes/api.php`), versão na URL ([ADR-009](adrs/ADR-009-api-rest-versionada-na-url.md))

| Método e rota | Autenticação | Descrição |
|---|---|---|
| `POST /api/v1/auth/token` | — | `{email, senha, clinica, dispositivo?}` → token Bearer (Sanctum) |
| `GET /api/v1/horarios` | Bearer | Horários livres de um profissional/serviço numa data (rejeita data no passado) |
| `GET /api/v1/agendamentos` | Bearer | Agendamentos do paciente, paginados (20) |
| `POST /api/v1/agendamentos` | Bearer | Marca (`profissional_id`, `servico_id`, `inicio`, `convenio?`) ou reagenda (`reagendar_de`); 201, 409 ou 422 |
| `DELETE /api/v1/agendamentos/{id}` | Bearer | Cancela agendamento do próprio paciente (404 se for de outro) |

Todas as rotas da API passam por `throttle:api` (60 por minuto por usuário ou IP, `app/Providers/RouteServiceProvider.php`).

### 6.2 Painel (`routes/web.php`)

`/login`, `/logout`, `/agenda`, `/agendamentos/novo`, `POST /agendamentos`, `PATCH /agendamentos/{id}/status`, anexos, `/pacientes`
(lista, busca por CPF, ficha, cadastro), `/profissionais`, `/lista-espera`. Tudo exige `auth` e `tenant`, exceto o login (só `guest`)
e o logout (só `auth`).

### 6.3 Operação

- `GET /health` → `{"status":"ok"}`, sem autenticação.
- Comandos Artisan: `lembretes:enfileirar` (agendado), `relatorios:faltas {clinica} --mes=`, `pacientes:criptografar`.

### 6.4 Integrações de saída

| Sistema | Protocolo | Uso |
|---|---|---|
| WhatsApp Cloud API (Meta) | HTTPS (`graph.facebook.com`, template aprovado) | Lembrete principal ([ADR-016](adrs/ADR-016-whatsapp-como-canal-principal-de-lembretes.md)) |
| Twilio | HTTPS (API REST) | SMS de fallback ([ADR-008](adrs/ADR-008-sms-via-twilio-para-lembretes.md)) |
| Amazon S3 | HTTPS (API S3) | Anexos ([ADR-012](adrs/ADR-012-anexos-no-s3-com-url-pre-assinada.md)) |
| Sentry | HTTPS | Exceções (pacote sentry/sentry-laravel) |

Não há envio de e-mail no HEAD: `MAIL_MAILER=log`, e o canal de e-mail dos lembretes foi removido em `5b4aca3`.

## 7. Escalabilidade

- **Aplicação sem estado local**: sessão no Redis e anexos no S3 permitem várias instâncias atrás do balanceador. Em produção, rodam duas
  [rastro] ([ADR-012](adrs/ADR-012-anexos-no-s3-com-url-pre-assinada.md)).
- **Trabalho pesado fora da requisição**: lembretes saem por fila no Redis, com worker dedicado; o enfileiramento só seleciona e despacha
  ([ADR-006](adrs/ADR-006-fila-redis-com-worker-dedicado.md)). Mais workers escalam o envio; as travas no cache evitam duplicidade.
- **Deploy independe do número de clínicas**: com schema único, a migration roda uma vez ([ADR-014](adrs/ADR-014-schema-unico-com-tenant-id.md)).
  O motivo foi o incidente de 2022, quando o deploy levou 5h30 com 380 schemas.
- **Banco**: um único PostgreSQL para todas as clínicas, com índices por `tenant_id`. Limite de conexões do RDS citado como preocupação em 2022 [rastro].
- **Busca de pacientes** no próprio banco; o Meilisearch foi testado e rejeitado para o volume atual (~30 mil pacientes na maior clínica)
  ([ADR-015](adrs/ADR-015-busca-de-pacientes-com-meilisearch.md), Rejected).
- **Agendamento concorrente**: transação com `lockForUpdate` no profissional e checagem de conflito (409).

## 8. Segurança

- **Isolamento entre clínicas** na aplicação: escopo global por `tenant_id` mais o middleware `tenant`, com testes de isolamento
  (`tests/Feature/Tenancy/IsolamentoEntreClinicasTest.php`) ([ADR-014](adrs/ADR-014-schema-unico-com-tenant-id.md)).
- **Dados sensíveis cifrados por campo** (`cpf`, `notas_clinicas`) com a `APP_KEY`; CPF pesquisável só pelo HMAC com chave própria
  `CPF_HASH_KEY` ([ADR-013](adrs/ADR-013-criptografia-de-campos-sensiveis.md)). Em produção, o RDS também tem criptografia de disco [rastro].
- **Autenticação**: sessão para a equipe; Sanctum com token opaco por dispositivo para o paciente, revogável apagando o registro
  ([ADR-010](adrs/ADR-010-autenticacao-da-api-com-sanctum.md)). Senhas com hash (cast `hashed`).
- **Anexos privados**: bucket sem acesso público, download só por URL pré-assinada de 10 minutos depois do login; upload limitado a 10 MB
  e a pdf/jpg/png/txt.
- CSRF no painel; limite de taxa de 60 requisições por minuto na API; `TrustProxies` aceita qualquer proxy (`'*'`), para rodar atrás do balanceador.

## 9. Observabilidade

- **Erros**: Sentry captura as exceções não tratadas (`app/Exceptions/Handler.php`, `config/sentry.php`); `SENTRY_TRACES_SAMPLE_RATE=0` no
  `.env.example` (sem tracing de desempenho por padrão).
- **Logs**: canal `stderr` (`LOG_CHANNEL=stderr`, desde `69b2887`), lido pela plataforma de contêineres. Logs de negócio: mudança de status
  do agendamento (com usuário, de/para), aviso da lista de espera e falha por canal de lembrete (`Log::warning`).
- **Saúde**: `GET /health` sem dependências (não testa banco nem Redis); healthcheck do contêiner `app` pelo arquivo `/tmp/horalis-pronto`,
  criado depois das migrations.
- **Filas**: tabela `failed_jobs`; não há painel de filas (Horizon) no projeto.
- `Needs Input`: alertas configurados no Sentry (o postmortem de 2022 pede um alerta de volume) e métricas de infraestrutura não estão no repositório.

## 10. Riscos

Riscos observados no HEAD. São leitura deste HLD, não decisões registradas.

| # | Risco | Evidência no código | Impacto |
|---|---|---|---|
| R1 | Vazamento entre clínicas por consulta fora do escopo global | `TenantScope` só filtra com `TenantContext` ativo; fora de requisição (comandos, jobs) não há filtro; `DB::table` em `CriptografarDadosPacientes` | Dados de saúde de uma clínica visíveis para outra; a mitigação depende de testes e revisão (ata de 2022-05-20) |
| R2 | `tenant_id` anulável nas tabelas da clínica | migration de 2022-06-09 usa `->nullable()` | Registro sem dono, invisível ou visível conforme o contexto |
| R3 | Tokens da API sem expiração | `config/sanctum.php`: `'expiration' => null` | Token de celular perdido vale até ser revogado manualmente |
| R4 | Papéis sem autorização | `users.papel` só aparece no layout; nenhuma policy/gate nas rotas | Recepção e profissional acessam tudo do painel da própria clínica |
| R5 | Dependência de dois provedores de mensagens | `CanalComFallback`; instabilidade do Twilio em 2024-03-11 [rastro] | Lembretes atrasados ou perdidos se ambos falharem; as tentativas são limitadas a 3 |
| R6 | Chaves criptográficas críticas | `APP_KEY` (casts) e `CPF_HASH_KEY` | Perda da chave torna CPF e notas ilegíveis; vazamento expõe tudo. Gestão e rotação: `Needs Input` |
| R7 | Health check raso | `/health` não toca banco, Redis ou S3 | O balanceador pode mandar tráfego para uma instância sem dependências |
| R8 | Lista de espera só registra | `AvisarListaEspera` grava `avisado_em` e escreve log, sem enviar mensagem | O nome sugere notificação ao paciente, que não acontece no código |
| R9 | Documentação de 2019 desatualizada | `docs/ARQUITETURA.md` | Leitores humanos e agentes podem tomar como atual o que mudou (seção 11) |
| R10 | Infraestrutura de produção fora do repositório | só existe o compose de dev | Produção descrita apenas por rastros; divergências não detectáveis pelo código |

## 11. O que não existe mais (não usar como referência)

| Descrito em `docs/ARQUITETURA.md` (2019) | Hoje | ADR |
|---|---|---|
| Um schema por clínica, `DefinirSchemaTenant`, `tenants:migrate`, `tenants:criar` | Schema único com `tenant_id` | [ADR-003](adrs/ADR-003-isolamento-de-clinicas-por-schema.md) → [ADR-014](adrs/ADR-014-schema-unico-com-tenant-id.md) |
| VPS única, `scripts/deploy.sh`, cron do servidor | AWS (RDS, ElastiCache, S3); contêiner `scheduler` em dev | [ADR-004](adrs/ADR-004-hospedagem-em-vps-unica.md) → [ADR-011](adrs/ADR-011-migracao-da-vps-para-a-aws.md) |
| `lembretes:enviar` síncrono por SMTP | `lembretes:enfileirar` + fila + worker | [ADR-005](adrs/ADR-005-lembretes-por-comando-agendado-sincrono.md) → [ADR-006](adrs/ADR-006-fila-redis-com-worker-dedicado.md) |
| Lembrete por e-mail; mailhog no compose | WhatsApp com fallback para SMS; sem e-mail | [ADR-016](adrs/ADR-016-whatsapp-como-canal-principal-de-lembretes.md) |
| Anexos no disco local, servidos pelo Laravel | S3 com URL pré-assinada | [ADR-012](adrs/ADR-012-anexos-no-s3-com-url-pre-assinada.md) |
| Sessão em arquivo | Sessão no Redis | [ADR-012](adrs/ADR-012-anexos-no-s3-com-url-pre-assinada.md) (contexto) |
| Laravel 5.8 | Laravel 10 / PHP 8.2 | — (upgrade de rotina) |
| "Próximos passos": GraphQL e microsserviço de agenda | API REST `/api/v1` no monólito | [ADR-009](adrs/ADR-009-api-rest-versionada-na-url.md) |
| Status do agendamento: agendado, confirmado, cancelado | Mais `faltou` e `realizado` (`fc66a73`) | — |

---

*Fatos marcados [código] e [compose] foram conferidos no HEAD. Os marcados [rastro] vêm de `contexto/` ou do postmortem e não têm
confirmação no código. `Needs Input` indica o que nenhuma fonte responde.*
