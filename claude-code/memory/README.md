# Claude Code memory

Claude Code keeps per-project auto-memory as one fact per file, plus a `MEMORY.md`
index that is loaded into context at the start of every session. **This is where
working-style instructions actually live on this setup — there is no global
`~/.claude/CLAUDE.md`.** Restore these and Claude knows how to talk to you; skip
them and a rebuilt machine is technically identical and behaviourally a stranger.

## Where these restore to

```
~/.claude/projects/<project-slug>/memory/
```

`<project-slug>` is derived from the project path with `/` replaced by `-`, so
a home directory of `/Users/you` becomes `-Users-you`. Check the real name before
copying — it is machine-derived and not guessable:

```sh
ls ~/.claude/projects/
```

Then copy the files in and rebuild the index:

```sh
DEST=~/.claude/projects/-Users-you   # <- replace with the real slug
mkdir -p "$DEST/memory"
cp *.md "$DEST/memory/"
rm "$DEST/memory/README.md"
```

`MEMORY.md` is deliberately **not** included — it is an index of pointers whose
contents are specific to one machine's projects. Let Claude rebuild it, or write
one line per file by hand:

```
- [Title](file.md) — one-line hook
```

## What's here

| File | Type | What it changes |
|---|---|---|
| `gautam-working-style.md` | feedback | Teach the machinery while building; explain trade-offs, not syntax; **always recommend, never hand over a menu** |
| `explain-in-plain-language.md` | feedback | Define every term on first use; name which concepts matter and which to ignore |
| `mock-interview-style.md` | feedback | As case interviewer: answer only what is asked, no volunteered hints or sub-metrics |
| `excel-deliverable-style.md` | feedback | Story-chapter sheets, one at a time, previewed in chat before any write |
| `excel-chart-preservation.md` | feedback | openpyxl silently degrades hand-built charts — splice chart XML back on every write |
| `video-rendering-setup.md` | project | Deliver prompt-ready shot specs, not renders; AI video models cannot render legible text |

Four further memories on this machine are employer- or project-specific and are
deliberately not published.

## Format

```markdown
---
name: <kebab-case-slug>
description: <one line, used to decide relevance during recall>
metadata:
  type: user | feedback | project | reference
---

<the fact. For feedback/project, follow with **Why:** and **How to apply:** lines.
Link related memories with [[their-name]].>
```

The `**Why:**` line is the part that earns its keep. A rule without its reason gets
misapplied at the first edge case, because nothing tells you what it was protecting.

## Known duplication

`gautam-working-style.md` and `explain-in-plain-language.md` overlap §2 of
`../travel-planner-setup/CLAUDE.md`, which restates the same teaching rules for
that one project. Two homes for one rule is the setup's own
"two copies / wrong home" smell. If they ever disagree, the memory file is the
general case and the project file is the local override.
