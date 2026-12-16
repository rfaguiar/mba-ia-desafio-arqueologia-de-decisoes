# ADR-015: Busca de pacientes com Laravel Scout e Meilisearch

- Status: Rejected
- Data: 2023-05-09
- Decisores: proposta de Marcos Teixeira e Thiago Fonseca; teste autorizado e encerrado por Rafael Lima (CTO)
- Relações: nenhuma registrada

## Contexto

As clínicas grandes reclamavam da busca de pacientes: "se a recepção digita o nome com erro ou sem acento não acha"
(Marcos, `contexto/slack/geral.md`, 2023-05-09). A busca por nome era feita direto no banco (`app/Http/Controllers/PacienteController.php`).

## Opções consideradas

1. **Laravel Scout com Meilisearch**, num contêiner ao lado do worker: um buscador que "entende quando a pessoa digita 'Joao Sauza'
   querendo dizer 'João Souza'" (Marcos).
2. **Manter a busca no banco**, melhorando o filtro por nome se preciso (Thiago, 2023-06-06).

## Decisão

A opção 1 foi testada como prova de conceito por duas semanas ("ok, mas é teste. duas semanas e a gente decide", Rafael, 2023-05-09)
e **rejeitada** em 2023-06-06. Ficou a opção 2:

- "não compensou. é mais um serviço pra manter (índice, reindexação quando falha, backup, alerta), e pro volume atual a diferença foi pequena" (Marcos);
- "a maior clínica tem uns 30 mil pacientes. a busca de hoje no banco dá conta, e se precisar dá pra melhorar o filtro por nome" (Thiago);
- os três commits da prova de conceito foram revertidos na `main` (`c99efbb`, `307e564`, `a9de541`), e o contêiner do Meilisearch foi
  desligado em 2023-06-07.

## Consequências

### Positivas

- Nenhum serviço novo para operar. Durante o teste, o índice ficou desatualizado depois de um reinício do Meilisearch de madrugada, e as
  atualizações daquela hora se perderam (2023-05-24). Isso ilustra o custo de manutenção citado na decisão.
- A busca continua no PostgreSQL, sem sincronização de índice.

### Negativas

- A queixa original (erros de digitação e acentos) não é resolvida pelo buscador. `Needs Input`: as fontes não registram se o "filtro por
  nome" foi melhorado depois nem quais números o teste produziu além de "a diferença foi pequena".

## Evidências

- Commits:
  - `a08461f` (2023-05-16): "feat: busca de pacientes com scout (poc)".
  - `0494bd3` (2023-05-16): "chore: meilisearch no compose".
  - `8629f57` (2023-05-18): "feat: indexa pacientes no meilisearch".
  - `c99efbb`, `307e564`, `a9de541` (2023-06-06): os três reverts.
- Arquivos: `config/scout.php` (criado e removido), `app/Models/Paciente.php`, `app/Http/Controllers/PacienteController.php`, `docker-compose.yml`.
- Rastros: `contexto/slack/geral.md` (2023-05-09, proposta; 2023-05-18, indexação; 2023-05-24, índice desatualizado; 2023-06-06 e 2023-06-07, rejeição e desligamento).
