# Diário da investigação e dos erros da IA

Artefato intermediário (fora do padrão `ADR-*`). Registra, **no momento em que acontecem**, as afirmações da IA
(Claude Code) que não resistiram à conferência contra as fontes, e o que foi feito. É a base da seção
"Erros da IA" do [README](../../README.md).

Formato: o que a IA afirmou → evidência que desmentiu → correção.

---

## E1. A IA "corrigiu" uma premissa que estava certa (fase 0; revisado na auditoria final)

- **Afirmação original (correta):** no plano, a IA afirmou que o repositório rfaguiar/mba-ia-desafio-arqueologia-de-decisoes é um fork
  do GitHub e que, por isso, `gh pr create` sem `--repo` abriria o PR no repositório pai (devfullcycle).
- **O erro:** na fase 0, a IA rodou `gh repo view --json parent` com o filtro `.parent.nameWithOwner`, recebeu uma string vazia e concluiu
  que o repositório "não tem um pai ligado". Registrou isso aqui como um erro do plano.
- **Evidência que desmentiu a "correção":** na auditoria final, `gh repo view --json isFork` voltou `true` e
  `gh api repos/rfaguiar/mba-ia-desafio-arqueologia-de-decisoes -q .parent.full_name` voltou "devfullcycle/mba-ia-desafio-arqueologia-de-decisoes".
  O objeto `parent` do `gh repo view` não tem o campo `nameWithOwner` (tem `owner.login` e `name`), então a string vazia era do filtro,
  não do GitHub.
- **Correção:** este registro foi reescrito. A regra do plano estava certa e foi seguida em todos os PRs (`--repo` explícito e URL conferida).
  Lição: uma "correção" feita pela IA também precisa ser conferida; uma saída vazia é falta de dado, não evidência.

## E2. Lista inicial de candidatos sem Postgres e sem a VPS (fase 1)

- **Afirmação da IA:** a primeira lista de candidatos começava em "monólito Laravel + Blade" e "schema por clínica", e tratava a
  migração para a AWS como uma decisão sem antecessora.
- **Evidência:** a ata `contexto/atas/2019-04-02-kickoff-tecnico.md` registra, em "Outros pontos de stack", o banco Postgres e a
  hospedagem numa VPS única. A VPS aparece no histórico em `48fa4b5` (2019-06-25, `scripts/deploy.sh`) e sai em `cad4e26` (2021-06-08).
- **Correção:** entraram dois candidatos: PostgreSQL (porquê sem fonte → `Needs Input`) e VPS única, que é **substituída** pela
  migração para a AWS. Sem isso, a relação `supersedes` VPS → AWS ficaria de fora.

## E3. "Sessão no Redis" proposta como ADR própria (fase 1)

