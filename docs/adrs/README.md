# Decisões arquiteturais da Horalis (ADRs)

Porta de entrada das decisões arquiteturais da Horalis de 2019 a 2025, reconstruídas a partir do código, do histórico do git e dos
rastros (`contexto/`, `docs/ARQUITETURA.md`, `docs/postmortems/`). Cada ADR segue o formato MADR e cita os commits e arquivos em que se
apoia. Onde as fontes não respondem o porquê ou as alternativas, a ADR diz `Needs Input` e o que falta saber.

- Retrato do sistema de hoje: [HLD](../HLD.md)
- Diagramas C4 de hoje: [docs/c4](../c4/)
- Material de trabalho (não são ADRs): [mapeamento de candidatos](_mapeamento.md) e [diário de erros da IA](_diario.md)

## Índice

| Nº | Título | Status | Data | Link |
|---|---|---|---|---|
| 001 | Monólito Laravel com telas renderizadas em Blade | Accepted | 2019-04-01 | [ADR-001](ADR-001-monolito-laravel-com-telas-blade.md) |
| 002 | PostgreSQL como banco de dados | Accepted | 2019-04-01 | [ADR-002](ADR-002-postgresql-como-banco-de-dados.md) |
| 003 | Isolamento dos dados das clínicas por um schema por clínica | Superseded | 2019-04-02 | [ADR-003](ADR-003-isolamento-de-clinicas-por-schema.md) |
| 004 | Hospedagem de produção numa VPS única | Superseded | 2019-04-02 | [ADR-004](ADR-004-hospedagem-em-vps-unica.md) |
| 005 | Lembretes enviados por comando agendado, de forma síncrona, por e-mail | Superseded | 2019-06-03 | [ADR-005](ADR-005-lembretes-por-comando-agendado-sincrono.md) |
| 006 | Fila no Redis com worker dedicado para o envio de lembretes | Accepted | 2020-02-12 | [ADR-006](ADR-006-fila-redis-com-worker-dedicado.md) |
| 007 | Interface `CanalLembrete` entre o job de lembrete e os provedores | Accepted | 2020-03-10 | [ADR-007](ADR-007-interface-de-canal-de-lembrete.md) |
| 008 | SMS via Twilio como canal dos lembretes | Accepted | 2020-03-10 | [ADR-008](ADR-008-sms-via-twilio-para-lembretes.md) |
| 009 | API REST no monólito, com a versão na URL (`/api/v1`) | Accepted | 2021-02-17 | [ADR-009](ADR-009-api-rest-versionada-na-url.md) |
| 010 | Autenticação do app do paciente com Laravel Sanctum | Accepted | 2021-02-17 | [ADR-010](ADR-010-autenticacao-da-api-com-sanctum.md) |
| 011 | Migração da produção da VPS para a AWS | Accepted | 2021-06-07 | [ADR-011](ADR-011-migracao-da-vps-para-a-aws.md) |
| 012 | Anexos no S3, privados, com download por URL pré-assinada | Accepted | 2021-08-10 | [ADR-012](ADR-012-anexos-no-s3-com-url-pre-assinada.md) |
| 013 | Criptografia de campo para CPF e notas clínicas, com hash para busca | Accepted | 2022-05-03 | [ADR-013](ADR-013-criptografia-de-campos-sensiveis.md) |
| 014 | Schema único com coluna `tenant_id` e escopo global na aplicação | Accepted | 2022-05-20 | [ADR-014](ADR-014-schema-unico-com-tenant-id.md) |
| 015 | WhatsApp (Cloud API) como canal principal dos lembretes, com SMS de fallback | Accepted | 2023-09-12 | [ADR-015](ADR-015-whatsapp-como-canal-principal-de-lembretes.md) |

Status (termos do curso, em inglês): **Accepted**, vigente; **Superseded**, substituída por outra ADR (a sucessora está nos metadados).

## Linha do tempo

