---
name: data-export-and-portability
description: "Export portable config; de-identify before transition."
version: 1.0.0
author: Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  tags: [export, migration, security, pii-scanning, confidentiality, knowledge-base, config, hand-off, deidentification]
---

# Data Export and Portability

Use when migrating personal/portable assets between environments (job change, workspace swap, handing off to a future self) and you need to extract, sanitize, and re-identify them safely. This covers Hermes profiles, Claude Code settings, knowledge bases, journalling systems, and other non-proprietary config.

## Scope

- **Portable**: Your tools, methods, workflows, memories, agent setups, and personal knowledge bases that don't embed company data or credentials.
- **Not portable**: Company-owned code, analysis, data, credentials, customer lists, financial records, or anything marked confidential in your employment docs.
- **The split you make is your responsibility.** This skill provides the security checks; you decide what to export. When in doubt, leave it behind and rebuild it at the new place from your method notes.

## Process

### 1. Inventory & Consent

Before touching anything, map what exists and decide what goes. Use `terminal` + `find` / `ls` to survey live state.

**Checklist:**
- Config files (`.hermes/config.yaml`, `.claude/settings.json`, etc.)
- Profile directories (isolated instances of the same tool)
- Knowledge bases (Obsidian vaults, note systems)
- Scripts and templates (anything in `scripts/`, `templates/`)
- Memories and lessons (skill files, decision logs)
- External tool connections (OAuth, API keys, webhook tokens)

Write down: what you're taking, why, and which parts require de-identification. **Do not proceed until you've decided.**

### 2. Create a Staging Area

Use a git repo (private, local-only, or new GitHub private repo) as the staging ground. This lets you:
- See exactly what you're committing before pushing
- `git diff` before/after sanitization
- Use `.gitignore` to prevent secrets from ever being staged
- Checkpoint progress and rewind if needed

```bash
# New private repo
mkdir ~/stage-export && cd ~/stage-export
git init
echo '# AI Stack Portable Export' > README.md
git add README.md && git commit -m 'init'
```

If using GitHub:
```bash
git remote add origin https://github.com/YOU/setup-export
git branch -M main
git push -u origin main
```

### 3. Copy Selective Files

Never `cp -r` into staging. Instead:
- Read each file with `read_file`
- Review its contents for company/personal identifiers
- `write_file` a sanitized version into staging
- Or use `git add <file>` if already in the right place

Example: copying Hermes config
```bash
# Stage a selective copy
grep -v 'workspace_url\|company_' ~/.hermes/config.yaml > ~/stage-export/config.base.yaml
```

Example: Obsidian vault structure without vault contents
```bash
# Copy folder structure, skip data files
rsync -av --exclude='*.md' --exclude='.obsidian/plugins' \
  ~/MyVault/templates ~/stage-export/vault/
```

### 4. De-Identify: Template Replacement

Replace company/personal identifiers with template placeholders. The goal: a future agent or person can fill in blanks without understanding your history.

**Strategy:**
- Hardcoded paths: replace `$HOME/<you>/<Your> Data Vault` with `${VAULT_ROOT}`
- Company names: replace the literal employer name (e.g. `OldCo`) with `{{COMPANY}}`
- Personal names: replace your first name with `{{YOUR_NAME}}`
- Email addresses: replace `{{YOUR_EMAIL}}` with `{{WORK_EMAIL}}`
- API endpoints: replace `https://databricks.oldco.example` with `https://{{DATABRICKS_WORKSPACE}}`
- Vault sections: replace `[[02 Projects/<ProjectName>/README]]` with `[[02 Projects/{{PROJECT}}/README]]`
- Numbers (grant amounts, card numbers, ID): replace with `[REDACTED: 123x values]` or a template like `{{GRANT_AMOUNT}}`

Use `sed` or `patch` tool to apply these systematically. Test on a copy first.

```bash
# Global replace with sed (verify first with grep)
grep -n 'OldCo' ~/stage-export/skills/*.md
sed -i '' 's/OldCo/{{COMPANY}}/g' ~/stage-export/skills/*.md
sed -i '' 's|~/Old Company Data Vault|${VAULT_ROOT}|g' ~/stage-export/scripts/*.py
```

### 5. Security Scan: PII and Secrets

**Before committing anything**, run a comprehensive scan for:
- API keys and tokens (Slack, GitHub, Databricks, OpenAI, etc.)
- Private keys and JWT tokens
- Email addresses (except your personal domain)
- Phone numbers (Indian or otherwise)
- Card numbers, Aadhaar, PAN
- Connection strings and passwords
- Company names and code names

**Use a scanner script** — create one or reuse an existing tool. The scanner should:
- Detect 15+ secret patterns (API keys, JWTs, connection strings)
- Detect 8+ PII patterns (phone, card, PAN, Aadhaar, email)
- Whitelist safe patterns (example.com, documentation placeholders, SSH hosts like `git@github.com`)
- Skip files (.json colours, graphs) where large integers are harmless
- Return non-zero exit code for CI/pre-commit gates

