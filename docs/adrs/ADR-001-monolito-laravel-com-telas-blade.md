# ADR-001: Monólito Laravel com telas renderizadas em Blade

- Status: Accepted
- Data: 2019-04-01
- Decisores: Rafael Lima (CTO), Juliana Prado, Helena Duarte (CEO), presentes no kickoff técnico
- Relações: relates to [ADR-009](ADR-009-api-rest-versionada-na-url.md)

## Contexto

Em abril de 2019, a Horalis precisava colocar no ar, em **três meses**, um MVP de agendamento para três clínicas parceiras
(agenda por profissional, cadastro de pacientes, marcação pela recepção, lembrete por e-mail, relatório mensal). O prazo era
"inegociável", porque a primeira mensalidade das parceiras começava a contar em julho. O time técnico eram duas pessoas
(Rafael e Juliana) (ata do kickoff, seções 1 e 4).

## Opções consideradas

1. **Monólito em PHP com Laravel, com telas renderizadas no servidor em Blade, sem front-end separado.**
2. **Back-end em Node com uma SPA em React** (ata do kickoff, seção 2).

## Decisão

Opção 1. A Horalis é um monólito Laravel com telas Blade. O projeto nasceu em Laravel 5.8 (`c5c258b`) e, no mesmo dia, o
front-end JavaScript do skeleton (Vue, Sass, webpack) foi removido, com a mensagem "vamos de blade puro" (`92b00f0`).

Motivos registrados na ata:

- o time domina PHP e Laravel e já entregou projetos assim;
- com três meses de prazo, não havia espaço para aprender stack nova nem para manter dois projetos (API + front);
- as telas do MVP são formulários e listagens, sem necessidade de interface muito dinâmica.

A opção 2 foi descartada porque ninguém do time tinha experiência real com Node + React, e o prazo não comportava a curva de aprendizado.

## Consequências

### Positivas

- Um único projeto e uma única linguagem para o time de duas pessoas, dentro do prazo do MVP: o MVP foi ao ar para as três
  parceiras em 2019-07-01 (`contexto/slack/arquitetura.md`).
- Sem build de JavaScript: cada tela é uma view Blade e o visual vem de um CSS simples (`docs/ARQUITETURA.md`, seção "Visão geral";
  `public/css/painel.css`).
- Quando surgiu o app do paciente, em 2021, a API foi construída dentro do mesmo monólito, em `routes/api.php` (ver ADR-009).

### Negativas

- A própria ata registra o limite: Rafael comentou que "pode fazer sentido rever no futuro se houver app ou front mais rico".
- `Needs Input`: as fontes não registram custos observados da escolha (por exemplo, limites de interface no painel ou de escala do
  monólito). O `docs/ARQUITETURA.md` de 2019 previa "separar a agenda num microsserviço em 2020", mas nenhum commit implementa isso.
  O HEAD continua um monólito, e não há registro de por que o plano foi deixado de lado.

## Evidências

- Commits:
  - `c5c258b` (2019-04-01): "projeto inicial (laravel 5.8)".
  - `92b00f0` (2019-04-01): "remove frontend do skeleton, vamos de blade puro". Apaga `package.json`, `webpack.mix.js`, `resources/js/app.js`.
  - `5a498bb` (2019-04-04): "layout base do painel".
- Arquivos: `composer.json`, `resources/views/layouts/painel.blade.php`, `public/css/painel.css`, `docs/ARQUITETURA.md`.
- Rastros: `contexto/atas/2019-04-02-kickoff-tecnico.md` (seção 2, "Stack e forma de construir o sistema"), de 2019-04-02;
  `contexto/slack/arquitetura.md` (2019-07-01, MVP no ar; 2021-02-17, "tudo blade").
