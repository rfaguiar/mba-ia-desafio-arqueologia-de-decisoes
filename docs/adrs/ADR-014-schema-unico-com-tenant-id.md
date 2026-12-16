# ADR-014: Schema único com coluna `tenant_id` e escopo global na aplicação

- Status: Accepted
- Data: 2022-05-20
- Decisores: Rafael Lima (CTO), Juliana Prado, Marcos Teixeira, Thiago Fonseca, Beatriz Nogueira, na reunião sobre multi-tenancy
- Relações: supersedes [ADR-003](ADR-003-isolamento-de-clinicas-por-schema.md); depends on [ADR-013](ADR-013-criptografia-de-campos-sensiveis.md)

## Contexto

Em 2022-04-12, a release 2.14 adicionou a coluna `convenio` em `agendamentos`. O `tenants:migrate` precisou passar por 380 schemas
(cerca de 50 s cada) e levou cerca de 5h30. Durante esse tempo, as clínicas ainda não migradas ficaram com erro 500 no painel, no app
e nos lembretes (`docs/postmortems/2022-04-12-deploy-travado.md`). Uma das ações do postmortem foi "Avaliar o modelo de multi-tenancy".

A reunião de 2022-05-20 fixou os dois problemas que qualquer opção precisava resolver: (1) o tempo de migration cresce com o número de
clínicas (380, com previsão de passar de 600 até o fim de 2023); (2) durante o deploy há um estado misto, com parte das clínicas no
schema novo e parte no antigo (`contexto/atas/2022-05-20-reuniao-tenancy.md`).

## Opções consideradas

Todas da ata de 2022-05-20:

1. **Manter um schema por clínica, com migrations em paralelo** (protótipo da Juliana: de 5h30 para ~50 min com 8 processos).
   Descartada: só reduz o tempo, que continua crescendo com o número de clínicas; o estado misto continua; o paralelismo é limitado pela
   carga do banco, e índices em tabelas grandes em paralelo podem derrubar o desempenho para todos.
2. **Um banco por clínica.** Descartada: piora a migração (380 bancos) e a gestão de conexões, sendo que o limite de conexões do RDS
   "já é uma preocupação hoje".
3. **Schema único com Row Level Security do Postgres.** Descartada: conflita com o pool de conexões (risco de uma requisição herdar a
   variável de sessão de outra clínica, também nos jobs), e ninguém do time domina RLS. "Pode ser revisitada se o time ganhar experiência".
4. **Schema único com `tenant_id` e escopo global na aplicação.** Proposta de Rafael e Marcos.

## Decisão

Opção 4:

- todas as tabelas da clínica ganham `tenant_id` no schema `public` (`08fab1a`);
- a trait `BelongsToTenant` aplica o escopo global `TenantScope` e preenche `tenant_id` na criação (`396964c`);
- o middleware `IdentificarTenant` identifica a clínica do usuário logado (ou do dono do token, na API) e a guarda no `TenantContext`
  durante a requisição (`e75b0d0`, `9356b12`); pela ata, os jobs carregam o tenant no payload;
- o `tenants:migrate` deixa de existir e volta o `php artisan migrate` normal (`827b1b7`).

Motivo registrado: "a migration passa a rodar uma vez só, independentemente do número de clínicas, e o deploy deixa de ter estado misto".

Condição registrada na ata: a unificação só começaria com a criptografia de campos da DPO em produção e os dados existentes convertidos
(ADR-013). A cópia dos dados dos schemas foi feita com um comando próprio (`f60eb60`) numa janela de sábado, concluída em 2022-06-27
"com contagens batendo em todas as tabelas" (`contexto/slack/arquitetura.md`).

## Consequências

### Positivas

- Migration roda uma vez para todas as clínicas; o deploy não tem mais estado misto entre clínicas (motivo da decisão, ata de 2022-05-20).
- Efeito colateral citado por Thiago na ata: menos conexões e metadados, "provavelmente dá para usar uma instância de RDS menor".
  A ata registra explicitamente que isso **não foi motivo da escolha**.