Run it as a gate:
```bash
python3 ~/stage-export/scripts/sweep.py ~/stage-export
# Should print: "scanned N files, 0 hits"
# Exit code 0 means safe.
```

**If hits are found:**
1. Decide: is this a real secret or a false positive?
   - Real: remove it or replace with a template/redaction
   - False positive (example.com, SSH host, colour code): add to the scanner's whitelists
2. Fix the source
3. Re-run until 0 hits

### 6. Delegate Re-Identification (Large Bulk)

If you have dozens of files to de-identify (e.g., 13 skills + 6 templates), dispatch parallel agents using `delegate_task`. Each agent handles one domain (skills, scripts, templates, profiles) with strict redaction rules.

**Per-agent constraint:**
- Replace company names (explicit, no variations)
- Replace personal identifiers (your name, your email, your role title)
- Replace hardcoded paths → env vars
- KEEP: the method and process (the valuable part)
- Do not remove content, only replace identifiers
- Do not add new docstrings explaining what changed

**Example delegation:**
```python
delegate_task(tasks=[
  {
    "goal": "De-identify 6 Hermes skills: Replace OldCo→{{COMPANY}}, first-name→{{YOUR_NAME}}, company email→{{WORK_EMAIL}}, hardcoded paths→env vars. KEEP methods and process. Output: skill_manage patches.",
    "context": "Skills are in ~/stage-export/skills/portable/. Company: OldCo, person: {{YOUR_NAME}}, email domain: oldco.example, vault path: ~/Old Company Data Vault. Work in-place."
  }
])
```

Check results: `git diff --stat` shows what changed; review diffs before committing.

**If agents were interrupted mid-write:**
Call `terminal(command="cd ~/stage-export && git status")` immediately to see which files landed. Use `git diff` to spot partial writes. Re-dispatch missing pieces to a new agent with the subset of files it needs to handle. Never assume the full batch completed just because the delegation returned.

### 7. Verify & Commit

```bash
cd ~/stage-export
git status  # Review all changes
git diff HEAD  # Line-by-line review

# Scan one final time before push
python3 scripts/sweep.py .

# Checkpoint
git add -A
git commit -m 'portable AI stack export — sanitized, templated, 0 PII hits'

# Push (if remote exists)
git push -u origin main
```

### 8. On Arrival at New Environment

Use a `REBUILD.md` to restore and customize. The process:
1. Clone the staging repo
2. Read `README.md` to understand what's included
3. Follow `REBUILD.md` step-by-step
4. Fill in template variables (company name, paths, email, etc.)
5. Test each component (Hermes setup → profiles → skills → knowledge base)
6. Commit your customizations to your new company's private repo

## Pitfalls

**Hardcoded paths in scripts/config** — Python and shell scripts often embed `~/.hermes` or `/home/user/vault` as literals. Replace ALL with env vars (`$HERMES_HOME`, `${VAULT_ROOT}`) before exporting. Future-you on a different machine will thank you. Check shebang + import statements; they often hide paths.

**Forgetting the .gitignore** — Add it to staging BEFORE copying secrets: never let `.env`, `*.key`, `auth.json`, or credential files touch git, even to remove them later. A secret that was ever committed is compromised — git history is forever. Use pre-commit hooks or the sweep script to gate commits.

**False negatives in PII scanning** — Regex patterns catch common case but miss typos, non-standard formats, and encoded values. After running the scanner, manually `search_files(pattern=..., target='content')` for company domain names in URLs, your full/first/last name (especially comments), project code names, internal acronyms, real phone numbers in transcripts, and customer/partner names in examples. Do not rely on character-counting; post-scan review is the gate.

**Scanning the wrong directory** — Always specify the scanning root explicitly. If you run `search_files` on `~`, it will scan your entire home and may take minutes or get bounds-limited. Run it on the staging area: `search_files(path=~/stage-export, pattern=..., target='content')`. The sweep script should be invoked via `terminal` with the staging path as argument: `terminal(command="python3 ~/stage-export/vault/scripts/sweep.py ~/stage-export")`.

**Mixing company and personal credentials in one .env file** — If you're keeping ANY secrets in the staging repo (not recommended), separate them: `example.env` (template with blanks) vs `.env.local` (in .gitignore, your real secrets). Never commit `.env.local`.

**Forgetting to test templates after de-identification** — After replacing `${VAULT_ROOT}`, actually run the scripts with the env var set to verify they still work. `VAULT_ROOT=/tmp/test python3 script.py` should not crash. Broken templates are useless on day one.

**Delegation interrupted mid-write** — Check `git status` immediately after a `delegate_task` returns; not all agents finished if you see fewer files modified than expected. Use `git diff` to spot what landed, and re-dispatch missing pieces to a new agent. Never assume the full batch completed.

## References

- `references/pii-scanner.py` — Production scanner with regex patterns, whitelisting, and CI exit codes
- `references/template-variables.md` — Standard template variables and where they appear
- `references/rebuild.md` — Restore and customize portable exports at a new site