| Ano | Decisões | O que aconteceu |
|---|---|---|
| 2019 | [001](ADR-001-monolito-laravel-com-telas-blade.md), [002](ADR-002-postgresql-como-banco-de-dados.md), [003](ADR-003-isolamento-de-clinicas-por-schema.md), [004](ADR-004-hospedagem-em-vps-unica.md), [005](ADR-005-lembretes-por-comando-agendado-sincrono.md) | MVP de três meses para três clínicas: monólito Laravel/Blade, Postgres com um schema por clínica (LGPD), VPS única, lembrete por e-mail enviado na hora pelo cron. No ar em 2019-07-01. |
| 2020 | [006](ADR-006-fila-redis-com-worker-dedicado.md), [007](ADR-007-interface-de-canal-de-lembrete.md), [008](ADR-008-sms-via-twilio-para-lembretes.md) | Lembretes duplicados levam à fila no Redis com worker (substitui a 005). Pacientes não leem e-mail: interface de canal e SMS pelo Twilio. |
| 2021 | [009](ADR-009-api-rest-versionada-na-url.md), [010](ADR-010-autenticacao-da-api-com-sanctum.md), [011](ADR-011-migracao-da-vps-para-a-aws.md), [012](ADR-012-anexos-no-s3-com-url-pre-assinada.md) | App do paciente: API REST `/api/v1` com Sanctum. Saída da VPS para a AWS (substitui a 004). A segunda instância expõe estado local: anexos no S3. |
| 2022 | [013](ADR-013-criptografia-de-campos-sensiveis.md), [014](ADR-014-schema-unico-com-tenant-id.md) | Deploy de 5h30 por causa dos 380 schemas (postmortem). A DPO exige criptografia de campo antes de unificar; schema único com `tenant_id` (substitui a 003). |
| 2023 | [015](ADR-015-whatsapp-como-canal-principal-de-lembretes.md) | WhatsApp vira o canal principal, com o SMS como fallback (emenda a 008). |
| 2024–2025 | — | Nenhuma decisão arquitetural nova nas fontes: ajustes de jobs, versões, ambiente de dev e refatorações (ver candidatos descartados). |

```text
2019 ─ 001 Monólito ─ 002 Postgres ─ 003 Schema/clínica ─ 004 VPS ─ 005 Lembrete síncrono
2020 ─ 006 Fila Redis (⟂005) ─ 007 CanalLembrete ─ 008 SMS Twilio
2021 ─ 009 API /v1 ─ 010 Sanctum ─ 011 AWS (⟂004) ─ 012 Anexos S3
2022 ─ 013 Criptografia de campo ─ 014 tenant_id (⟂003)
2023 ─ 015 WhatsApp + fallback SMS (emenda 008)
```

(⟂ = substitui)

## Grafo de relações

Uma seta por par de ADRs relacionadas, idêntica aos metadados `Relações` de cada ADR: setas cheias para `supersedes` e `amends`,
setas pontilhadas para `depends on` e `relates to`. Nós em cinza estão `Superseded`.

```mermaid
flowchart LR
    ADR001["ADR-001<br/>Monólito Laravel + Blade"]
    ADR002["ADR-002<br/>PostgreSQL"]
    ADR003["ADR-003<br/>Schema por clínica"]
    ADR004["ADR-004<br/>VPS única"]
    ADR005["ADR-005<br/>Lembrete síncrono"]
    ADR006["ADR-006<br/>Fila Redis + worker"]
    ADR007["ADR-007<br/>Interface CanalLembrete"]
    ADR008["ADR-008<br/>SMS via Twilio"]
    ADR009["ADR-009<br/>API REST /api/v1"]
    ADR010["ADR-010<br/>Sanctum"]
    ADR011["ADR-011<br/>Migração para AWS"]
    ADR012["ADR-012<br/>Anexos no S3"]
    ADR013["ADR-013<br/>Criptografia de campo"]
    ADR014["ADR-014<br/>Schema único com tenant_id"]
    ADR015["ADR-015<br/>WhatsApp + fallback SMS"]

    ADR006 -->|supersedes| ADR005
    ADR011 -->|supersedes| ADR004
    ADR014 -->|supersedes| ADR003
    ADR015 -->|amends| ADR008
    ADR007 -.->|depends on| ADR006
    ADR008 -.->|depends on| ADR007
    ADR015 -.->|depends on| ADR007
    ADR010 -.->|depends on| ADR009
    ADR012 -.->|depends on| ADR011
    ADR014 -.->|depends on| ADR013
    ADR009 -.->|relates to| ADR001

    classDef superseded fill:#e0e0e0,stroke:#757575,color:#424242
    class ADR003,ADR004,ADR005 superseded
```

A ADR-002 não tem relação registrada nas fontes e aparece como nó isolado.

## Candidatos avaliados que não viraram ADR

Regra dos 3 Es: para virar ADR, a decisão precisa ser **estrutural** (muda a forma do sistema: containers, dados, integrações,
contratos), **evidente** (há registro de que foi uma escolha, e não só um efeito) e **estável** (valeu por um período relevante, ou
foi substituída por outra decisão registrada). Experimento temporário revertido, escolha de estilo, bump de rotina, ajuste de configuração/ambiente e correção pontual não
viram ADR. O mapeamento completo está em [_mapeamento.md](_mapeamento.md).

