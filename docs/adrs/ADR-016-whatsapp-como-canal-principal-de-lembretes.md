# ADR-016: WhatsApp pela Cloud API da Meta como canal principal dos lembretes, com SMS de fallback e opt-in do paciente

- Status: Accepted
- Data: 2023-09-12
- Decisores: Rafael Lima (CTO), que anunciou; implementação de Marcos Teixeira (canal e fallback) e Beatriz Nogueira (opt-in)
- Relações: amends [ADR-008](ADR-008-sms-via-twilio-para-lembretes.md); depends on [ADR-007](ADR-007-interface-de-canal-de-lembrete.md)

## Contexto

O WhatsApp era pedido pelas clínicas desde 2020, quando foi adiado por ser "bem burocrático" (ADR-008). Em 2023, um piloto em 40 clínicas
(julho e agosto) mediu as faltas caindo de 18% (SMS) para 11% com o WhatsApp (`contexto/slack/geral.md`, 2023-09-12).

## Opções consideradas

1. **Ficar só no SMS** (pergunta do Thiago, "já que funcionava"). Descartada: "o SMS é o 18% do piloto. é caro por mensagem e paciente lê
   muito menos que whatsapp" (Rafael).
2. **WhatsApp por um BSP (intermediário)**, "o caminho mais comum" segundo Thiago. Descartada: "olhamos dois BSPs. cobram por mensagem em
   cima do que a meta já cobra, e seria mais um intermediário guardando dado de paciente" (Juliana).
3. **WhatsApp direto pela Cloud API da Meta**: "ficou simples: template aprovado no gerenciador da Meta e uma chamada HTTP por lembrete" (Rafael).

## Decisão

Opção 3, a partir de 2023-09-12, em todas as clínicas:

- novo canal `WhatsAppCloud`, que chama `graph.facebook.com` com um template aprovado (`174d1ba`);
- o WhatsApp só vai para paciente com `aceita_whatsapp` marcado no cadastro do painel (`e1dc55f`); "no app entra na próxima versão" (Beatriz);
- `CanalComFallback` tenta os canais na ordem de `config/lembretes.php` (`'canais' => ['whatsapp', 'sms']`): sem aceite, ou se a mensagem
  falhar, sai SMS como antes (`16d93d2`); `FabricaDeCanais` monta a cadeia.

## Consequências

### Positivas

- Faltas de 18% para 11% nas clínicas do piloto (Rafael, 2023-09-12), número que a empresa passou a divulgar com a ressalva "nas clínicas do piloto".
- Entrou como mais uma implementação de `CanalLembrete`, "quase não mexemos no job" (Marcos), graças à ADR-007.
- Sem intermediário adicional guardando dado de paciente (motivo do descarte do BSP).

### Negativas

- O SMS continua necessário como fallback, então são dois provedores externos para manter (Meta e Twilio).
- Depende de template aprovado no gerenciador da Meta e do opt-in de cada paciente; sem aceite, o paciente continua no SMS.
- `Needs Input`: as fontes não registram o custo comparado WhatsApp × SMS nem o plano para o opt-in no app (a "próxima versão" citada por Beatriz).

## Evidências

- Commits:
  - `174d1ba` (2023-09-05): "feat: canal de whatsapp pela cloud api".
  - `e1dc55f` (2023-09-06): "feat: opt-in de whatsapp no cadastro do paciente".
  - `16d93d2` (2023-09-12): "feat: whatsapp como canal principal com fallback para sms".
  - `0e38e8f` (2023-09-19): "test: fallback dos canais de lembrete".
- Arquivos: `app/Lembretes/Canais/WhatsAppCloud.php`, `app/Lembretes/CanalComFallback.php`, `app/Lembretes/FabricaDeCanais.php`,
  `config/lembretes.php`, `database/migrations/2023_09_06_104000_add_aceita_whatsapp_to_pacientes_table.php`, `tests/Unit/CanalComFallbackTest.php`.
- Rastros: `contexto/slack/geral.md` (2023-09-12, anúncio, números do piloto e alternativas); `contexto/slack/arquitetura.md` (2020-03-10, WhatsApp adiado).
