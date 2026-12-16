# ADR-012: Anexos no S3, privados, com download por URL pré-assinada

- Status: Accepted
- Data: 2021-08-10
- Decisores: Rafael Lima (CTO); implementação de Juliana Prado (upload e download) e Thiago Fonseca (bucket, disco S3 e migração)
- Relações: depends on [ADR-011](ADR-011-migracao-da-vps-para-a-aws.md)

## Contexto

Depois da migração para a AWS (ADR-011), Thiago colocou uma segunda instância da aplicação atrás do balanceador em 2021-08-09. No dia
seguinte, a Clínica Movimento relatou que "o anexo sumiu": um exame enviado de manhã dava 404, de forma intermitente. Os anexos ficavam
no disco local do servidor (storage/app/anexos, disco `anexos` em `config/filesystems.php`, segundo o `docs/ARQUITETURA.md`): o upload caía
numa instância e o download na outra. O mesmo motivo explicava usuários deslogados "do nada", porque a sessão era guardada em arquivo
em cada instância (`contexto/slack/arquitetura.md`, 2021-08-10). A segunda instância foi retirada até a correção.

## Opções consideradas

1. **Armazenamento de objetos no S3, com download por URL pré-assinada** (`temporaryUrl`), expirando em poucos minutos (Rafael).
2. `Needs Input`: as fontes não registram outras opções avaliadas (por exemplo, disco compartilhado entre instâncias, ou download pelo
   Laravel lendo do S3) nem por que foram descartadas.

## Decisão

Opção 1 (Rafael, 2021-08-10): "anexos vão pro S3. download por URL pré-assinada (`temporaryUrl`), expirando em poucos minutos. o arquivo
nunca fica público".

- Bucket com bloqueio de acesso público e criptografia, e uma role da aplicação só com put/get nele (Thiago, 2021-08-10 e 2021-08-12).
- Disco `s3` no Laravel e um serviço S3 local no compose de desenvolvimento (`72295a3`; na época, MinIO).
- `ArmazenamentoAnexos` grava em `tenants/{tenant}/agendamentos/{id}/{uuid}.{ext}` e gera URL temporária de 10 minutos (`1eec607`).
- Comando `anexos:migrar-para-s3` para copiar os cerca de 41 mil arquivos existentes (`220dd2e`), removido depois de executado (`d7a7363`).

"No mesmo movimento", a sessão foi para o Redis do ElastiCache (`4e96d46`). Por ser só troca de driver por configuração, isso não tem
ADR própria; está nos candidatos descartados do índice.

## Consequências

### Positivas

- A aplicação deixou de guardar estado em disco local: em 2021-08-18, duas instâncias voltaram ao balanceador, e o teste "alternando
  instância" passou (`contexto/slack/arquitetura.md`).
- O arquivo nunca fica público; o acesso exige login no painel e expira em minutos (`ArmazenamentoAnexos::VALIDADE_MINUTOS = 10`).

### Negativas

- Migração única de cerca de 41 mil arquivos, com conferência de contagem antes de apagar o disco local (2021-08-18 e 2021-08-19).
- Ajustes posteriores: content-type dos anexos (`6ac7756`) e testes com storage fake (`e1f518b`).
- Em desenvolvimento, é preciso um serviço S3 local; hoje ele é o s3mock (`23ac85a`, 2025-07-08), não mais o MinIO.
- `Needs Input`: as fontes não registram custo de armazenamento e de transferência do S3.

## Evidências

- Commits:
  - `72295a3` (2021-08-10): "feat: disco s3 e serviço s3 local no compose".
  - `1eec607` (2021-08-11): "feat: anexos no s3 com url temporária".
  - `220dd2e` (2021-08-12): "chore: comando para migrar anexos locais para o s3".
  - `4e96d46` (2021-08-17): "feat: sessões no redis".
  - `6ac7756` (2021-08-24): "fix: content-type dos anexos".
  - `23ac85a` (2025-07-08): "chore(infra): bucket criado na subida do s3 local".
- Arquivos: `app/Anexos/ArmazenamentoAnexos.php`, `app/Http/Controllers/AnexoController.php`, `config/filesystems.php`,
  `app/Console/Commands/MigrarAnexosParaS3.php`, `docker-compose.yml`, `docs/ARQUITETURA.md`.
- Rastros: `contexto/slack/arquitetura.md` (2021-08-10, incidente e decisão; 2021-08-12, bucket e comando; 2021-08-18 e 2021-08-19, migração concluída).
