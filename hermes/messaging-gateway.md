# Messaging gateway — phone access

Getting agent output onto your phone, and being able to talk to the agent from it. This is the
piece that makes an unattended agent useful rather than merely running.

## Setup

```sh
hermes gateway setup      # does the whole job
hermes gateway status     # verify — do not skip
```

`gateway setup` stores the bot token, captures the allowed user id and home channel on first
contact, installs the auto-start service, and starts it. **It does more than the docs imply** —
don't assume you still have to lock the bot down by hand. But do verify, and specifically check
that the allowed-users variable is non-empty: an empty allow-list is an open bot.

| | |
|---|---|
| Service | auto-starts at login (`launchd` on macOS) |
| Access | locked to one user id; `gateway.allow_all_users: false` |
| Env vars (names only) | `TELEGRAM_BOT_TOKEN`, `TELEGRAM_ALLOWED_USERS`, `TELEGRAM_HOME_CHANNEL` |

## Pushing output to the phone

No agent loop, no model call, and it works whether or not the gateway is running:

```sh
hermes send -t telegram "text"
hermes send -t telegram -f notes.md
hermes send -t telegram "MEDIA:/path/to/file.pdf"
hermes send -t telegram -s "Subject line" "body"
```

Scheduled jobs run **inside** the gateway, so unattended deliveries work without a session open.

## Why Telegram

- **WhatsApp was rejected.** The web bridge links your personal account by QR and breaks whenever
  upstream changes. The Business Cloud API needs a Meta app, a dedicated number, and has a
  24-hour window rule that fights directly with push notifications.
- **Slack was rejected** wherever the only available workspace is the employer's — it is
  administered and exportable by them, and personal content must not route through it. A free
  personal workspace is fine. See [`../00-decisions/lessons.md`](../00-decisions/lessons.md).

## Limits

**The gateway runs on your laptop.** Lid shut means the bot is offline; messages queue on the
provider's side and arrive on wake. Always-on means hosting the agent on a cloud box — a real
decision with a real cost, not an oversight.

## Recognised auxiliary task keys

Routing only applies to keys the build actually reads. These are recognised:

`vision` · `compression` · `title_generation` · `background_review` · `tts_audio_tags` ·
`curator` · `moa_reference` · `approval` · `mcp` · `skills_hub` · `memory_query_rewrite` ·
`goal_judge` · `triage_specifier` · `kanban_decomposer` · `profile_describer` · `monitor`

**`auxiliary.session_search` and `auxiliary.web_extract` appear in the example config but are not
wired in.** `hermes config set` accepts them with a warning and nothing ever reads them. Setting
them looks like routing and is not — verify against this list, not against the example config.

Any recognised key you leave unset falls through to the default model. Count the gap deliberately:
compare this list against your `auxiliary:` block, because the expensive failure is silent.
