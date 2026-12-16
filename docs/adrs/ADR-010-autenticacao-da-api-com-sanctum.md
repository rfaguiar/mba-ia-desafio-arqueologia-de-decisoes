# ADR-010: Autenticação do app do paciente com Laravel Sanctum (token opaco por dispositivo)

- Status: Accepted
- Data: 2021-02-17
- Decisores: Rafael Lima (CTO) e Beatriz Nogueira, com Juliana Prado na discussão do #arquitetura
- Relações: depends on [ADR-009](ADR-009-api-rest-versionada-na-url.md)

## Contexto

A API REST do app do paciente (ADR-009) precisava autenticar pacientes, que até então não acessavam o sistema: o login era só da equipe
da clínica, com sessão (`docs/ARQUITETURA.md`, "Autenticação"). Era preciso poder derrubar o acesso: "paciente perde o celular, clínica
bloqueia o paciente, como derruba o token?" (Juliana, `contexto/slack/arquitetura.md`, 2021-02-17).

## Opções consideradas

1. **JWT com o pacote tymon/jwt-auth**, proposta da Beatriz, que o usava no emprego anterior. Revogação por blacklist no cache ou por
   token curto com refresh. Descartada: "jwt stateless é chato de revogar" (Juliana); "aí a gente reinventa sessão em cima de jwt" (Rafael).
2. **Laravel Sanctum**: "token opaco guardado no banco, revogar é apagar a linha" (Rafael); "é oficial do laravel, menos uma dependência de
   terceiro" (Beatriz).

## Decisão

Opção 2: "REST, /api/v1, Sanctum com um token por dispositivo" (Rafael, 2021-02-17). O paciente troca e-mail, senha e a clínica por um
token Bearer em `POST /api/v1/auth/token`; o nome do token é o dispositivo informado (`app/Http/Controllers/Api/V1/AuthController.php`).
As demais rotas exigem `auth:sanctum` (`routes/api.php`). A senha do paciente foi adicionada à ficha (`e75f608`, `7e10085`).

Na época do schema por clínica (ADR-003), a tabela de tokens ficava no schema da clínica, e o app mandava a clínica no header `X-Clinica`
para o middleware ajustar o `search_path` antes do Sanctum (Rafael, 2021-02-18). Com o schema único (ADR-014), o tenant passou a vir do dono do
token, e o header saiu (`9356b12`, 2022-07-12).

## Consequências

### Positivas

- Revogação simples: apagar o registro do token em `personal_access_tokens` (motivo da escolha).
- Sem dependência de terceiro para autenticação (pacote oficial do Laravel).

### Negativas

- Cada requisição autenticada consulta o banco para validar o token (decorrência de "token opaco guardado no banco"). `Needs Input`: as
  fontes não registram se isso foi medido ou ponderado.
- No HEAD, `config/sanctum.php` está com `'expiration' => null`, ou seja, tokens sem expiração por tempo. `Needs Input`: as fontes não dizem
  se isso é intencional; o risco está no HLD.

## Evidências

- Commits:
  - `4381c6b` (2021-03-02): "feat(api): instala sanctum".
  - `e75f608` (2021-03-04): "feat(api): login do paciente por token".
  - `7e10085` (2021-04-20): "feat: senha do app na ficha do paciente".
  - `9356b12` (2022-07-12): "fix(api): tenant identificado pelo dono do token".
- Arquivos: `config/sanctum.php`, `app/Http/Controllers/Api/V1/AuthController.php`, `routes/api.php`, `app/Models/Paciente.php`,
  `database/migrations/2019_12_14_000001_create_personal_access_tokens_table.php`.
- Rastros: `contexto/slack/arquitetura.md` (2021-02-17, decisão; 2021-02-18, tokens e schema da clínica).
