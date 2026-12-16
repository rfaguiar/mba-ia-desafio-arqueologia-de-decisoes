# ADR-013: Criptografia em nível de campo para CPF e notas clínicas, com hash com chave para a busca por CPF

- Status: Accepted
- Data: 2022-05-03
- Decisores: Paula Mendes (DPO, consultoria externa), que deu a orientação; Rafael Lima (CTO), que a aceitou em 2022-05-04
- Relações: nenhuma de saída (a ADR-014 declara que depende desta)

## Contexto

Depois do incidente de 2022-04-12 (ADR-014), a equipe passou a avaliar a unificação dos dados de todas as clínicas numa base só e
consultou a DPO. Até ali, a separação física por schema (ADR-003) dava "de graça" um nível de proteção. A DPO respondeu por escrito
em 2022-05-03 que a unificação não é proibida pela LGPD, mas reduz essa proteção. O e-mail diz que notas clínicas (dado de saúde,
sensível) e CPF ficariam expostos a "qualquer pessoa ou rotina com acesso ao banco, ou uma consulta mal escrita que traga registros
de outra clínica" (`contexto/emails/2022-05-03-dpo-criptografia.md`).

## Opções consideradas

1. **Criptografia em nível de campo pela aplicação** para `cpf` e `notas_clinicas`, com um hash com chave do CPF para a busca. Orientação da DPO.
2. **Confiar só na criptografia em repouso do banco gerenciado** (o RDS já estava com criptografia de disco). A DPO a julgou
   insuficiente: protege contra levarem o disco ou um backup, não contra acesso pela aplicação nem contra consultas.
3. **Unificar primeiro e criptografar depois.** A DPO não recomendou: "não recomendo fazer as duas coisas ao mesmo tempo nem 'criptografar depois'".

## Decisão

Opção 1, aceita por Rafael em 2022-05-04 ("Vamos fazer a criptografia de CPF e notas clínicas antes de qualquer unificação, com o
hash para a busca por CPF do jeito que você descreveu"):

- `cpf` (em `pacientes`) e `notas_clinicas` (em `agendamentos`) usam o cast `encrypted` do Laravel (`1be1d22`);
- a coluna `cpf_hash` guarda um HMAC-SHA256 do CPF com chave própria (`CPF_HASH_KEY`, separada da `APP_KEY`), e a busca por CPF compara
  esse hash (`98ff77d`, `app/Criptografia/HashCpf.php`);
- os dados existentes foram convertidos com o comando `pacientes:criptografar` (`1896d92`);
- a unificação de schemas (ADR-014) só começaria depois disso em produção. A ata de 2022-05-20 registra essa condição.

## Consequências

### Positivas

- Quem consulta a tabela diretamente vê o CPF e as notas clínicas embaralhados; só a aplicação, com a chave, consegue ler.
- A recepção continua buscando paciente por CPF, via `cpf_hash` (`PacienteController`, rota `pacientes.busca`).
- Abriu caminho para a ADR-014: a ata de 2022-05-20 registra que a migração só começaria com a criptografia em produção.

### Negativas

- O CPF deixa de ser pesquisável diretamente e de servir para busca parcial: só a igualdade do hash funciona (consequência do mecanismo
  descrito no e-mail: "o CPF criptografado não pode ser pesquisado diretamente").
- Duas chaves para guardar fora do banco (`APP_KEY` para o cast e `CPF_HASH_KEY` para o hash); a DPO pede que a chave do hash "fique
  separada do banco, como a chave de criptografia".
- `Needs Input`: as fontes não dizem como as chaves são guardadas e rotacionadas em produção, nem se houve impacto de desempenho.

## Evidências

- Commits:
  - `1be1d22` (2022-05-10): "feat: criptografia de cpf e notas clínicas".
  - `98ff77d` (2022-05-12): "feat: busca de paciente por cpf com hash".
  - `1896d92` (2022-05-17): "chore: comando para criptografar dados existentes".
  - `0b019de` (2022-05-24): "test: criptografia de campos e busca por cpf".
- Arquivos: `app/Models/Paciente.php`, `app/Models/Agendamento.php`, `app/Criptografia/HashCpf.php`,
  `app/Console/Commands/CriptografarDadosPacientes.php`, `database/migrations/2022_05_10_142000_altera_cpf_para_text_em_pacientes.php`,
  `database/migrations/2022_05_12_110000_add_cpf_hash_to_pacientes_table.php`, `config/app.php`.
- Rastros: `contexto/emails/2022-05-03-dpo-criptografia.md` (orientação da DPO, 2022-05-03; resposta do Rafael, 2022-05-04);
  `contexto/atas/2022-05-20-reuniao-tenancy.md` (seção "Condição para a migração").
