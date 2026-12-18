# ADR-008: SMS via Twilio como canal dos lembretes

- Status: Accepted
- Data: 2020-03-10
- Decisores: Rafael Lima (CTO), a partir da demanda trazida por Helena Duarte (CEO); integração feita por Marcos Teixeira
- Relações: depends on [ADR-007](ADR-007-interface-de-canal-de-lembrete.md); amended by [ADR-015](ADR-015-whatsapp-como-canal-principal-de-lembretes.md)

## Contexto

Helena conversou com seis clínicas, e todas disseram que "paciente não lê e-mail". Na Odonto Vila Mariana, as faltas subiram para 22%
em fevereiro de 2020. As clínicas pediam SMS, e muitas pediam WhatsApp (`contexto/slack/arquitetura.md`, 2020-03-10).

## Opções consideradas

1. **Continuar só no e-mail, melhorando texto e horário** (por exemplo, 24h e 2h antes), sugestão do Marcos. Descartada: "o paciente
   não abre o e-mail, não é questão de horário" (Helena); "ficar só no e-mail não resolve as faltas" (Rafael).
2. **WhatsApp.** Adiado: "whatsapp oficial hoje é bem burocrático. sms dá pra fazer rápido" (Juliana).
3. **SMS por provedor externo**: "provedor externo, não vou inventar nada. olhei o Twilio, API simples e tem número brasileiro" (Rafael).
   `Needs Input`: as fontes não registram se outros provedores de SMS foram comparados.

## Decisão

Opção 3: lembretes por SMS pelo Twilio, implementado como mais um `CanalLembrete` (`SmsTwilio`, `8aad430`), com o canal escolhido por
configuração para todo mundo (`ecca671`). O SMS foi para produção primeiro nas 3 parceiras (2020-03-16) e depois para as demais.

## Consequências

### Positivas

- Novo canal sem mexer no job, graças à ADR-007.
- `Needs Input`: as fontes não trazem medição do efeito do SMS sobre as faltas em 2020. O único número posterior é de 2023: no piloto do
  WhatsApp, "o SMS é o 18%", contra 11% com o WhatsApp (`contexto/slack/geral.md`, 2023-09-12).

### Negativas

- Custo por mensagem ("uns centavos", Marcos, 2020-03-11); em 2023, Rafael resumiu: "é caro por mensagem e paciente lê muito menos que whatsapp".
- Dependência de um provedor externo: em 2024-03-11, o Twilio ficou instável (timeouts), com jobs presos e SMS repetidos
  (`contexto/slack/arquitetura.md`, 2024-03-12).
- Telefones sem DDD exigiram normalização (`13eb367`).

## Emenda

Emendada pela [ADR-015](ADR-015-whatsapp-como-canal-principal-de-lembretes.md) (2023-09-12): o WhatsApp vira o canal principal e o SMS
fica como **fallback** (sem opt-in de WhatsApp ou se a mensagem falhar). O SMS via Twilio continua no HEAD (`app/Lembretes/Canais/SmsTwilio.php`).

## Evidências

- Commits:
  - `8aad430` (2020-03-12): "canal de sms (twilio)".
  - `ecca671` (2020-03-16): "config dos lembretes no env".
  - `13eb367` (2020-09-09): "corrige telefone sem ddd no sms".
  - `4c4d6a8` (2020-05-06): "testes dos canais de lembrete".
- Arquivos: `app/Lembretes/Canais/SmsTwilio.php`, `config/lembretes.php`, `app/Lembretes/Telefone.php`, `.env.example`.
- Rastros: `contexto/slack/arquitetura.md` (2020-03-10, decisão; 2020-03-11, conta e custo; 2020-03-16, produção; 2024-03-12, instabilidade);
  `contexto/slack/geral.md` (2023-09-12).
