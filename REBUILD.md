# Rebuild

Setting this stack up from nothing on a new machine at a new company.

**Budget:** about an afternoon end to end. Steps 0–4 take roughly two hours and give you most of
the value. Steps 5–8 can wait for week one.

Work top to bottom — later steps assume earlier ones.

> Three things make this *your* setup rather than a generic install, and all three are easy to
> skip because nothing breaks without them: the **model routing** (step 3), the **memory layer**
> (step 5), and the **vault `## Who` block** (step 6). A stack missing these works perfectly and
> behaves like a stranger.

---

## Timeline for a company switch

Most of the pain in a transition is sequencing, not technical difficulty.

### Before your last day — do these while you still have access

- [ ] `cd ~/ai-stack && git status` is clean, and everything is pushed
- [ ] `gh auth status` shows a **personal** account, not a work SSO session
- [ ] 2FA recovery codes are in a password manager **you** own
- [ ] Anything you want to keep from the vault is de-identified and in this repo — the method,
      never the contents
- [ ] Run the sweep on the live folders, not just the repo: `~/.hermes`, `~/.claude`, the vault
- [ ] Note which claude.ai connectors you had, and which were company-owned — see
      [`claude-ai-account/account-surface.md`](claude-ai-account/account-surface.md)

### The gap between jobs

If Anthropic runs on the employer account (see below), **you have no agent access at all** between
deprovisioning and your new account being issued. That covers notice period, any leave, and the
first days of onboarding — realistically two to six weeks.

If that gap matters, add pay-as-you-go API credits on a personal account **before your last day**.
They cost nothing when idle, and nothing else in this repo changes — only the credential in step 3.

### Day one at the new company

Do these in this order; the first two have lead times measured in days, not minutes.

1. Request the **warehouse / BI connector** access. Reliably the slowest approval.
2. Get the employer Claude account provisioned.
3. Install the toolchain (step 1) while you wait on both.

### Week one

Vault, profiles, scheduled tasks, connectors. None of it blocks real work.

---

## 0 · The account decision

Nothing here restores without a working credential. Sort this first.

### The standing decision: Anthropic runs on the employer's account

**Current choice (revisit each transition):** Hermes authenticates against whatever Claude account
the employer provides, rather than a personal one.

What that buys: no personal spend, no second subscription to manage, and the account is already
provisioned on day one.

What it costs — know these, they are the reason to revisit:

1. **The stack dies at every transition.** OAuth is tied to that account. When it is
   deprovisioned, Hermes stops — main thread, subagents, every auxiliary task.
2. **There is a gap at both ends**, as above.
3. **Personal content flows through employer infrastructure.** Vault, journal, career notes and
   interview prep pass through a system the employer's IT administers and can export. This is a
   deliberate, accepted tradeoff — see the matching rule in
   [`00-decisions/lessons.md`](00-decisions/lessons.md), which it knowingly contradicts.

**Switch to a personal Anthropic account if any of these become true:** you want continuity across
the gap, you are putting genuinely sensitive personal material through it, or you are somewhere
with strict DLP.

### Accounts that must stay personal

These are what keep the stack recoverable regardless of the Anthropic decision.

- [ ] GitHub — this repo lives there
- [ ] Google account behind any Gemini / AI Studio key
- [ ] Password manager holding 2FA recovery codes

> The repo is the continuity mechanism. The account is rented; the method is yours.

Detail: [`hermes/credentials-and-env.md`](hermes/credentials-and-env.md).

---

## 1 · Machine basics

```sh
git clone https://github.com/<you>/<this-repo>.git ~/ai-stack
cd ~/ai-stack
```

> **One working copy, always.** Do not make a second clone elsewhere — Hermes writes to
> `~/ai-stack` autonomously and a second copy goes stale without warning. See
> [`00-decisions/2026-12-09-handoff.md`](00-decisions/2026-12-09-handoff.md).

Install the toolchain — see [`dependencies.md`](dependencies.md) for what each one is for:

```sh
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
curl -LsSf https://astral.sh/uv/install.sh | sh
brew install pandoc poppler libreoffice ffmpeg jq gh node
pip3 install markitdown openpyxl
```

Add to `~/.zshrc`, then open a new shell:

```sh
eval "$(/opt/homebrew/bin/brew shellenv)"
case ":$PATH:" in *":$HOME/.local/bin:"*) ;; *) export PATH="$HOME/.local/bin:$PATH" ;; esac
```

Verify with the loop in `dependencies.md`. Everything should say `ok`.

Then authenticate GitHub — **check the account, this is a known silent failure**:

```sh
gh auth login
gh auth status      # must show your PERSONAL account, not a work SSO session
```

---

## 2 · Claude Code

```sh
npm install -g @anthropic-ai/claude-code
claude --version
```

First run opens a browser to sign in:

```sh
claude
# then: /login
```

Plugins — eleven of them, user scope:

```sh
sh claude-code/install-plugins.sh
cp claude-code/settings.json ~/.claude/settings.json
```

Permissions — **read this file before copying it.** Every line is a standing grant, and two of
them (`brew install`, `pip install`) permit installing arbitrary packages:

