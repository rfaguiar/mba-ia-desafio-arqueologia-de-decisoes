# ADR-009: API REST no monólito, com a versão na URL (`/api/v1`)

- Status: Accepted
- Data: 2021-02-17
- Decisores: Rafael Lima (CTO) e Beatriz Nogueira, com participação de Marcos Teixeira e Juliana Prado
- Relações: relates to [ADR-001](ADR-001-monolito-laravel-com-telas-blade.md)

## Contexto

Em fevereiro de 2021, Rafael e Beatriz fecharam o escopo da primeira versão do app do paciente: ver horários livres, marcar, ver
os agendamentos e cancelar. Até então, tudo no sistema era Blade (ADR-001), e o app precisava de uma API. Um app de loja não pode
ser forçado a atualizar: "tem paciente que vai ficar meses com a versão velha instalada" (Beatriz, `contexto/slack/arquitetura.md`, 2021-02-17).

## Opções consideradas

1. **REST com a versão na URL (`/api/v1/...`)**: proposta da Beatriz. Se o contrato mudar muito, nasce `/api/v2` e a v1 continua viva.
2. **REST com a versão no header**: levantada por Marcos ("não seria mais correto?").
3. **GraphQL**: era o plano registrado em 2019 em `docs/ARQUITETURA.md` ("App do paciente em React Native, consumindo uma API GraphQL").
   `Needs Input`: a discussão de 2021 não menciona GraphQL; não se sabe se a opção foi reavaliada nem por que foi abandonada.
4. `Needs Input`: as fontes não dizem se uma API fora do monólito chegou a ser considerada. O registro é só "a api mora no mesmo
   monolito, em routes/api.php" (Rafael, 2021-02-17).

## Decisão

Opção 1: API REST dentro do monólito, em `routes/api.php`, com prefixo `/api/v1`. A versão vai na URL porque "é mais fácil de
enxergar no log e de rotear. e no app é só a base url" (Beatriz). Rafael fechou com "vai de URL. simples".

Os endpoints foram implementados entre 2021-03-04 e 2021-03-23 (horários livres, agendamentos do paciente, cancelamento, testes da v1)
e a v1 foi para produção em 2021-03-24 (`contexto/slack/arquitetura.md`).

## Consequências

### Positivas

- O contrato se manteve estável: em 2023-08-01, "o app 3.0 continua usando /api/v1, não precisou de v2". No upgrade para o
  Laravel 10, "a api não mudou nada pra fora" (`contexto/slack/arquitetura.md`, 2023-07-05).
- A API reaproveita os models, as regras de agenda e o isolamento por clínica do monólito. Hoje os controllers da API ficam em
  `app/Http/Controllers/Api/V1/` e usam o mesmo serviço de disponibilidade do painel (`8cd4f7d`).

### Negativas

- `Needs Input`: as fontes não registram custos da escolha. O compromisso de manter a v1 viva enquanto houver app antigo instalado
  está na própria discussão, mas nunca foi posto à prova: não existe v2.

## Divergência entre fontes

O `docs/ARQUITETURA.md` (2019) previa GraphQL para o app. O Slack de 2021 e o código (`routes/api.php`) mostram REST. Sobre o que foi
feito, adotamos o código e o Slack de 2021: são posteriores e mostram a implementação. O documento de 2019 é uma intenção que não
se concretizou. O motivo da troca não aparece em nenhuma fonte (`Needs Input`, opção 3).

## Evidências

- Commits:
  - `4381c6b` (2021-03-02): "feat(api): instala sanctum" (primeiro commit da API; altera `routes/api.php`).
  - `c1f87bc` (2021-03-09): "feat(api): horários livres do profissional".
  - `5d1b376` (2021-03-11): "feat(api): agendamentos do paciente".
  - `b267361` (2021-03-17): "feat(api): cancelamento pelo app".
  - `4f09b9c` (2021-03-23): "test(api): endpoints da v1".
  - `1cd87ff` (2021-07-13): "feat(api): paginação na lista de agendamentos".
- Arquivos: `routes/api.php`, `app/Http/Controllers/Api/V1/HorarioController.php`, `app/Http/Controllers/Api/V1/AgendamentoController.php`,
  `app/Http/Resources/AgendamentoResource.php`, `docs/ARQUITETURA.md`.
- Rastros: `contexto/slack/arquitetura.md` (2021-02-17, decisão; 2021-03-24, v1 em produção; 2023-07-05 e 2023-08-01, contrato mantido).