| Candidato | Evidência | E que falha | Por que ficou de fora |
|---|---|---|---|
| Busca de pacientes com Laravel Scout e Meilisearch (teste) | `a08461f`, `0494bd3` (2023-05-16), `8629f57` (2023-05-18); reverts `c99efbb`, `307e564`, `a9de541` (2023-06-06); `contexto/slack/geral.md` 2023-05-09 a 2023-06-07 | Estável, Estrutural | Há registro da escolha (é evidente), mas ela não é **estável**: nasceu como teste ("ok, mas é teste. duas semanas e a gente decide") e foi revertida três semanas depois do primeiro commit ("não compensou"). Também não é **estrutural**: o Scout, o contêiner e a busca nova saíram nos reverts, e nada disso existe no código de hoje. |
| Sessão no Redis | `4e96d46` (2021-08-17); `contexto/slack/arquitetura.md` 2021-08-10 ("sessão é só SESSION_DRIVER=redis") | Estrutural | Troca de driver por configuração (4 linhas em `config/session.php`, `config/cache.php` e `.env.example`). A decisão estrutural daquele dia, tirar o estado local das instâncias, está na ADR-012. |
| Remoção do canal de e-mail dos lembretes | `5b4aca3` (2023-12-05) | Estrutural, Evidente | Apaga `app/Lembretes/Canais/EmailCanal.php`, sem uso desde `16d93d2`. É limpeza de código morto, sem rastro de discussão. As decisões de canal estão nas ADR-008 e 015. |
| Scheduler em contêiner próprio | `d93c79b` (2021-06-15) | Evidente | Só muda o `docker-compose.yml` de desenvolvimento, sem rastro. Aparece como consequência na ADR-011, com `Needs Input` sobre como roda em produção. |
| Evento de mudança de status com listeners | `8aad4ed` (2022-10-04), `9c5c3ab`, `3f24942` | Estrutural, Evidente | Padrão interno do Laravel dentro do mesmo processo (log e aviso da lista de espera), sem discussão nem alternativas registradas. Está descrito no HLD. |
| Upgrades de Laravel e PHP (6, 8, 9, 10; PHP 7.4 a 8.2) | `5f57d55`, `2069974`, `9cae2ef`, `40d1dc9`; `contexto/slack/arquitetura.md` 2023-07-05 | Estrutural | Manutenção de rotina: "a api não mudou nada pra fora, ... só dependência". |
| php-cs-fixer trocado pelo Pint | `d179407`, `97ab0bf` (2023-01-10); `contexto/slack/geral.md` 2023-01-10 | Estrutural | Ferramenta de formatação e estilo de código. |
| Versões de Postgres e Redis, tags fixas no compose | `ea99585`, `3962b4f`, `c83bd4a`, `989d7cc` | Estrutural | Bump de versão de imagem, sem mudar a forma do sistema. |
| Timeout, tries e backoff do job de lembrete | `83763e2` (2024-03-12); `contexto/slack/arquitetura.md` 2024-03-12 | Estrutural | Ajuste de parâmetros de uma decisão existente (ADR-006), depois da instabilidade do Twilio. |
| Health check, saída do mailhog, gzip, entrypoint com migrate, MinIO trocado por s3mock | `3f8c39d`, `9ca4b39`, `239b90b`, `eff7ee9`, `23ac85a` | Estrutural | Configuração de servidor e do ambiente de desenvolvimento. |
| Extração do serviço de disponibilidade | `e3b2252` (2025-01-21), `a09664a`, `8cd4f7d` | Estrutural | Refatoração interna (`app/Agenda/Disponibilidade.php`) sem efeito fora do módulo. |
| GraphQL para o app e agenda como microsserviço | `dd800dc` (2019-07-03); `docs/ARQUITETURA.md`, "Próximos passos" | Evidente, Estável | Intenções de 2019 sem nenhum commit que as implemente. O caminho real está nas ADR-001 e 009 (a ADR-009 registra a divergência). |
| Janela de deploy fora do horário comercial e congelamentos de fim de ano | `a3612e0`; `docs/postmortems/2022-04-12-deploy-travado.md` (ações); `contexto/slack/geral.md` 2024-12-13 | Estrutural | Regra de processo da equipe, não de arquitetura. |
| Versionar o `composer.lock` | `40d1dc9` (2023-07-11); `contexto/slack/arquitetura.md` 2023-07-05 ("o composer.lock vai passar a ser versionado") | Estrutural | Prática de gestão de dependências, sem efeito na forma do sistema. |
| Convenção de nome de branch (feat/, fix/) | `contexto/slack/arquitetura.md` 2021-07-14 ("ninguém segue muito") | Estrutural, Estável | Convenção de equipe, de estilo, e nem seguida de forma consistente. |
