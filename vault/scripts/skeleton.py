import os
V=os.path.expanduser(os.environ.get('VAULT_ROOT', '~/Data Vault'))
def w(rel, body):
    p=os.path.join(V,rel); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p,'w').write(body.lstrip('\n'))

FOLDERS=['00 Inbox','01 Journal','02 Projects','03 Sessions','04 Skills','05 Playbooks',
         '06 Artifacts','07 Setup','08 Transcripts','99 Templates']
for f in FOLDERS: os.makedirs(os.path.join(V,f), exist_ok=True)

w('README.md', r"""
# {{VAULT_NAME}}

Knowledge base distilled from my Claude usage (Claude Code, Cowork/desktop, Claude Chat).
Two jobs: **(1)** keep historic context for me and for handover, **(2)** let a future Claude
session read this folder and start warm instead of cold.

## Map of content
| Folder | What's in it |
|---|---|
| [[00 Inbox/README\|00 Inbox]] | Quick captures. Processed weekly, then emptied. |
| [[01 Journal/README\|01 Journal]] | Daily notes `YYYY-MM-DD.md`. What I did, decided, linked. |
| [[02 Projects/README\|02 Projects]] | One folder per workstream: context, instructions, sessions. |
| [[03 Sessions/README\|03 Sessions]] | Session notes not tied to a project, by `YYYY-MM`. |
| [[04 Skills/README\|04 Skills]] | My Claude skills + what triggers them. |
| [[05 Playbooks/README\|05 Playbooks]] | Repeatable processes: queries, reports, pipelines. |
| [[06 Artifacts/README\|06 Artifacts]] | Published artifacts: link, purpose, source session. |
| [[07 Setup/README\|07 Setup]] | Plugins, MCP connectors, settings, repos map. |
| [[08 Transcripts/README\|08 Transcripts]] | Redacted transcripts, important sessions only. |
| [[99 Templates/README\|99 Templates]] | Note templates. |

## Start here
- New to the vault → [[07 Setup/Obsidian Basics]]
- What am I working on → [[02 Projects/README]]
- How do I rerun X → [[05 Playbooks/README]]

## Rules
Nothing unredacted goes in here. See [[CLAUDE]] for conventions and the redaction policy.
""")

w('CLAUDE.md', r"""
# CLAUDE.md — read this first

This vault is {{YOUR_NAME}}'s distilled agent knowledge base. You are working *in* it.

## Who
FILL THIS IN ON DAY ONE. It is the single highest-leverage block in the file — every session
reads it before doing anything.

{{YOUR_NAME}} — {{ROLE}} at **{{COMPANY}}** ({{one line on what the company does}}).
Key partners / segments: {{...}}.
Stack: {{warehouse}}, {{BI tool}}, {{product analytics}}, {{chat}}, {{docs}}.
Work email: {{email}}.

## Read first, in this order
1. This file. 2. `02 Projects/README.md` → the project you're touching → its `CLAUDE.md`.
3. `05 Playbooks/` if the task is something we've done before. 4. `04 Skills/Skills Index.md`.
Prefer reusing an existing playbook or skill over inventing a new approach.

## Conventions
- Notes are **lean and distilled**, never transcript dumps. Update an existing note instead of adding a near-duplicate.
- Internal links are Obsidian wikilinks: `[[02 Projects/<project>/README]]`.
- Frontmatter on session notes: `date, source, project, tags, status, transcript`.
- Dates are absolute (`2026-10-19`), never "last week".
- Folder-level `CLAUDE.md` files hold local conventions — read the one for the folder you're editing.

## Redaction policy — non-negotiable
Never write these into the vault. Replace with tokens:
`[REDACTED-KEY]` `[CUSTOMER]` `[PHONE]` `[EMAIL]` `[PAN]` `[AADHAAR]` `[CARD]` `[ACCOUNT]` `[IFSC]`
- Secrets: API keys/tokens (`sk-`, `xox*-`, `ghp_`, `dapi…`, `AKIA…`, Bearer, JWTs), passwords,
  connection strings, MCP env values, cookies.
- PII: customer names, emails (except your own), Indian phone numbers, PAN, Aadhaar, card and
  account numbers, IFSC, customer/user IDs inside data samples, addresses.
- **Keep:** colleague first names, table/column names, event names, SQL logic, metric definitions.
Do raw parsing outside the vault, then write only the distilled, redacted result.

## At the end of every work session
1. Append a dated entry to `01 Journal/<today>.md` — goal, outcome, links.
2. If the work is reusable, write a session note (template in `99 Templates`).
3. New repeatable process → `05 Playbooks/`. New skill → `04 Skills/` + update the index.
4. Published an artifact → add a line to `06 Artifacts/Artifacts Index.md`.
""")

