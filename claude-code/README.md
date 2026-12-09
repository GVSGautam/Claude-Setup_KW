# Claude Code Setup

## Plugins

Marketplace: `anthropics/claude-plugins-official`. Eleven plugins, user scope.

| Plugin | What it does |
|---|---|
| `superpowers` | **The one that changes behaviour most** — front-loads brainstorming and systematic-debugging skills before implementation work |
| `feature-dev` | Feature development workflow |
| `code-review` | Review workflow |
| `pr-review-toolkit` | PR-specific review tooling |
| `commit-commands` | Commit helpers |
| `claude-md-management` | Maintains CLAUDE.md files |
| `context7` | Library/framework documentation lookup |
| `github` | GitHub operations |
| `security-guidance` | Security review |
| `frontend-design` | Frontend/UI work |
| `hookify` | Hook authoring |

Reinstall: `sh install-plugins.sh`, then copy `settings.json` to `~/.claude/settings.json`.

## Files here

| File | Restore to | Notes |
|---|---|---|
| `settings.json` | `~/.claude/settings.json` | Enabled plugins, marketplace, `promptSuggestionEnabled: false`. Safe verbatim |
| `settings.local.generic.json` | `~/.claude/settings.local.json` | **Review before use.** 30 generic grants distilled from 83 |
| `install-plugins.sh` | — | Run once |
| `memory/` | `~/.claude/projects/<slug>/memory/` | **Working-style memories.** There is no global `~/.claude/CLAUDE.md` on this setup — this folder is where behaviour rules actually live. See its README for the slug |
| `travel-planner-setup/` | a project's `.claude/` + repo root | See below |

## settings.local.json — what was dropped and why

The original had **83 pre-approved permissions**, which is why sessions ran with almost no prompts.
Most were not portable. Removed:

- Warehouse workspace URLs and CLI profiles
- BI / product-analytics / chat MCP tool ids (UUID-named, account-specific)
- Absolute paths to employer documents and decks
- One-off commands bound to specific files (`python3 gen_wall.py`, `kill 84775`)
- Scraping commands targeting a specific product's subreddits

What survived is the ~30 lines that are genuinely about *your way of working*: git, package
managers, inline interpreters, document conversion, and `WebSearch`.

## travel-planner-setup — a worked project layer

`CLAUDE.md` is the project's 299-line operating manual: the 22 rules the `auditor` agent
enforces, the build loop, git conventions, the ADR format, Play Store constraints baked in from
day one, and the session protocol. The agent and the four commands are meaningless without it —
`auditor.md` audits against rules that live only in this file.

Of the 22 rules, 8 are enforced by tests and 14 are judgement calls the agent reads. The split is
the point: don't write a rule you can test as prose, and don't pretend a judgement call is a test.

> **Read every line before copying.** `Bash(brew install *)` and `Bash(pip install *)` are standing
> grants to install arbitrary packages. They were reasonable on a personal machine; decide again on
> a company one.

## `launch.json` — deliberately not included

The original defined one dev server: a static `python3 -m http.server` on port 8099 pointed at a
company dashboard pipeline. Useless elsewhere, but the **pattern** is worth keeping — a one-line
local server entry so a static dashboard is always one command from running:

```json
{
  "version": "0.0.1",
  "configurations": [
    {
      "name": "<project>",
      "runtimeExecutable": "python3",
      "runtimeArgs": ["-m", "http.server", "8099", "--directory", "/abs/path/to/project"],
      "port": 8099
    }
  ]
}
```

## `travel-planner-setup/` — the mature pattern

Lifted from a personal project, and per the setup notes the most developed Claude Code
configuration built so far. Copy into any project's `.claude/`.

| File | What it is |
|---|---|
| `agents/auditor.md` | A subagent that audits work against the project's own guardrails |
| `commands/session-start.md` | Ritual that loads journal + roadmap + guardrails at session open |
| `commands/session-end.md` | Ritual that writes the journal entry and commits |
| `commands/decide.md` | Forces a decision into options + recommendation + cost-to-undo |
| `commands/status.md` | Where the project stands |
| `settings.json` | Project permissions, including explicit **deny** rules for `.env`, `*.keystore`, `*.jks` |

**Why it works** — worth preserving even if you never touch that project again:

1. **Session rituals are commands, not habits.** `/session-start` and `/session-end` mean context
   loading and journalling happen every time instead of when you remember.
2. **`/decide` enforces a shape.** Plain-words statement of the decision, what changes in practice,
   2–3 real options, a recommendation, and the cost to reverse. Never a bare approve/reject.
3. **The guardrails file carries the incident that produced each rule.** A rule with its origin
   story survives; a bare rule gets argued away.
4. **Deny rules are explicit.** Secrets are blocked at the settings layer, not left to judgement.

## User-level CLAUDE.md

There was none. The knowledge-base root `CLAUDE.md` acted as the global instruction file — see
[`../vault/`](../vault/). If you want a true global file at the new company, put it at
`~/.claude/CLAUDE.md` and keep it short; project files should win.
