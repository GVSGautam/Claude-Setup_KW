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

## ⚠️ Account portability — check this before your last day

Hermes authenticates to Anthropic by **OAuth against a specific account**. Restoring this repo onto
a new machine gives you a runtime that cannot log in if that account is gone.

Audit, in this order:

1. **Which email is the Anthropic / Claude subscription on?** If it is a work address or the
   billing sits on a company card, you lose the login — not just the config. Migrate to a personal
   account *before* you lose mailbox access.
2. **Same question for the Google account** behind any AI Studio / Gemini key.
3. **GitHub** — confirm `gh auth status` shows a personal account, not a work SSO session that gets
   revoked on offboarding.
4. **Anything tied to an employer SSO** (Atlassian, Figma, Drive, Slack) is gone on day one by
   design. Don't plan around it.
5. **2FA recovery codes** for the personal accounts — move them to a password manager you own.

A config bundle that restores perfectly into a runtime with no valid credentials is still a dead
setup. This is the highest-risk item in the whole migration and the only one with a deadline.