```sh
less claude-code/settings.local.generic.json
cp   claude-code/settings.local.generic.json ~/.claude/settings.local.json
```

Confirm inside Claude Code with `/plugin` — expect 11.

---

## 3 · Hermes

```sh
curl -fsSL https://hermes-agent.nousresearch.com/install.sh | bash
```

That installs into `~/.hermes/hermes-agent` and puts a launcher at `~/.local/bin/hermes`.
Then run the wizard and authenticate:

```sh
hermes setup
hermes auth add anthropic --type oauth
hermes doctor
```

**Never `hermes config set` a credential.** Settings go in `config.yaml`; secrets go in the
credential store. Mixing them puts a key in a file you will one day paste into a chat.

### Fix the model routing immediately

A fresh install runs **everything** on your main model — every subagent, every background task.
This is the single most expensive mistake available to you.

Paste the block from [`hermes/model-routing.md`](hermes/model-routing.md), then confirm:

```sh
hermes config get auxiliary    # should show haiku/sonnet, never "auto"
```

### Personality and memory

```sh
cp hermes/SOUL.md             ~/.hermes/SOUL.md
cp hermes/memories/MEMORY.md  ~/.hermes/memories/MEMORY.md
cp hermes/memories/USER.md    ~/.hermes/memories/USER.md
```

> **Edit both memory files before your first session.** They contain `${VAULT_ROOT}` placeholders
> and references to a previous role. Memory is injected into *every* turn — stale facts there
> mislead every session you run.

### Skills

```sh
mkdir -p ~/.hermes/skills/{productivity,research,software-development,note-taking,devops,media}
cp -R skills/portable/*/* ~/.hermes/skills/      # preserves the category layout
cp -R skills/generic/*    ~/.hermes/skills/productivity/
```

Check they loaded: `hermes`, then `/skills`.

---

## 4 · Claude (claude.ai and the desktop app)

Browser and app work, nothing scriptable.

1. Sign in to claude.ai on the **employer account**, and install the desktop app.
2. Follow [`claude-ai-account/account-surface.md`](claude-ai-account/account-surface.md). It lists
   what was enabled, what reinstates automatically, and the order to rebuild connectors in.
3. **Anthropic-published skills reinstate themselves.** Only the skills *you* wrote need
   rebuilding — they are in `skills/` in this repo.
4. Connectors are **not portable and mostly company-owned.** Expect to re-request every one.

### MCP servers

The previous setup ran two, both employer infrastructure, configured in
`~/Library/Application Support/Claude/claude_desktop_config.json`:

| Server | What it was |
|---|---|
| `databricks` | SQL warehouse access |
| `mixpanel-user-events` | Product analytics |

Neither transfers. Request the new company's equivalents on day one — these are the long-lead
items. Server **names** are recorded here deliberately; no endpoints, no tokens, ever.

---

## 5 · The way you work — the memory layer

**Do not skip this one.** Everything above installs the machinery. This is the part that makes it
behave like your setup. There is no global `~/.claude/CLAUDE.md`; these files are the only place
the behaviour rules live.

```sh
ls ~/.claude/projects/           # find the slug — it is machine-derived, not guessable
DEST=~/.claude/projects/-Users-<you>
mkdir -p "$DEST/memory"
cp claude-code/memory/*.md "$DEST/memory/"
rm "$DEST/memory/README.md"
```

Full detail, including the `MEMORY.md` index: [`claude-code/memory/README.md`](claude-code/memory/README.md).

What you are restoring:

| File | What it changes about how Claude talks to you |
|---|---|
| `gautam-working-style.md` | Teach the machinery while building; **always recommend, never hand over a menu** |
| `explain-in-plain-language.md` | Define every term on first use; name which concepts matter |
| `mock-interview-style.md` | As case interviewer: answer only what is asked |
| `excel-deliverable-style.md` | Story-chapter sheets, one at a time, previewed before any write |
| `excel-chart-preservation.md` | Splice chart XML back on every openpyxl write |
| `video-rendering-setup.md` | Deliver prompt-ready specs, not renders |

**Rewrite these as the new role starts.** They are facts about how you work, and some of them —
the Excel conventions especially — were shaped by one employer's deliverables. Memory is facts,
not instructions: `I prefer X`, never `Always do X`.

### A project that uses the full setup

```sh
mkdir -p <project>/.claude
cp -R claude-code/travel-planner-setup/agents   <project>/.claude/
cp -R claude-code/travel-planner-setup/commands <project>/.claude/
cp    claude-code/travel-planner-setup/settings.json <project>/.claude/
cp    claude-code/travel-planner-setup/CLAUDE.md     <project>/CLAUDE.md
```

`CLAUDE.md` goes in the **project root**, not `.claude/` — it is the 22-rule operating manual the
`auditor` agent audits against, and the agent is meaningless without it. Then adapt
`commands/session-start.md` to point at that project's own files.

Of those 22 rules, 8 are enforced by tests and 14 are judgement calls the agent reads. Keep the
split: don't write a rule you could test as prose, and don't pretend a judgement call is a test.

Why this setup works: [`claude-code/README.md`](claude-code/README.md).

---

