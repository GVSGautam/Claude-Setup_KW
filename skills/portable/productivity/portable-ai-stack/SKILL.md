---
name: portable-ai-stack
description: Export and restore personal AI setup for job transitions.
version: 0.1.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [export, migration, setup, hermes, claude-code, knowledge-base, portability]
    related_skills: [data-export-and-portability, obsidian, hermes-agent]
---

# Portable AI Stack

Use when changing jobs or workspaces to export, sanitize, and restore your personal agent setup—Hermes config, Claude Code settings, skills, knowledge base, journalling system, and decision logs. Everything except company data and credentials, so you land at a new place productive in an afternoon instead of rebuilding from scratch.

This skill is the workflow. Complement it with `data-export-and-portability` for the de-identification and security-scanning mechanics.

## When to Use

- Job transition: exporting from current employer, arriving at new one
- Workspace swap: moving between personal and work environments
- Machine setup: fresh device, new OS, or after a format
- Handing off to a future self: storing setup in a Git repo so a version of you six months from now gets the methods, not just the memory

## Prerequisites

- A private GitHub repo (or local-only git) as the export staging area
- `git` and a text editor (`write_file` preferred, but works without)
- Python 3.7+ for the secret/PII scanner
- The tools: `terminal`, `read_file`, `write_file`, `patch`, `search_files`, `delegate_task` (for bulk de-identification)

## What Gets Exported

| Asset | Included? | Why / notes |
|---|---|---|
| Hermes config | Yes | Routing table, personas, credential sourcing, memory templates |
| Claude Code plugins & settings | Yes | Permission patterns, command structure |
| Skills (yours) | Yes | De-identified; method preserved |
| Obsidian vault structure | Yes | Templates, folder scaffolding, Obsidian configs |
| Knowledge base *contents* | No | Durable: the structure + journalling method, not today's notes |
| API keys, credentials | No | Dangerous; always left behind |
| Company identifiers | No | Replaced with template placeholders |
| Customer/partner data | No | Not portable; rebuild from your method |
| Personal financial data | No | Comp negotiation templates are blank; you fill them |

## Process

### Phase 1: Account Audit (DEADLINE — Do This First)

**This is the only step with a deadline.** If your AI subscriptions are billed to the company or registered to a work email, you lose the accounts when you leave.

**Checklist:**

- [ ] Claude / Anthropic subscription on a **personal** email with **personal** payment method
- [ ] Google account for Gemini / AI Studio is personal, not work SSO
- [ ] GitHub account is personal (check `gh auth status` — shows a personal account, not work SSO)
- [ ] 2FA recovery codes stored in a password manager *you* own, not a company tool
- [ ] Any API keys (OpenAI, Anthropic, etc.) are under personal accounts

**If any credential is company-owned:** you must fix it before leaving, or the restored setup is dead on arrival (perfect config that cannot authenticate). Migrate subscriptions to personal accounts now, before you lose access to the company email.

### Phase 2: Machine Basics

```bash
# Create staging repo
mkdir ~/ai-stack && cd ~/ai-stack
git init
echo '# Portable AI Stack\n\nPersonal agent setup, stripped of company data.' > README.md
git add README.md && git commit -m 'init'

# Push to GitHub if using remote
git remote add origin https://github.com/<you>/<repo>.git
git branch -M main && git push -u origin main
```

Later, when you use this repo: clone, read the `README.md`, and follow `REBUILD.md` for step-by-step restoration.

### Phase 3: Inventory

Map what exists locally and what you're taking. Use `search_files(target='files')` to survey:

```bash
echo '=== Hermes ===' && ls ~/.hermes/
echo '=== Claude Code ===' && ls ~/.claude/ 2>/dev/null || echo 'not yet'
echo '=== Skills ===' && search_files(pattern='SKILL.md', target='files', path='~/.hermes/skills') | wc -l
echo '=== Vault ===' && ls ~/'*Data Vault' 2>/dev/null || echo 'not yet'
```

Write down: what's yours (methods, personal preferences, decision logs), what's company-owned (analysis, schemas, credentials), and what's unclear.

### Phase 4: Export & Sanitize

Use `data-export-and-portability` for the mechanics. Summary:

1. **Selective copy:** never `cp -r` into staging. Use `read_file` → review → `write_file` or `git add` concrete files.
2. **Template replacement:** hardcoded paths → `${VAULT_ROOT}` or `${HERMES_HOME}`, company name → `{{COMPANY}}`, personal name → `{{YOUR_NAME}}`.
3. **Security scan:** run `sweep.py` (or equivalent) and fix until `0 hits`.
4. **Commit + push:** `git add -A && git commit -m '...' && git push`.

For **bulk re-identification** (13+ files), use `delegate_task` to dispatch agents in parallel:

