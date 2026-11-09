# Rebuild

Restoring this stack on a new machine. Roughly an afternoon end to end; the first three steps
take about an hour and give you most of the value.

Work top to bottom — later steps assume earlier ones.

---

## 0 · Before anything — accounts

**Do this first. It is the only step with a deadline, and it must happen before you lose access to
your old work email.**

- [ ] Claude / Anthropic subscription is on a **personal** email, with personal billing
- [ ] Google account behind any Gemini / AI Studio key is personal
- [ ] `gh auth status` shows a personal account, not a work SSO session
- [ ] 2FA recovery codes for all of the above are in a password manager you own

Detail: [`hermes/credentials-and-env.md`](hermes/credentials-and-env.md).

> A perfectly restored config that cannot authenticate is a dead setup.

---

## 1 · Machine basics

```sh
git clone https://github.com/<you>/<this-repo>.git ~/ai-stack
cd ~/ai-stack
```

Install the toolchain — see [`dependencies.md`](dependencies.md) for what each one is for:

```sh
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
curl -LsSf https://astral.sh/uv/install.sh | sh
brew install pandoc poppler libreoffice ffmpeg jq gh
pip3 install markitdown openpyxl
```

Add to `~/.zshrc`, then open a new shell:

```sh
eval "$(/opt/homebrew/bin/brew shellenv)"
case ":$PATH:" in *":$HOME/.local/bin:"*) ;; *) export PATH="$HOME/.local/bin:$PATH" ;; esac
```

Verify with the loop in `dependencies.md`. Everything should say `ok`.

---

## 2 · Hermes

```sh
hermes auth add anthropic --type oauth
hermes doctor
```

**Fix the model routing immediately** — a fresh install runs everything on your main model.
Paste the block from [`hermes/model-routing.md`](hermes/model-routing.md), then confirm:

```sh
hermes config get auxiliary    # should show haiku/sonnet, never "auto"
```

Personality and memory:

```sh
cp hermes/SOUL.md ~/.hermes/SOUL.md
cp hermes/memories/MEMORY.md ~/.hermes/memories/MEMORY.md
cp hermes/memories/USER.md   ~/.hermes/memories/USER.md
```

> **Edit both memory files before your first session.** They contain `${VAULT_ROOT}` placeholders
> and references to a previous role. Memory is injected into *every* turn — stale facts there
> mislead every session you run.

Skills:

```sh
mkdir -p ~/.hermes/skills/productivity ~/.hermes/skills/research \
         ~/.hermes/skills/software-development ~/.hermes/skills/note-taking ~/.hermes/skills/devops
cp -R skills/portable/*/* ~/.hermes/skills/   # preserves the category layout
cp -R skills/generic/*  ~/.hermes/skills/productivity/
```

Check they loaded: `hermes` then `/skills`.

---

## 3 · Claude Code

```sh
sh claude-code/install-plugins.sh
cp claude-code/settings.json ~/.claude/settings.json
```

Permissions — **read this file before copying it.** Every line is a standing grant:

```sh
cp claude-code/settings.local.generic.json ~/.claude/settings.local.json
```

For any project you want the mature setup in:

```sh
mkdir -p <project>/.claude
cp -R claude-code/travel-planner-setup/agents   <project>/.claude/
cp -R claude-code/travel-planner-setup/commands <project>/.claude/
```

Then adapt `commands/session-start.md` to point at that project's own files.
Why this setup works: [`claude-code/README.md`](claude-code/README.md).

---

## 4 · Knowledge base

```sh
export VAULT_ROOT=~/"<Your> Data Vault"
python3 vault/scripts/skeleton.py
```

That creates the ten folders, READMEs, `CLAUDE.md` and templates.

Now **fill in the template variables** — `skeleton.py` writes `{{YOUR_NAME}}`, `{{COMPANY}}`,
`{{ROLE}}`, `{{email}}` placeholders into the generated `CLAUDE.md`:

```sh
grep -rn "{{" "$VAULT_ROOT"      # find every placeholder
```

The `## Who` block is the highest-leverage text in the whole vault — every session reads it before
doing anything. Fill it properly on day one.

Obsidian: open the folder as a vault, then copy the configs:

```sh
cp vault/obsidian/*.json "$VAULT_ROOT/.obsidian/"
```

Restart Obsidian. Daily notes and templates will be wired up.

Verify the redaction gate works:

```sh
ALLOW_EMAILS=you@personal.com python3 vault/scripts/sweep.py "$VAULT_ROOT"
# expect: scanned N files, 0 hits
```

**Run that after every bulk write.** It exits non-zero on a hit, so it also works as a pre-commit
hook.

---

## 5 · Profiles (optional)

Only if you want isolated personas. See [`hermes/profiles/README.md`](hermes/profiles/README.md).

```sh
hermes profile create <name>
cp hermes/profiles/<name>/SOUL.md ~/.hermes/profiles/<name>/SOUL.md
sh hermes/bin/_make-profile-wrappers.sh <name>
```

Resolve the `${VAULT_ROOT}` placeholders inside each `SOUL.md` first, or the agent will look for
files that don't exist.

---

## 6 · claude.ai account

Browser work, nothing scriptable. Follow
[`claude-ai-account/account-surface.md`](claude-ai-account/account-surface.md) — it lists what was
enabled, what reinstates automatically, and the order to rebuild connectors in.

Start the **warehouse connector** request on day one; it is reliably the slowest to get approved.

---

## 7 · Confirm it works

- [ ] `hermes doctor` is clean
- [ ] `hermes config get auxiliary` shows no `auto`
- [ ] A Hermes session lists your skills under `/skills`
- [ ] Claude Code shows 11 plugins under `/plugin`
- [ ] `sweep.py` on the new vault prints `0 hits`
- [ ] A trivial `delegate_task` runs on the cheap model, not the expensive one

---

## 8 · Then read the lessons

[`00-decisions/lessons.md`](00-decisions/lessons.md). It is short, and it is the only part of this
repo you cannot reconstruct by reinstalling something.

Two that apply immediately at a new company:

- **Do not route personal content through an employer-administered workspace.** Pick a personal
  channel for agent delivery on day one, before habits form.
- **Memory is facts, not instructions.** `I prefer X`, never `Always do X`.