READMES = {
'00 Inbox': ("Quick capture. Drop half-formed notes, links and TODOs here.",
  "Process weekly: promote anything durable into a Project, Playbook or Session note, then delete it here.\nAn item older than two weeks is either promoted or deleted. Inbox should be empty most Mondays."),
'01 Journal': ("Daily notes, one file per day: `YYYY-MM-DD.md`.",
  "Written at the end of each work session: goal, outcome, decisions, links to session notes.\nDays before 2026-10-19 were backfilled from Claude history and only exist where something substantive happened."),
'02 Projects': ("One folder per workstream. This is the main body of the vault.",
  "Each project has `README.md` (context for me), `CLAUDE.md` (how Claude should work on it),\n`Instructions.md` (standing prompt/instructions), `Knowledge.md` (source files and where they live),\nand `Sessions/` (dated session notes)."),
'03 Sessions': ("Session notes that don't belong to a project, filed under `YYYY-MM/`.",
  "One-off work, setup, experiments. Each month also has an `Other sessions.md` listing trivial\nsessions in one line each, so nothing is silently lost."),
'04 Skills': ("Claude skills — mine and the org/Anthropic ones I actually use.",
  "Each skill lives in `<name>/SKILL.md` with its support files. `Skills Index.md` is the lookup table:\nname, what it does, when it triggers, what it depends on."),
'05 Playbooks': ("Repeatable processes. If I've done it twice, it belongs here.",
  "A playbook states: when to use it, inputs, the exact steps/queries, outputs, and gotchas.\nWritten so a colleague — or a cold Claude session — can execute it without me."),
'06 Artifacts': ("Published artifacts (dashboards, decks, docs) with links and provenance.",
  "`Artifacts Index.md` is the table. One row per artifact: title, link, purpose, source session, date.\nThe artifact itself stays on claude.ai; this is the pointer and the context."),
'07 Setup': ("My Claude environment: plugins, MCP connectors, settings, repos.",
  "Connector **names and purposes only** — never credentials or env values.\nUse this to rebuild the setup on a new machine or to explain it to someone."),
'08 Transcripts': ("Redacted full transcripts — important sessions only.",
  "A session earns a transcript if it produced a skill, playbook, artifact, script or decision,\nor ran long with a substantive outcome. Everything else is summarised in its session note only."),
'99 Templates': ("Note templates.",
  "Copy these when creating new notes so frontmatter and structure stay consistent.\nIf you use the Templates core plugin, point it at this folder."),
}
for folder,(line1,rest) in READMES.items():
    w(f'{folder}/README.md', f"# {folder.split(' ',1)[1]}\n\n{line1}\n\n{rest}\n")

CLAUDES = {
'00 Inbox': "Captures only. Never leave analysis here — promote it to a Project, Playbook or Session note.\nWhen asked to 'process the inbox': read each item, decide promote-or-delete, do it, report what moved.",
'01 Journal': "One file per day, `YYYY-MM-DD.md`, newest entries appended at the bottom under a `## HH:MM` heading.\nEntries are 3–6 bullets: goal, what happened, what was decided, `[[links]]` to session notes.\nDo not create a journal file for a day with nothing substantive.",
'02 Projects': "Before working on a project, read its `README.md` then `CLAUDE.md` then `Instructions.md`.\nNew project = new folder with all four files plus `Sessions/`. Keep each file under ~40 lines.\nSession notes go in `<Project>/Sessions/YYYY-MM-DD <slug>.md` using the Session template.",
'03 Sessions': "File under `YYYY-MM/`. Use the Session template. If the session belongs to a project, put it in\nthat project's `Sessions/` folder instead of here.\nTrivial sessions (one-off lookup, abandoned, <3 meaningful turns) get a single line in that month's\n`Other sessions.md` — not their own note.",
'04 Skills': "`<skill-name>/SKILL.md` mirrors the real skill. After adding or changing a skill, update\n`Skills Index.md` in the same commit. Note where the live copy lives (`~/.claude/skills/...`) so\nthe vault copy and the real one don't drift.",
'05 Playbooks': "A playbook must be executable by someone who wasn't there. Required sections:\nWhen to use · Inputs · Steps (exact queries/commands) · Output · Gotchas · Related.\nRedact data samples. Keep table names, column names and SQL logic — they're the point.",
'06 Artifacts': "Add a row to `Artifacts Index.md`; don't create a note per artifact unless it needs real explanation.\nAlways record which session produced it so the reasoning is recoverable.",
'07 Setup': "Names, purposes and versions only. If you are about to write a token, key, password or env value,\nstop — write `[REDACTED-KEY]` instead. Re-verify paths and versions before recommending them;\nthis folder goes stale fastest.",
'08 Transcripts': "Only add a transcript for a session that meets the importance bar (see README).\nTranscripts must be redacted before they land here. Name them `YYYY-MM-DD <slug>.md` and link\nback to the session note in frontmatter.",
'99 Templates': "Templates only. Don't fill them in here. If a template changes, check whether existing notes\nneed the same field added.",
}
for folder,body in CLAUDES.items():
    w(f'{folder}/CLAUDE.md', f"# CLAUDE.md — {folder.split(' ',1)[1]}\n\n{body}\n\nGlobal rules and the redaction policy live in the vault root `CLAUDE.md`. They apply here too.\n")
print('skeleton written')
