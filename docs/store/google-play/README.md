# Google Play — capturas de tela da ficha

Capturas usadas na ficha do Sufficit Phone no Google Play Console (celular, 1080x1920).
O número pessoal do histórico está borrado.

| Arquivo | Tela |
|---|---|
| `screenshots/a1_historico.png` | Histórico de chamadas |
| `screenshots/a2_discador.png` | Discador |
| `screenshots/a3_chamada.png` | Chamada |
| `screenshots/a4_chamada_em_andamento.png` | Chamada em andamento |

## Reviewer login

Play Console → App content → **Login details** (formerly App access), entry
"Reviewer test account":

- user: `hugodeco+play-review-sufficit-phone@sufficit.com.br` (Identity user `a6b685c2…`,
  before 2026-12-10 `revisor.google@sufficit.com.br`); it holds the telephony entitlements
  the review needs;
- password: Identity Vault, context `global`, `google-play/sufficit-phone/reviewer-password`.
  The entry with the same name in the owner's personal context is stale since 2026-12-10.

The console password and the account must change together: there is no API for this form.
A stale password locks the account and the owner gets the Identity "Security notice" email
for this address. Diagnosis and rotation:
`sufficit-identity/docs/runbooks/RUNBOOK-LOCKOUT-NOTICE.md`.
