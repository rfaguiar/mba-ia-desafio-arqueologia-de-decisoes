# ADR-002: PostgreSQL como banco de dados

- Status: Accepted
- Data: 2019-04-01
- Decisores: Rafael Lima (CTO), segundo a ata do kickoff ("o Rafael já deixou configurado")
- Relações: nenhuma registrada

## Contexto

O projeto inicial (`c5c258b`, 2019-04-01) já sai configurado para PostgreSQL: `DB_CONNECTION=pgsql` no `.env.example` e
`'default' => env('DB_CONNECTION', 'pgsql')` em `config/database.php`. No dia seguinte, a ata do kickoff técnico registra o banco
entre os "outros pontos de stack": "Banco: Postgres (o Rafael já deixou configurado)". Nenhuma fonte registra a discussão.

## Opções consideradas

`Needs Input`: nenhuma fonte registra quais bancos foram avaliados. A ata só constata a escolha já feita, e a nota da tech lead em
`contexto/LEIA-ME.md` avisa que "para algumas coisas, ninguém lembra o motivo".

## Decisão

PostgreSQL é o banco da aplicação desde o primeiro commit e continua sendo no HEAD (`docker-compose.yml`, serviço `postgres`;
RDS em produção desde 2021, segundo o postmortem de 2022).

`Needs Input`: o porquê da escolha. Pergunta em aberto para quem estava lá (Rafael Lima): o Postgres foi escolhido por algum recurso
específico (por exemplo, schemas, que viabilizaram a ADR-003) ou por familiaridade?

## Consequências

### Positivas

- O isolamento por schema da ADR-003 usa um recurso do Postgres: o middleware troca o `search_path` da conexão para
  `clinica_<slug>, public` (`docs/ARQUITETURA.md`; `7a4da6a`). As fontes não dizem se isso pesou na escolha do banco.
- Em 2022, o time avaliou o Row Level Security do Postgres como alternativa de multi-tenancy (ata de 2022-05-20, opção c).
  A opção foi descartada por outros motivos (ver ADR-014).

### Negativas

- `Needs Input`: nenhuma fonte registra custos ou limitações atribuídos à escolha do banco. Os problemas do incidente de 2022
  (migrations por schema) são do modelo de tenancy (ADR-003), não do Postgres em si.

## Evidências

- Commits:
  - `c5c258b` (2019-04-01): "projeto inicial (laravel 5.8)", com `DB_CONNECTION=pgsql`.
  - `7a4da6a` (2019-05-08): "schema por clinica: ... search_path no middleware".
  - `ea99585` (2022-01-18), `3962b4f` (2023-04-11), `c83bd4a` (2024-05-14): atualizações de versão do Postgres no compose.
- Arquivos: `config/database.php`, `.env.example`, `docker-compose.yml`, `docker/postgres/criar-banco-testes.sql`.
- Rastros: `contexto/atas/2019-04-02-kickoff-tecnico.md` (seção 2, "Outros pontos de stack"), de 2019-04-02;
  `docs/postmortems/2022-04-12-deploy-travado.md` ("Postgres gerenciado na AWS (RDS)"); `contexto/LEIA-ME.md`.