- **Afirmação da IA:** no plano, a sessão no Redis (`4e96d46`) era o candidato #10, uma ADR separada.
- **Evidência:** `git show --stat 4e96d46` mostra 3 arquivos e 4 linhas (`config/session.php`, `config/cache.php`, `.env.example`):
  é troca de driver por configuração. O próprio rastro trata a mudança como detalhe ("sessão é só SESSION_DRIVER=redis, usa a conexão
  que já existe", `contexto/slack/arquitetura.md`, 2021-08-10). Pela regra dos 3 Es e pelo enunciado, ajuste de configuração não vira ADR.
- **Correção:** foi para os candidatos descartados do índice e aparece como consequência na ADR dos anexos no S3, que é a decisão estrutural
  daquele dia (deixar a aplicação sem estado local para rodar em mais de uma instância).

## E4. `d93c79b` citado como evidência da migração para a AWS (fase 1)

- **Afirmação da IA:** o plano listava `d93c79b` ("scheduler em contêiner próprio") como evidência da ida para a AWS.
- **Evidência:** `git show d93c79b` altera só o `docker-compose.yml` de desenvolvimento. Não fala de AWS, RDS nem ElastiCache.
  O que mostra a saída da VPS é `cad4e26` (remove `scripts/deploy.sh`, `scripts/crontab` e `scripts/supervisor/horalis-worker.conf`).
- **Correção:** a ADR da AWS cita `cad4e26` e `69b2887` (aplicação atrás de balanceador). `d93c79b` aparece só como consequência
  (o cron da VPS sai e o `schedule:work` ganha contêiner), sem ser tratado como prova da migração.

## E5. Data da ADR do monólito fora da janela da decisão (fase 2)

- **Afirmação da IA:** o plano dava 2019-04-02 (data da ata do kickoff) como data do "Monólito Laravel + Blade".
- **Evidência:** `git log -1 --date=short c5c258b` e `92b00f0` mostram 2019-04-01: o projeto Laravel foi criado e o front-end do
  skeleton removido ("vamos de blade puro") **um dia antes** da ata. Pela regra do enunciado, a janela vai do primeiro registro
  até o último commit que implementa a decisão. Como os dois commits são do dia 1, a data da ata cairia fora dela.
- **Correção:** as ADR-001 e 002 usam 2019-04-01, a data de `c5c258b`, citado nas duas. O critério de data ficou escrito no mapeamento
  (`docs/adrs/_mapeamento.md`, triagem): primeiro registro citado na ADR, nunca depois do último commit de implementação.

## E6. Papel inventado para um commit na ADR-009 (fase 3)

- **Afirmação da IA:** no rascunho da ADR-009, `4381c6b` foi descrito como o commit que "cria a estrutura de `routes/api.php` usada pela v1".
- **Evidência:** `git show --stat 4381c6b` mostra só 3 linhas alteradas em `routes/api.php` (o arquivo já existia no skeleton do Laravel),
  e as rotas da v1 só aparecem em `e75f608`, `c1f87bc`, `5d1b376` e `b267361`.
- **Correção:** a evidência passou a dizer só o que o diff prova: "primeiro commit da API; altera `routes/api.php`".

## E7. Consequência deduzida sem fonte na ADR-013 (fase 3)

- **Afirmação da IA:** o rascunho da ADR-013 dizia que, com a criptografia, o CPF deixava de "servir para busca parcial".
- **Evidência:** nem o e-mail da DPO (`contexto/emails/2022-05-03-dpo-criptografia.md`) nem a ata de 2022-05-20 falam de busca parcial.
  O e-mail diz só que "o CPF criptografado não pode ser pesquisado diretamente". A busca parcial era uma inferência da IA sobre o mecanismo,
  apresentada como consequência registrada.
- **Correção:** a frase ficou restrita ao que a fonte diz ("deixa de ser pesquisável diretamente: a busca passa a depender do hash").
  Regra reforçada para as ADRs seguintes: consequência sem fonte vira `Needs Input` ou fica de fora.

## E8. Caminhos abreviados no HLD que não existem no git (fase 5)

- **Afirmação da IA:** o rascunho do HLD citava, entre crases, "Canais/WhatsAppCloud", "Auth/LoginController", o nome do pacote do
  Sentry e o fuso "America/Sao_Paulo", como se fossem caminhos.
- **Evidência:** o script de gate (`git log main --oneline -- <caminho>` para cada caminho entre crases) voltou vazio para os nove casos.
  O avaliador extrai os caminhos citados do mesmo jeito, e caminho que não existe conta como inventado.
- **Correção:** os caminhos foram escritos por inteiro (`app/Lembretes/Canais/WhatsAppCloud.php`,
  `app/Http/Controllers/Auth/LoginController.php`), e nomes que não são caminhos saíram das crases.

## E9. C2 dizia que a aplicação web despacha jobs (fase 6)

- **Afirmação da IA:** no rascunho do `docs/c4/horalis-c2.puml`, a relação aplicação → Redis dizia "Sessão, cache e despacho de jobs".
- **Evidência:** `grep -rn "dispatch" app` mostra um único despacho de job, em `app/Console/Commands/EnfileirarLembretes.php`, que roda
  no scheduler. O outro `dispatch` é do evento `AgendamentoStatusAlterado`, cujos listeners são síncronos (não implementam `ShouldQueue`).
- **Correção:** a relação virou "Sessões do painel e cache". O despacho de jobs ficou só na relação scheduler → Redis.

## E10. Diagrama de sequência do HLD que não renderizava (auditoria final)

- **Afirmação da IA:** o HLD foi entregue dizendo que todos os diagramas Mermaid eram de sintaxe padrão. A renderização no GitHub tinha
  ficado como "não verificada".
- **Evidência:** na auditoria, cada bloco Mermaid foi extraído e renderizado com o mermaid-cli local. O diagrama de sequência da seção 4.2
  falhou com `Parse error on line 8`: no Mermaid, `;` separa comandos, e as mensagens "tenant por slug; paciente por e-mail" e
  "transação; profissional com lockForUpdate; ..." eram cortadas no meio. O grafo do índice e os outros dois diagramas do HLD renderizaram.
- **Correção:** as mensagens foram reescritas sem `;`, e o diagrama foi renderizado de novo sem erro. Lição: "sintaxe padrão" não substitui
  renderizar.

## E11. Experimento temporário registrado como ADR (correção do desafio)

- **Afirmação da IA:** na triagem, o teste de busca com Laravel Scout e Meilisearch passou pelos 3 Es e virou uma ADR `Rejected` (a antiga ADR-015).
- **Evidência:** quem apontou o erro foi a correção do desafio. O próprio rastro chama de teste ("ok, mas é teste. duas semanas e a gente
  decide", `contexto/slack/geral.md`, 2023-05-09). Os commits `a08461f`, `0494bd3` e `8629f57` foram revertidos em 2023-06-06 (`c99efbb`,
  `307e564`, `a9de541`), e não há Scout nem Meilisearch no código do HEAD.
- **Correção:** a ADR foi retirada, e o candidato foi para os descartados do índice, por falhar em estável e em estrutural. A ADR do WhatsApp
  passou de 016 para 015, com links, linha do tempo e grafo atualizados. Lição: ter discussão e commits torna um teste evidente, mas não
  estável.