- Na API, o tenant passa a ser identificado pelo dono do token, e o header `X-Clinica` (middleware `IdentificarTenantPorCabecalho`)
  sai em `9356b12` (2022-07-12).

### Negativas

- Riscos registrados na ata: uma consulta que fuja do escopo global (SQL cru, `DB::table`, `withoutGlobalScopes`) pode trazer dados de
  outra clínica. Mitigação combinada: testes de isolamento entre clínicas (`f61f605`,
  `tests/Feature/Tenancy/IsolamentoEntreClinicasTest.php`) e revisão obrigatória desses usos.
- A separação física deixa de existir, o que aumenta o peso dos dados sensíveis em texto claro, daí a dependência da ADR-013.
- Um bug introduzido "na reescrita do comando na unificação, em junho" fez os lembretes saírem 3 horas adiantados até 2022-11-08
  (`contexto/slack/geral.md`; correção em `81c9949`).

## Divergência entre fontes

Sobre o **motivo** da unificação, as fontes discordam:

- **Ata de 2022-05-20** (registro formal da reunião que decidiu, redigido por Marcos Teixeira): o motivo é o deploy (tempo de migration e
  estado misto). Ela registra que a economia de RDS "não foi motivo da escolha" e que Rafael "pediu para não vender a mudança internamente
  como economia, porque o motivo é o deploy".
- **Slack #geral de 2023-10-17**: Helena Duarte, montando a apresentação para o conselho, escreve "a unificação do banco foi pra economizar
  no RDS", e Thiago Fonseca confirma que "a conta caiu bastante depois disso".

**Adotada: a ata.** Ela é contemporânea da decisão, registra a discussão das opções e foi escrita na reunião em que a decisão foi tomada,
com quem decidiu. A mensagem de 2023 foi escrita 17 meses depois, de memória, por quem não participou da reunião. Ela confirma um efeito
(a conta caiu), não o motivo, e a própria ata já previa esse efeito colateral.

## Evidências

- Commits:
  - `396964c` (2022-06-07): "feat: escopo global de tenant nos models".
  - `e75b0d0` (2022-06-08): "feat: middleware IdentificarTenant".
  - `08fab1a` (2022-06-09): "feat: tabelas da clínica no schema public com tenant_id".
  - `f60eb60` (2022-06-14): "chore: comando para copiar os dados dos schemas".
  - `f61f605` (2022-06-21): "test: isolamento entre clínicas".
  - `827b1b7` (2022-06-28): "refactor: remove schema por clínica".
  - `9356b12` (2022-07-12): "fix(api): tenant identificado pelo dono do token".
  - `d7a7363` (2022-08-09): "chore: remove comandos de migração já executados".
- Arquivos: `app/Tenancy/BelongsToTenant.php`, `app/Tenancy/TenantScope.php`, `app/Tenancy/TenantContext.php`,
  `app/Http/Middleware/IdentificarTenant.php`, `database/migrations/2022_06_09_162000_add_tenant_id_to_tabelas_da_clinica.php`,
  `database/migrations/2022_06_28_113000_remove_schema_from_tenants_table.php`, `app/Console/Commands/UnificarSchemas.php`,
  `tests/Feature/Tenancy/IsolamentoEntreClinicasTest.php`.
- Rastros: `docs/postmortems/2022-04-12-deploy-travado.md` (2022-04-14); `contexto/emails/2022-05-03-dpo-criptografia.md`;
  `contexto/atas/2022-05-20-reuniao-tenancy.md` (decisão, 2022-05-20); `contexto/slack/arquitetura.md` (2022-06-27, janela concluída);
  `contexto/slack/geral.md` (2022-11-08, bug de fuso; 2023-10-17, versão divergente do motivo).