```python
delegate_task(tasks=[
  {
    "goal": "De-identify 8 Hermes skills: Replace OldCo→{{COMPANY}}, first-name→{{YOUR_NAME}}, company email→{{WORK_EMAIL}}, hardcoded paths→env vars. KEEP methods and process. Output ready for git add.",
    "context": "Skills in ~/ai-stack/skills/portable/. Read EACH file, apply replacements in-place via write_file/patch. Do not add docs or change method."
  },
  {
    "goal": "De-identify Hermes config and profiles: Replace paths, emails, role references, company names. KEEP routing logic and model choices. Output ready for git add.",
    "context": "Config files in ~/ai-stack/hermes/. Target: sanitized config.yaml, each profile's SOUL.md, credentials-and-env.md."
  }
])
```

After delegation, check `git status` immediately; review `git diff` for completeness before committing.

### Phase 5: Documentation

Write or copy three docs into the staging repo:

1. **`REBUILD.md`** — step-by-step restore: install deps, set up Hermes, run setup scripts, fill placeholders. Include checkpoints ("hermes doctor should pass", "sweep.py should print 0 hits").
2. **`dependencies.md`** — all the CLIs and packages needed: `uv`, `pandoc`, `gh`, etc., with install commands and a verification loop.
3. **`README.md`** — overview: what's in here, why you built it, the three most valuable files (routing table, lessons, scanner), and the account audit warning.

These three docs should let another person (or future-you) restore this setup in an afternoon without asking questions.

### Phase 6: Verify & Push

```bash
cd ~/ai-stack

# Final scan
python3 vault/scripts/sweep.py . || echo 'Fix hits before proceeding'

# Git review
git status
git diff HEAD --stat

# Commit
git add -A
git commit -m 'complete portable stack: [describe what you included]’
git push -u origin main

# Verify both HEAD are in sync
echo "local:  $(git rev-parse HEAD)"
echo "remote: $(git ls-remote origin refs/heads/main | cut -f1)"
echo "files:  $(git ls-files | wc -l)"
```

### Phase 7: On Arrival at New Environment

1. `git clone https://github.com/<you>/<repo>.git ~/ai-stack`
2. Read `README.md` — understand what's included and the account audit requirement
3. Follow `REBUILD.md` step-by-step
4. Fill in template variables (`grep -rn '{{' ~/ai-stack`)
5. Test each component before committing your customizations

## Pitfalls

**Forgetting the account audit until after you lose access.** Move personal subscriptions to personal emails NOW, before you lose the work account. This is the only step with a hard deadline. Everything else you can reconstruct; accounts you cannot.

**Hardcoded paths in Python/shell scripts.** Always audit `scripts/` and `commands/` before exporting. Replace `$HOME/<you>/<Your> Data Vault` with `${VAULT_ROOT}`, `/home/username/.hermes` with `${HERMES_HOME}`. Future-you on a different machine will have a completely different path.

**`__pycache__` and `.pyc` files in the export.** These are binaries, they are machine-specific, and they bloat the repo. Add a `.gitignore` line: `__pycache__/` and `*.pyc` before any commit. Remove them with `git rm -r --cached` if they snuck in.

**False positives in the security scan lock you up.** Add common documentation patterns to the scanner's whitelist: `example.com`, `{{PLACEHOLDERS}}`, SSH hosts like `git@github.com`, colour codes in `.json`. The sweep should be quiet enough that you actually use it; over-alerting means you skip it.

**Delegation interrupted mid-write without you noticing.** After a `delegate_task` returns, **immediately** call `terminal(command="cd ~/ai-stack && git status")`. Check what actually landed. Use `git diff --name-only` to spot missing files. Re-dispatch the missing subset to a new agent. Never assume all files were processed just because the delegation returned.

**Forgetting to test templates after de-identification.** After replacing `${VAULT_ROOT}`, run one `vault/scripts/skeleton.py` with the env var set: `VAULT_ROOT=/tmp/test python3 vault/scripts/skeleton.py`. It should not crash. A broken template is useless on day one.

**Scanning only the staging repo but forgetting to scan your actual folders.** Before you finalize your export, also run the scan on `~/.hermes`, `~/.claude`, and your vault. Some things won't make it into staging — catch leaks before they go live.

## Verification

- [ ] Account audit complete; all subscriptions on personal emails
- [ ] Staging repo has a clean `git status` (all changes staged or committed)
- [ ] `sweep.py` prints `scanned N files, 0 hits` on the staging repo root
- [ ] `README.md`, `REBUILD.md`, `dependencies.md` are all present and readable
- [ ] `REBUILD.md` includes checkpoints (Hermes doctor, sweep.py verification, etc.)
- [ ] Every hardcoded path in scripts has been replaced with an env var
- [ ] Every company name, personal name, and email has been replaced with a template
- [ ] Git log shows exactly what went into the export: `git log --oneline | head -5`
- [ ] Remote HEAD matches local HEAD: `git rev-parse HEAD` == `git ls-remote origin | grep main`

## References

See `data-export-and-portability` for the de-identification and scanning mechanics.