## 6 · Knowledge base

```sh
export VAULT_ROOT=~/"<Your> Data Vault"
python3 vault/scripts/skeleton.py
```

That creates the ten folders, READMEs, `CLAUDE.md` and templates.

Now **fill in the template variables** — `skeleton.py` writes `{{YOUR_NAME}}`, `{{COMPANY}}`,
`{{ROLE}}`, `{{email}}` placeholders:

```sh
grep -rn "{{" "$VAULT_ROOT"      # find every placeholder
```

The `## Who` block is the highest-leverage text in the whole vault — every session reads it before
doing anything. Fill it properly on day one.

Obsidian: open the folder as a vault, then copy the configs and restart it:

```sh
cp vault/obsidian/*.json "$VAULT_ROOT/.obsidian/"
```

### Wire up the redaction gate

Keep `sweep.py` as a **symlink**, never a copy — a second copy drifts, and a stale scanner is how
you ship a secret:

```sh
ln -s ~/ai-stack/vault/scripts/sweep.py "$VAULT_ROOT/07 Setup/scripts/sweep.py"
cp     ~/ai-stack/vault/scripts/sweep.sh "$VAULT_ROOT/07 Setup/scripts/" 2>/dev/null
mkdir -p ~/.config/sweep && echo "you@personal.com" > ~/.config/sweep/allow-emails
chmod 600 ~/.config/sweep/allow-emails
```

The allow-list lives **outside** the vault on purpose, so the vault never stores the address it is
suppressing. Verify:

```sh
sh "$VAULT_ROOT/07 Setup/scripts/sweep.sh"     # expect: scanned N files, 0 hits
```

**Run that after every bulk write.** It exits non-zero on a hit, so it also works as a pre-commit
hook. If it ever reports `scanned 0 files`, the path is wrong — treat a zero-file scan as a
failure, never as a pass.

> **Scan every vault, not just the main one.** If you keep personal material in a second vault —
> and you should, so it never passes through employer-administered infrastructure — the gate only
> covers what you point it at. A clean scan of vault A tells you nothing about vault B.
> Keep one line per vault somewhere you will actually run it:
>
> ```sh
> for v in ~/"Work Data Vault" ~/"Personal Vault"; do
>   echo "== $v"; VAULT_ROOT="$v" sh ~/ai-stack/vault/scripts/sweep.sh
> done
> ```

---

## 7 · Scheduled tasks and profiles

Both optional. Neither blocks real work.

### Scheduled tasks

Each task is a `SKILL.md` under `~/Documents/Claude/Scheduled/<name>/`. **The scheduler supports
one fire time per task**, so an edition that runs twice a day is two separate tasks that must be
kept in sync by hand — put a sync note at the top of each file cross-referencing the other.

Stagger fire times off the hour (12:08, not 12:00): round times collide with every other cron on
the machine and with the source sites' own publishing schedules.

The method for a recurring news brief — source tiering, dedup across editions, chat-rendering
quirks — is in [`skills/generic/sector-news-brief/SKILL.md`](skills/generic/sector-news-brief/SKILL.md).
Instantiate it for the new sector rather than copying the old task files.

### Profiles

Only if you want isolated personas. See [`hermes/profiles/README.md`](hermes/profiles/README.md).

```sh
hermes profile create <name>
cp hermes/profiles/<name>/SOUL.md ~/.hermes/profiles/<name>/SOUL.md
sh hermes/bin/_make-profile-wrappers.sh <name>
```

Resolve the `${VAULT_ROOT}` placeholders inside each `SOUL.md` first, or the agent will look for
files that don't exist.

---

## 8 · Confirm it works

Machinery:

- [ ] `gh auth status` shows the personal account
- [ ] `claude --version` prints, and `/plugin` lists 11 plugins
- [ ] `hermes doctor` is clean
- [ ] `hermes config get auxiliary` shows no `auto`
- [ ] A Hermes session lists your skills under `/skills`
- [ ] A trivial `delegate_task` runs on the cheap model, not the expensive one

Behaviour — the part that is easy to declare done while it is still broken:

- [ ] `ls ~/.claude/projects/*/memory/` shows the six memory files
- [ ] Ask Claude Code a question with a real fork in it. **It should recommend one option, not
      list three.** If it hands you a menu, the memory layer did not load.
- [ ] `sweep.sh` on the new vault prints `0 hits` — and prints a non-zero **file** count

---

## 9 · Then read the lessons

[`00-decisions/lessons.md`](00-decisions/lessons.md). It is short, and it is the only part of this
repo you cannot reconstruct by reinstalling something.

Three that apply immediately at a new company:

- **Do not route personal content through an employer-administered workspace.** Pick a personal
  channel for agent delivery on day one, before habits form.
- **Memory is facts, not instructions.** `I prefer X`, never `Always do X`.
- **Never resolve a rejected push with `--force`.** This repo is the backup; a force-push destroys
  work that exists nowhere else.

---

## If something is wrong here

This runbook has now been executed end to end at least once — **record the date and what broke
when you run it**. Until then, treat every step as a hypothesis. The most likely failures are the
two that fail silently: routing left on `auto`, and the memory layer never copied.
