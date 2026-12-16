# ADR-003: Isolamento dos dados das clínicas por um schema do PostgreSQL por clínica

- Status: Superseded
- Data: 2019-04-02
- Decisores: Helena Duarte (CEO), Rafael Lima (CTO), Juliana Prado, no kickoff técnico, com base na orientação do advogado da empresa
- Relações: superseded by [ADR-014](ADR-014-schema-unico-com-tenant-id.md)

## Contexto

A Horalis guarda dados de saúde de pacientes, que a LGPD trata como dados sensíveis. O advogado da empresa recomendou que os dados
de cada clínica ficassem isolados "da forma mais forte que for viável, para que um erro de programação não exponha pacientes de uma
clínica para outra" (ata do kickoff, seção 3).

## Opções consideradas

1. **Um schema por clínica no mesmo banco** (`clinica_<slug>`, com as mesmas tabelas), com a aplicação apontando para o schema
   da clínica do usuário em cada requisição.
2. **Banco único com uma coluna `clinica_id` em cada tabela**, filtrando por ela nas consultas. Descartada na ata "pelo risco de
   vazamento de dados entre clínicas: basta uma consulta sem o filtro para mostrar dados de outra clínica".

## Decisão

Opção 1. O schema `public` guarda só o que é comum (`tenants`, `users`); cada clínica tem um schema `clinica_<slug>` com as tabelas
do dia a dia (`docs/ARQUITETURA.md`, seção "Banco de dados e clínicas"). Na implementação:

- o middleware `DefinirSchemaTenant` troca o `search_path` da conexão para `clinica_<slug>, public` (`7a4da6a`);
- as migrations da clínica ficam em `database/migrations/tenant` e rodam em todos os schemas com `php artisan tenants:migrate` (`797ec44`);
- `php artisan tenants:criar` cria o registro, o schema e o usuário admin de uma clínica nova (`47031f4`).

## Consequências

### Positivas

- Uma consulta sem filtro "não enxerga outra clínica" (ata do kickoff); o isolamento não depende de cada consulta lembrar de filtrar.

### Negativas

- Já previsto no kickoff: é preciso "um jeito de rodar as migrations em todos os schemas e de criar o schema quando uma clínica nova entrar".
- Toda migration de tabela da clínica tem que ir para `database/migrations/tenant`. Se for para a pasta normal, "a tabela é criada só
  no `public` e a tela quebra" (`docs/ARQUITETURA.md`).
- O tempo de deploy cresce com o número de clínicas: em 2022-04-12, com 380 schemas, o `tenants:migrate` levou cerca de 5h30, e as
  clínicas ainda não migradas ficaram com erro 500 (`docs/postmortems/2022-04-12-deploy-travado.md`). Antes disso, houve ajustes no
  comando: progresso (`6d40f5d`), seguir se um schema falhar (`827eee1`), log do tempo por schema (`d2bbdab`).
- Na API, a tabela de tokens também ficava no schema da clínica, e o app precisava mandar a clínica no header `X-Clinica` para o
  middleware ajustar o `search_path` antes do Sanctum (`contexto/slack/arquitetura.md`, 2021-02-18).

## Substituição

Substituída pela [ADR-014](ADR-014-schema-unico-com-tenant-id.md) (2022-05-20): schema único com `tenant_id` e escopo global. A remoção
do modelo por schema foi concluída em `827b1b7` (2022-06-28), que apaga `DefinirSchemaTenant`, `tenants:migrate` e `GerenciadorSchemas`.

## Evidências

- Commits:
  - `3b304c1` (2019-05-06): "wip tenancy".
  - `7a4da6a` (2019-05-08): "schema por clinica: migrations da clinica separadas e search_path no middleware".
  - `797ec44` (2019-05-10): "comando tenants:migrate".
  - `a9fcba1` (2019-05-14): "ajustes na agenda pra funcionar com o schema da clinica".
  - `47031f4` (2019-05-17): "comando pra criar clinica nova (tenants:criar)".
  - `827b1b7` (2022-06-28): "refactor: remove schema por clínica" (fim da vigência).
- Arquivos: `app/Http/Middleware/DefinirSchemaTenant.php`, `app/Console/Commands/TenantsMigrate.php`, `app/Console/Commands/CriarTenant.php`,
  `app/Tenancy/GerenciadorSchemas.php`, `database/migrations/tenant`, `docs/ARQUITETURA.md`.
- Rastros: `contexto/atas/2019-04-02-kickoff-tecnico.md` (seção 3, "Dados das clínicas e LGPD"), de 2019-04-02;
  `contexto/slack/arquitetura.md` (2019-05-14, search_path funcionando); `docs/postmortems/2022-04-12-deploy-travado.md`.
