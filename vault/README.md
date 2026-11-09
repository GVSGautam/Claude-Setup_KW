# Knowledge Base

An Obsidian vault as the agent's long-term memory. Hermes memory is capped and injected into every
turn; this is where everything else lives.

Build it with `VAULT_ROOT=~/"My Data Vault" python3 scripts/skeleton.py`.

---

## Why this shape

Three principles, each learned by getting it wrong:

1. **Numbered folders sort themselves.** `00 Inbox` → `99 Templates` in workflow order, so the
   folder list *is* the process. No naming debates.
2. **Distilled, never raw.** Parse and redact outside the vault; write only the result. A raw dump
   in a synced folder is a leak waiting for an audience.
3. **The agent reads `CLAUDE.md` first.** The vault is self-describing — conventions live inside
   it, not in your head.

## Folders

| Folder | Holds | Lifecycle |
|---|---|---|
| `00 Inbox` | Quick captures | **Emptied weekly** — a permanent inbox is a junk drawer |
| `01 Journal` | Daily notes | Append-only |
| `02 Projects` | One folder per project, each with a README | Long-lived |
| `03 Sessions` | Session notes under the owning project | Append-only |
| `04 Skills` | Mirror of live skills | Synced on change |
| `05 Playbooks` | Repeatable procedures | Edited in place |
| `06 Artifacts` | Finished outputs | Dated |
| `07 Setup` | Machine/tooling notes | Edited in place |
| `08 Transcripts` | Cleaned conversation transcripts | Append-only |
| `99 Templates` | Note templates | Stable |

## The journalling process

The thing that makes the vault worth having. Without it you get a folder of stale notes.

**The standing rule:** durable context goes into the vault, *not just the chat*. A finding that
exists only in a conversation is lost the moment the session closes.

### Per session

1. A session note in `03 Sessions/`, filed under the **owning project**, from `Session.md`.
2. **Always capture these four**, because they are the ones that get lost:
   - which data sources to use **and their traps**
   - the root-cause methodology — the path, not just the answer
   - confounds found
   - **what could NOT be measured** ← most valuable, most often dropped
3. If a finding changes or overturns something, update that project's README
   **"Current state"** in the same sitting. A stale README is worse than none.

### Per day

`01 Journal/YYYY-MM-DD.md`, one block per session:

```markdown
## HH:MM <session or topic>
- **Goal:**
- **Did:**
- **Decided:**
- **Next:**
- Links: [[ ]]
```

**Decided** is the field that earns its keep — six months on, *what you chose and why* is the only
part you can't reconstruct.

### Per week

Empty `00 Inbox`. File or delete — nothing stays. See the `weekly-review-planning` skill.

### Routing rule

| Learned | Goes to |
|---|---|
| A reusable procedure | A **skill** (live copy runs; `04 Skills/` holds the mirror) |
| A project finding | Session note + project README |
| A fact true in every session | Hermes memory — **sparingly**, it is hard-capped |
| Anything else | Journal |

> Skills get updated **in the same change** as their mirror, or the two drift and you stop trusting
> either.

## Scripts

| Script | Does | Run it |
|---|---|---|
| `skeleton.py` | Creates the whole structure | Once, on a new machine |
| `sweep.py` | **18 secret/PII detectors**, exits non-zero on a hit | After every bulk write; as a pre-commit hook |
| `extract.py` | Pulls structured content out of documents | As needed |
| `transcript.py` | Cleans a conversation into `08 Transcripts/` | After a session worth keeping |
| `inventory.py` | Lists what's in the vault | When it feels messy |

All read `VAULT_ROOT` from the environment, defaulting to `~/Data Vault`.

```sh
export VAULT_ROOT=~/"My Data Vault"
export ALLOW_EMAILS=you@personal.com      # your own address, so sweep ignores it
python3 scripts/sweep.py                   # expect: 0 hits
```

### The redaction gate

`sweep.py` catches API keys (Anthropic/OpenAI/Google/AWS/GitHub/Slack/Databricks), private key
blocks, JWTs, connection strings, webhooks, and India-specific PII (PAN, IFSC, Aadhaar/card
digits, phone numbers). It skips obvious placeholders so it stays quiet enough to actually use.

Use it as a hook:

```sh
printf '#!/bin/sh\npython3 scripts/sweep.py . || exit 1\n' > .git/hooks/pre-commit
chmod +x .git/hooks/pre-commit
```

## Templates

`CLAUDE.md` · `Daily.md` · `Session.md` · `Project.md` · `Playbook.md` · `README.md`

`skeleton.py` installs these into `99 Templates/`. Obsidian's Templates plugin is pointed there by
`obsidian/templates.json`.

## Obsidian config

Copy `obsidian/*.json` into `$VAULT_ROOT/.obsidian/` and restart.

| File | Sets |
|---|---|
| `core-plugins.json` | Which plugins are on |
| `daily-notes.json` | Journal folder + daily template |
| `templates.json` | Template folder |
| `app.json` · `appearance.json` · `graph.json` | Editor, theme, graph view |

Core plugins only — no community plugins, so there's nothing to break on upgrade and nothing
third-party reading the vault.

## Fill in the placeholders

`skeleton.py` writes `{{YOUR_NAME}}`, `{{COMPANY}}`, `{{ROLE}}`, `{{VAULT_NAME}}`, `{{email}}`
into the generated `CLAUDE.md`.

```sh
grep -rn "{{" "$VAULT_ROOT"
```

The **`## Who`** block is the single highest-leverage text in the vault — every session reads it
before acting. Fill it properly on day one.
