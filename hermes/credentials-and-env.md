# Credentials and Environment

**Names only. No values have ever been written to this repo, and none should be.**

Live secrets stay in `~/.hermes/.env` and `~/.hermes/auth.json` on the machine. Neither is here.

## How to add credentials

```bash
hermes auth add <provider> --type api-key    # prompts hidden, stores in the credential store
hermes auth add anthropic --type oauth       # browser flow
hermes auth list                             # names and types, never values
```

**Never `hermes config set` a credential.** Settings go in `config.yaml`; secrets go in `.env` or
the credential store. Mixing them puts a key in a file you will one day paste into a chat.

## Providers that were configured

| Provider | Type | Used for |
|---|---|---|
| `anthropic` | OAuth | Everything — main thread, subagents, auxiliary |
| `copilot` | gh CLI token | Available, unused |
| `gemini` | API key, free tier | Deliberate public-information queries only |

See the provider warning in [`model-routing.md`](model-routing.md) before wiring a free tier into
anything automatic.

## Environment variable names in use

Gateway / messaging:

| Variable | What it is |
|---|---|
| `TELEGRAM_BOT_TOKEN` | Bot token from BotFather |
| `TELEGRAM_ALLOWED_USERS` | Comma-separated Telegram user ids permitted to talk to the bot |
| `TELEGRAM_HOME_CHANNEL` | Default delivery target |

Provider keys Hermes recognises (set only the ones you use):
`ANTHROPIC_API_KEY` · `OPENROUTER_API_KEY` · `NOUS_API_KEY` · `GITHUB_TOKEN` ·
`GOOGLE_API_KEY` / `GEMINI_API_KEY` · `GLM_API_KEY` · `KIMI_API_KEY` · `MINIMAX_API_KEY` ·
`HF_TOKEN` · `NVIDIA_API_KEY` · `DEEPINFRA_API_KEY` · `AI_GATEWAY_API_KEY`

## Account model — employer Anthropic, personal everything else

Hermes authenticates to Anthropic by **OAuth against a specific account**, and `auth.json` stores
only tokens — no email, no account identifier. Nothing on the machine tells you whose account it
is. Check at claude.ai → Settings → Account if you ever need to confirm.

**Standing decision:** Anthropic runs on the **employer-provided** Claude account. Accepted
consequences, restated so future-you doesn't mistake this for an oversight:

- Hermes stops working the moment that account is deprovisioned. Expect it to keep refreshing
  right up until it abruptly doesn't.
- No Anthropic access during the gap between jobs.
- Personal content (vault, journal, career notes) transits employer-administered infrastructure.
  This knowingly contradicts the "don't route personal content through an employer workspace" rule
  in [`../00-decisions/lessons.md`](../00-decisions/lessons.md). It is a cost/convenience call, not
  an accident.

**Revisit when:** you need continuity across a transition, the personal material gets sensitive, or
the employer runs strict DLP. The fix is one command — `hermes auth add anthropic --type oauth`
against a personal account — and nothing else in this repo changes.

### Running both at once

Hermes keeps a credential pool, so work and personal credentials can coexist:

```bash
hermes auth add anthropic --type oauth          # employer account
hermes auth add anthropic --type api-key        # personal, pay-as-you-go
hermes auth list                                # priority decides the default
```

Useful if you want work sessions on the company account and personal ones on your own.

### What must stay personal regardless

| Account | Why |
|---|---|
| **GitHub** | This repo lives there. A work SSO session is revoked on exit — verify with `gh auth status` |
| **Google / Gemini** | Survives transitions; your only non-Anthropic fallback |
| **Password manager** | 2FA recovery codes for the above. Never a company tool |

### Leaving checklist

- [ ] This repo pushed and current — it is the continuity mechanism, not the account
- [ ] `gh auth status` shows a personal account
- [ ] Gemini key under a personal Google account
- [ ] 2FA recovery codes in a password manager you own
- [ ] **Do not bulk-export work chats or Projects.** Content in a company-administered account is
      company property. Your own skills are already in this repo, de-identified. Nothing else there
      was ever yours.
