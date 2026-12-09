# Profiles

Isolated Hermes instances — own config, skills, memory, sessions — under
`$HERMES_HOME/profiles/<name>/`.

Use a profile when work **should not share memory** with everything else: a persona that must stay
in character, a project with its own conventions, or anything you want to be able to wipe cleanly.

## What's in this repo

| Profile | Model | Purpose | Shipped here |
|---|---|---|---|
| `default` | `claude-opus-5-5` | General work | `../SOUL.md`, `../memories/` |
| `pfmcase` | `claude-opus-5` | Live case-drill interviewer | `SOUL.md` + memories |
| `pfmdefence` | `claude-opus-5` | Submission cross-examination | `SOUL.md` + memories |
| `pfmresearch` | `claude-sonnet-5` | Interview research, citations enforced | `SOUL.md` |
| `travel` | `claude-opus-5` | Personal app build partner | `SOUL.md` |
| `resume` | `claude-opus-5-5` | Resume drafting / review bot | **template only** — [`resume/SOUL.template.md`](resume/SOUL.template.md) |
| `interview` | — | Mock-interview bot for another person | **not exported** — see below |

The 2,400-line `config.yaml` is **not** duplicated per profile — each one was near-identical to the
default. Only the deltas matter:

- `pfmresearch` overrides `model.default` to `claude-sonnet-5`. Everything else inherits.
- `pfmcase` / `pfmdefence` stay on Opus deliberately — see "interviewer bots stay expensive" in
  [`../00-decisions/lessons.md`](../../00-decisions/lessons.md).
- `travel` enables the `agent-importers` plugin.

## Paths are placeholders

Every `SOUL.md` and memory file here has had machine-specific paths replaced:

| Placeholder | Means |
|---|---|
| `${VAULT_ROOT}` | your knowledge-base root |
| `${HERMES_HOME}` | `~/.hermes` or the profile's own home |
| `${HOME}` | your home directory |

**Resolve these before use** or the agent will be looking for files that don't exist.

## Recreate a profile

```bash
hermes profile create <name>
cp SOUL.md "$HOME/.hermes/profiles/<name>/SOUL.md"
cp memories/*.md "$HOME/.hermes/profiles/<name>/memories/"   # if any
hermes -p <name> config set model.default claude-opus-5
```

Then the PATH shims so you can type `pfmcase` instead of `hermes -p pfmcase`:

```bash
sh bin/_make-profile-wrappers.sh pfmcase pfmdefence pfmresearch travel
```

## Gotchas

- **Flag before the subcommand:** `hermes -p <profile> <command>`.
- **`hermes profile use <name>` is sticky** — it changes what plain `hermes` opens, permanently,
  until you change it back.
- **Skills resolve from the default profile if not present locally.** A child profile can *read*
  a default-profile skill via `skill_view` but `skill_manage` patches are **rejected**. Edit from
  the owning profile or with file tools.
- **Inside a profile, resolve paths from `$HERMES_HOME`,** never hardcoded `~/.hermes`.

## Two profiles are deliberately not exported

Some personas are too PII-dense to port. A bot built *for a named person* accumulates their name,
employer and target roles; a bot that *helps others* accumulates everyone it has helped.

- **`resume`** — rebuilt from [`resume/SOUL.template.md`](resume/SOUL.template.md), which keeps the
  behavioural contract and drops the roster. ~10 minutes.
- **`interview`** — a mock-interview bot built for another individual. Not exported at all: it is
  that person's prep, not your stack. The method survives as the `technical-interview-drill` skill.

Rule of thumb: export the **behavioural contract**, rebuild the **roster**.

## The persona files are the point

`pfmcase/SOUL.md` and `pfmdefence/SOUL.md` are worth reading even if you never run those profiles
again. They demonstrate the pattern that made them work: a role, a pointer to where material
lives, and — critically — a **calibration section listing the user's observed weak spots**, with an
instruction to bias toward them. A persona without calibration drifts into generic praise.
