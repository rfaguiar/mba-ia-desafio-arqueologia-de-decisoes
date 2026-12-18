# Arqueologia de decisões da Horalis

Reconstrução, a partir do código, do histórico do git e de rastros incompletos, das **decisões arquiteturais** da Horalis (SaaS de
agendamento para clínicas, PHP 8.2 + Laravel 10, de 2019 a 2025) e do **retrato da arquitetura de hoje**, sem inventar nada.

> O histórico prova o quê e quando; os rastros sugerem o porquê; o que nenhuma fonte responde vira `Needs Input`.

Enunciado original do desafio: [README do repositório base](https://github.com/devfullcycle/mba-ia-desafio-arqueologia-de-decisoes/blob/main/README.md)
(também no histórico deste fork, no commit `683762f`).

## Mapa da entrega e ordem de leitura

| Ordem | O quê | Onde |
|---|---|---|
| 1 | Este README: como o trabalho foi feito | `README.md` |
| 2 | Índice das decisões: tabela, linha do tempo, grafo de relações e candidatos descartados | [docs/adrs/README.md](docs/adrs/README.md) |
| 3 | As 15 ADRs, em ordem cronológica (comece pelas que o grafo liga: 003 → 014, 004 → 011, 005 → 006, 008 → 015) | [docs/adrs/](docs/adrs/) |
| 4 | HLD do sistema de hoje, com links para as ADRs vigentes | [docs/HLD.md](docs/HLD.md) |
| 5 | C4 de hoje: contexto, containers e componentes da aplicação | [docs/c4/horalis-c1.puml](docs/c4/horalis-c1.puml), [horalis-c2.puml](docs/c4/horalis-c2.puml), [horalis-c3.puml](docs/c4/horalis-c3.puml) |
| 6 | Bastidores: mapeamento de 30 candidatos, diário de erros da IA, script de verificação | [_mapeamento.md](docs/adrs/_mapeamento.md), [_diario.md](docs/adrs/_diario.md), [_verificacao.py](docs/adrs/_verificacao.py) |

Para conferir a entrega como o avaliador:

```bash
git merge-base --is-ancestor 683762f main && echo ok-ancestral
git diff --stat 683762f main -- . ':!docs/adrs' ':!docs/HLD.md' ':!docs/c4' ':!README.md'   # vazio
python -I docs/adrs/_verificacao.py . mermaid    # ADRs: nome, numeração, datas, status, seções, relações, hashes, caminhos e Mermaid
java -jar plantuml.jar -checkonly "docs/c4/*.puml"; echo $?   # 0
```

## Ferramentas de IA e o papel de cada uma

| Ferramenta | Papel |
|---|---|
| **Claude Code** (modelo Claude Opus 5.5, extensão do VS Code) | Agente principal. Leu os rastros, minerou o `git log`/`git show`, leu o código do HEAD, redigiu mapeamento, ADRs, índice, HLD, C4 e este README, e rodou os comandos de verificação e de git. Trabalhou em modo plano (plano aprovado antes de qualquer escrita) e depois em modo automático, fase a fase. |
| **Instruções de projeto** (arquivos AGENTS.md e CLAUDE.md, locais, não versionados) | Deixaram fixas, para toda sessão, as regras do enunciado: onde pode escrever, formato MADR, status em inglês, `Needs Input`, conferência de hash/caminho, sem reescrever histórico. |
| **Skills locais** do Claude Code | `architecture-decision-records` (estrutura e ciclo de vida de ADR) e `writing-design-docs` (tabela de fatos com fonte, escopo no cabeçalho), adaptadas: o formato que vale é o do enunciado, e o HLD descreve o estado atual em vez de propor. |
| **Scripts gerados pela IA e revisados** | [`docs/adrs/_verificacao.py`](docs/adrs/_verificacao.py): gate rodado antes de **cada** commit (hash com `git cat-file -e`, caminho com `git log main --`, data citada, status, seções, relações bidirecionais, Mermaid igual aos metadados). |
| **PlantUML** (jar oficial, local, fora do repositório) | `-checkonly` depois de cada nível do C4 e renderização PNG local para revisão visual. Nada foi enviado a serviços externos de renderização. |
| **GitHub CLI** (`gh`) | Um PR por fase no fork (`--repo` explícito), sem commit direto na `main`. |

Não usei os plugins do marketplace do curso (`adrs-management`, `diagrams-generator`). O formato deles (status traduzidos, outra data,
sem commits) exigiria reescrever tudo, então foi mais seguro escrever no formato pedido desde o início, com o gate validando.

## Como o trabalho foi organizado

A investigação seguiu a ordem de força das fontes: primeiro o que diz **por quê**, depois o que **prova**.

1. **Rastros primeiro** (`contexto/LEIA-ME.md`, as duas atas, o e-mail da DPO, os dois canais do Slack, `docs/ARQUITETURA.md` e o
   postmortem), para saber quais decisões têm discussão registrada e onde as fontes discordam.
2. **Histórico**: os 163 commits com `git log --date=short`; `git show --stat` em cada commit candidato; diffs de `docker-compose.yml`,
   `config/*.php`, migrations, `composer.json` e reverts. Os corpos das mensagens de commit foram conferidos: só os reverts têm texto,
   então o porquê não está no git.
3. **Código do HEAD**: tenancy, lembretes, API, anexos, criptografia, configuração e infraestrutura de dev.
4. **Mapeamento** de 30 candidatos (os dois últimos incluídos na auditoria final) com data, hashes, arquivos, rastro e o que as fontes dizem do porquê ([_mapeamento.md](docs/adrs/_mapeamento.md)).
5. **Triagem pelos 3 Es**: 15 viraram ADR, 15 ficaram de fora com justificativa (o teste do Meilisearch era uma ADR `Rejected` e
   passou para os descartados na correção do desafio; ver o erro E11). Relações (supersedes, amends, depends on, relates to) e
   divergências definidas antes de escrever.
6. **ADRs**, um commit por ADR ou por par ligado por supersedes/amends, cada um depois do gate passar.
7. **Índice**: tabela, linha do tempo, Mermaid conferido por script contra os metadados, descartados.
8. **HLD** a partir do código do HEAD, com a fonte marcada em cada afirmação ([código], [compose] ou [rastro]).
9. **C4** nível a nível, com `-checkonly` e renderização local depois de cada um.
10. **README** e conferência final.

Fluxo de git: uma branch por fase (docs/fase-1-mapeamento, docs/fase-3-adrs, docs/fase-4-indice, docs/fase-5-hld, docs/fase-6-c4,
docs/fase-7-readme), commits atômicos com o gate passando, PR para a `main` do fork e merge com merge commit. O histórico do base ficou intacto.

### Decisões de método que valem registrar

- **Data da ADR = primeiro registro da decisão citado na própria ADR**, nunca depois do último commit que a implementa. Por isso as ADR-001 e
  002 têm a data do primeiro commit (2019-04-01), e não a da ata (2019-04-02); ver o erro E5 abaixo.
- **Uma decisão por ADR**: a interface de canal (ADR-007) e a escolha do SMS/Twilio (ADR-008) nasceram na mesma conversa, mas uma sobrevive à
  outra (a ADR-015 emenda a 008 e reaproveita a 007).
- **Divergência registrada, não resolvida em silêncio**: o motivo da unificação de schemas (ata de 2022-05-20: deploy; Slack de 2023-10-17:
  economia de RDS) está na ADR-014, com a escolha da ata justificada.
- **`Needs Input` onde não há fonte**: o porquê do PostgreSQL (ADR-002), da VPS (ADR-004) e da AWS (ADR-011), entre outros.

## Prompts

O primeiro prompt, que escrevi para abrir o trabalho em modo plano:

```text
crie um plano com prompt profissional de arquiteto de software deste DESAFIO.md que esta na raiz do projeto,
seguindo o flxo de HLD e principalmente os criterios de aceite e entrega do desafio.
```

O prompt mestre, gerado no plano e adotado como regra para cada fase (a IA o reaplicava trocando `<FASE>` e `<FORMATO>`):

```text
Você é um arquiteto de software sênior fazendo arqueologia de decisões num monólito
Laravel 10 / PHP 8.2 (Horalis, SaaS de agendamento para clínicas, 2019–2025).

Fontes, em ordem de força de prova:
1. git log / git show  → prova O QUÊ e QUANDO (hash + data do commit).
2. Código no HEAD      → prova COMO é hoje.
3. Rastros (contexto/, docs/ARQUITETURA.md, docs/postmortems/) → sugerem o PORQUÊ;
   são incompletos, escritos de memória e podem divergir entre si e do código.

Regras inegociáveis:
- Toda afirmação vem com: hash curto, data AAAA-MM-DD, caminho do arquivo ou rastro (arquivo + data/linha).
- Se o porquê, as alternativas ou as consequências não estiverem escritos numa fonte, escreva
  literalmente "Needs Input: <o que falta saber>". Não deduza nem preencha com "boas práticas".
- Se duas fontes divergirem sobre o motivo, cite as duas, diga qual adota e por quê
  (critério: proximidade temporal, quem decidiu, registro formal > chat).
- Uma decisão por ADR. Aplique a regra dos 3 Es (estrutural, evidente, estável): upgrade de
  framework, bump de versão, formatador, tuning de config/infra e correções pontuais NÃO são ADR.
- Não proponha mudanças nem opine sobre decisões antigas. Riscos vão só para o HLD.
- Descreva o sistema como está no HEAD; o que deixou de existir é histórico, nunca "atual".

Tarefa desta fase: <FASE>.
Saída: <FORMATO>. Ao final, liste cada hash e caminho citado para eu conferir.
```

A correção que escrevi ao revisar o plano, que definiu o fluxo de git de toda a entrega:

```text
cada step de faze é um commit atomico com gates passando, cada fase é uma branch com PR para branch main,
não fazer commit ou push direto na main, não subir branchs, PR ou commit direto para o fork original
repositorio fullcycle, subir PRs e commit somente parao repositorio fork rfaguiar. apos corrigir o que foi
pedido esta aprovado e deve seguir para o auto mode.
```

O modelo de ADR que a IA recebeu na fase 3, adaptado do MADR às regras do enunciado:

```text
# ADR-NNN: Título
- Status: Accepted | Superseded | Rejected ...      (em inglês, nunca traduzir)
- Data: AAAA-MM-DD                                  (data de um commit ou rastro citado em Evidências)
- Decisores: (da fonte, ou Needs Input)
- Relações: supersedes [ADR-00X](ADR-00X-....md) ... (substituição e emenda nos dois lados)
## Contexto
## Opções consideradas
## Decisão
## Consequências   (### Positivas / ### Negativas, só das fontes; o resto é Needs Input)
## Divergência entre fontes   (quando houver)
## Evidências   (commits: hash curto + data + assunto; arquivos; rastros)
```

## Erros da IA que foram pegos

Todos estão no [diário](docs/adrs/_diario.md), registrados na hora (E1 a E10) ou ao receber a correção do desafio (E11). Os mais relevantes:

**1. Consequência deduzida apresentada como registrada (E7).** No rascunho da ADR-013, a IA escreveu que, com a criptografia, o CPF deixava
de "servir para busca parcial". *Evidência:* nem o e-mail da DPO (`contexto/emails/2022-05-03-dpo-criptografia.md`) nem a ata de 2022-05-20
falam disso; o e-mail diz só que "o CPF criptografado não pode ser pesquisado diretamente". *Correção:* a frase ficou restrita ao que a fonte
diz. É exatamente o tipo de lacuna preenchida "com o que soa razoável" que o desafio pede para separar.

**2. Data de ADR fora da janela da decisão (E5).** O plano datava a ADR do monólito pela ata do kickoff (2019-04-02). *Evidência:*
`git log -1 --date=short c5c258b` e `92b00f0` mostram 2019-04-01. O projeto e a remoção do front-end ("vamos de blade puro") são de um dia
antes da ata, então a data da ata cairia fora da janela que vai até o último commit de implementação. *Correção:* ADR-001 e 002 com 2019-04-01
e o critério de data escrito no mapeamento.

**3. Commit usado como prova do que ele não prova (E4).** O plano listava `d93c79b` ("scheduler em contêiner próprio") como evidência da
migração para a AWS. *Evidência:* `git show d93c79b` altera só o `docker-compose.yml` de desenvolvimento. A saída da VPS aparece em `cad4e26`,
que remove `scripts/deploy.sh` e `scripts/crontab`. *Correção:* a ADR-011 cita `cad4e26` e `69b2887`, e `d93c79b` aparece só como consequência.

**4. Ajuste de configuração proposto como ADR (E3).** O plano tinha "sessão no Redis" como ADR própria. *Evidência:* `git show --stat 4e96d46`
mostra 4 linhas de configuração, e o próprio Slack trata o assunto como detalhe ("sessão é só SESSION_DRIVER=redis"). *Correção:* foi para os
descartados do índice (falha no E de estrutural) e entrou como contexto da ADR-012.

**5. Diagrama afirmando um fluxo que não existe (E9).** O rascunho do C2 dizia que a aplicação web despacha jobs. *Evidência:*
`grep -rn "dispatch" app` mostra um único despacho de job, em `app/Console/Commands/EnfileirarLembretes.php` (scheduler). Os listeners do
evento de status são síncronos. *Correção:* a relação virou "Sessões do painel e cache".

**6. A IA "corrigiu" o que estava certo (E1).** O plano dizia que o repositório é um fork e que `gh pr create` sem `--repo` abriria o PR
no devfullcycle. Na fase 0, a IA filtrou a saída do `gh` por um campo que não existe (`.parent.nameWithOwner`), recebeu vazio e registrou o
plano como errado. *Evidência:* na auditoria final, `gh api repos/rfaguiar/mba-ia-desafio-arqueologia-de-decisoes -q .parent.full_name`
voltou "devfullcycle/mba-ia-desafio-arqueologia-de-decisoes". *Correção:* o registro foi reescrito; o `--repo` explícito, mantido por
precaução em todos os PRs, era de fato necessário. Uma correção da IA também precisa de prova.

**7. Experimento temporário registrado como ADR (E11).** A IA criou uma ADR `Rejected` para o teste do Meilisearch, e o erro só foi pego na
correção do desafio. *Evidência:* o teste entrou em `a08461f`, `0494bd3` e `8629f57` (maio de 2023) e saiu nos reverts `c99efbb`, `307e564` e
`a9de541` (2023-06-06); não há nada dele no HEAD. *Correção:* a ADR foi retirada, o candidato foi para os descartados do índice (falha em estável
e estrutural), e a ADR do WhatsApp passou de 016 para 015, para a numeração não ter buraco.

Também foram pegos: uma lista inicial de candidatos sem Postgres e sem a VPS, o que deixaria de fora a substituição VPS → AWS (E2); um papel
inventado para o commit `4381c6b` (E6); caminhos abreviados no HLD que não existem no git (E8); e um diagrama de sequência do HLD que não
renderizava por causa de `;` nas mensagens, achado só ao renderizar localmente na auditoria final (E10).
A maior parte foi pega pelo mesmo hábito: perguntar "de onde saiu?" e rodar `git show` ou o gate antes de aceitar.

## Restrições respeitadas

- Só foram escritos `docs/adrs/`, `docs/HLD.md`, `docs/c4/` e este `README.md`; código, configuração, testes e rastros estão como no base.
- O último commit do base (`683762f`) é ancestral da `main`; nada de rebase, squash ou force push.
- Onde uma fonte parece errada ou desatualizada (por exemplo, `docs/ARQUITETURA.md`), isso está registrado no HLD (seção 11) e nas ADRs, sem
  corrigir a fonte.
