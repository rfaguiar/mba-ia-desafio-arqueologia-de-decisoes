# ADR-007: Interface `CanalLembrete` entre o job de lembrete e os provedores de envio

- Status: Accepted
- Data: 2020-03-10
- Decisores: Rafael Lima (CTO), com Juliana Prado, Marcos Teixeira e Helena Duarte (CEO) na conversa do #arquitetura
- Relações: depends on [ADR-006](ADR-006-fila-redis-com-worker-dedicado.md)

## Contexto

Em março de 2020, a empresa decidiu enviar os lembretes por SMS (ADR-008), e Helena pediu que o sistema já ficasse preparado para o
WhatsApp: "um dia vai ter WhatsApp, deixa preparado" (`contexto/slack/arquitetura.md`, 2020-03-10). Até ali, o job
`EnviarLembreteAgendamento` da fila (ADR-006) enviava o e-mail diretamente.

## Opções consideradas

1. **Job chama o provedor diretamente** (como o e-mail até então). Rejeitada por Rafael: "o job não chama o Twilio direto".
2. **Uma interface de canal, com uma implementação por provedor**: "cria uma interface `CanalLembrete` com `enviar($paciente, $mensagem)`,
   e o e-mail vira só uma implementação dela. o SMS é outra implementação. quando vier whatsapp é só mais uma" (Rafael).

Sobre quem escolhe o canal, Juliana perguntou se seria a clínica nas configurações; ficou "por enquanto simples: um canal pra todo mundo,
configurado no .env" (Rafael).

## Decisão

Opção 2. O job depende de `App\Lembretes\CanalLembrete`, e a implementação é resolvida pelo container do Laravel no
`AppServiceProvider`. O e-mail virou `EmailCanal` (`850b301`, 2020-03-10), e o SMS entrou como `SmsTwilio` (`8aad430`).
Um único canal vale para todas as clínicas, escolhido por configuração (`config/lembretes.php`; `ecca671`).

## Consequências

### Positivas

- Novos canais entram sem mexer no job: em 2020, um `LogCanal` para desenvolvimento (`8e6ba6a`); em 2023, o WhatsApp entrou "como mais uma
  implementação do `CanalLembrete`, com uma cadeia que tenta o whatsapp e cai pro sms. quase não mexemos no job" (Marcos, `contexto/slack/geral.md`,
  2023-09-12). Juliana: "a interface de 2020 se pagou" (ver ADR-015).

### Negativas

- A escolha "um canal pra todo mundo, configurado no .env" deixa de fora a preferência por clínica, que Juliana levantou na discussão.
  No HEAD, a ordem dos canais continua global (`config/lembretes.php`, chave `canais`).
- A interface precisou crescer: em 2023 ganhou `aceita()` para o opt-in do WhatsApp (`16d93d2`). `Needs Input`: as fontes não dizem se isso
  afetou outros pontos.

## Evidências

- Commits:
  - `850b301` (2020-03-10): "interface de canal pros lembretes" (cria `app/Lembretes/CanalLembrete.php` e `app/Lembretes/Canais/EmailCanal.php`).
  - `8aad430` (2020-03-12): "canal de sms (twilio)".
  - `8e6ba6a` (2020-07-08): "canal log pros lembretes em dev".
  - `16d93d2` (2023-09-12): "feat: whatsapp como canal principal com fallback para sms" (amplia a interface).
- Arquivos: `app/Lembretes/CanalLembrete.php`, `app/Jobs/EnviarLembreteAgendamento.php`, `app/Providers/AppServiceProvider.php`,
  `app/Lembretes/Canais/LogCanal.php`, `config/lembretes.php`.
- Rastros: `contexto/slack/arquitetura.md` (2020-03-10, decisão); `contexto/slack/geral.md` (2023-09-12, "a interface de 2020 se pagou").
