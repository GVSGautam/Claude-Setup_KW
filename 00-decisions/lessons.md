# Lessons

Hard-won rules. Each one cost a bad session, a wasted budget, or a near-miss. This is the part of
the setup that cannot be reinstalled.

---

## Cost and routing

**`auto` is not free.** Any `auxiliary.*` or `delegation.*` left at `auto` runs on your main model
when no cheap provider is configured. Four parallel Opus research subagents is how this was found.
Full fix in [`hermes/model-routing.md`](../hermes/model-routing.md).

**Delegate long extraction work, don't run it on the main thread.** A research or scraping job that
will take twenty tool calls belongs in a subagent on a cheaper model.

**Interviewer / adversarial bots stay on the expensive model on purpose.** A cheap interviewer
contradicts its own case numbers two questions in and the drill becomes worthless. Cost-cutting has
a floor, and it is wherever the output's job is to be rigorous.

---

## Privacy and data boundaries

**Never route auxiliary tasks to a training-enabled free tier.** Compression sends verbatim
conversation chunks; title generation leaks session topics; vision sends attached documents. A
redaction policy you enforce by hand is defeated silently, on every session, by one config line.

**Never set a training-enabled provider as a fallback.** It fires exactly when your primary is down
and ships the whole live context to the backup.

**Do not route personal content through an employer-administered workspace.** Slack was rejected as
a Hermes delivery channel for this reason — the only workspace available was the employer's,
administered and exportable by them. Telegram was chosen instead. *This rule applies again at every
new company, on day one.* A free personal workspace is fine; your work one is not.

> **Standing exception, taken knowingly:** the Anthropic credential itself runs on the
> employer-provided Claude account, so agent traffic does transit employer infrastructure. Accepted
> for cost and convenience; the triggers for reversing it are in
> [`../hermes/credentials-and-env.md`](../hermes/credentials-and-env.md). Keep the *delivery
> channel* personal regardless — a work chat tool is a far broader exposure than the model API,
> because colleagues and IT read it routinely.

**Messaging channel choice.** Telegram over WhatsApp: the WhatsApp web bridge links a personal
account by QR and breaks on upstream changes, and the Business Cloud API needs a Meta app, a
dedicated number, and has a 24-hour window rule that fights with push notifications.

**Raw parsing happens outside the knowledge base.** Parse, redact, *then* write the distilled
result. Never let an unredacted dump land in a synced folder.

---

## Memory and knowledge

**Memory is injected into every turn and is hard-capped.** It is not a knowledge base. If it is
about a task, it belongs in a skill or the vault. Memory gets at most a one-line pointer.

**Write memory as facts, not instructions.** `Gautam prefers X` is correct. `Always do X` gets
re-read as a standing order in later sessions and will override a live request.

**This repo has more than one writer.** Hermes and Claude Code both push here, and a clone taken
minutes earlier has no way to notice it went stale. Always `git pull --rebase origin main` before
you *write*, not just before you push. A rejected push means divergence, not authentication —
rebase and retry. **Never `--force`:** this repo is the backup, so a forced history destroys the
only copy of whatever the other writer added.

**A security gate must fail loudly, never silently pass.** `sweep.py` shipped with a de-identified
default root (`~/Data Vault`) that doesn't exist on any real machine, so a bare run scanned zero
files and exited 0 — while the README advertised it as a pre-commit gate. Any scanner whose target
is missing must exit non-zero. Success and "nothing to check" must never look the same.

**Scope lines are not permission to regenerate.** "Claude Code settings | Yes" in the export table
meant those files travel, not that they're machine-generated and safe to overwrite. Hand-authored
content can sit inside your export scope. Run `git log -- <path>` before overwriting a folder; if
the last commit wasn't yours, stop.

**Scratch directories are pruned after 24h idle.** Never leave the only copy of a build script or a
query in scratch. This repo exists partly because of that lesson.

**Memory files accumulate PII between exports — re-read them every single time.** `MEMORY.md` is
written incrementally by the agent across months, and what started as project pointers silently
grew to include a full legal name, family members' names, exact salary history and loan details.
Nothing flagged it; each individual write was reasonable. **Never refresh memory into an export
with `cp` or `sed`.** Open both files, read every line, and decide per entry. The portable part is
usually the standing rules; the sensitive part is usually whatever the most recent project needed.

**Durable context goes to the knowledge base, not just the chat.** Specifically capture: which
tables/events to use *and their traps*, the RCA methodology, confounds found, and — explicitly —
**what could not be measured**. The last one is the most frequently lost and the most valuable.

---

## Agent design

**Code for what must be exact; agents only where judgement is needed.** Enforced mechanically, not
by convention. In the funnel pipeline: *no agent ever emits a number.* An agent chooses which
figure to show and what it means; code fills every slot and blocks on any unresolved reference.

**One long instruction file is a maintenance failure.** Schema quirks, date logic, thresholds and
output format in a single prompt cannot be changed safely. Decompose into a contract file, agent
role files, reference manuals, scripts, and a config file that is the only place a number lives.

**Give agents budgets and a stop condition.** Queries, passes, wall-clock — enforced in code. Run a
progress test between passes: novelty (refuse a repeated query) and narrowing (did it shrink the
population or move confidence). Two unproductive passes force a pivot, not a third attempt.

**"Inconclusive" is a valid verdict** when it ships with its ruled-out list. That list is work
nobody has to repeat.

**An unattended job that fails silently is worse than no job.** Every scheduled task needs a
heartbeat alarm on a separate channel.

**A tuner may propose a threshold change; it may not write one.** Keep the human in the approval
loop, but make the approval a one-line diff so the loop actually happens.

---

## Operational

**Never hand-edit `config.yaml`.** A stray indent corrupts it and takes the gateway down. Use
`hermes config set`.

**Settings go in config; secrets go in `.env` or the credential store.** Never `hermes config set`
a credential.

**`hermes profile use <name>` sets a *sticky* default** and changes what plain `hermes` opens. Use
it deliberately or you will wonder why a session has forgotten everything.

**Profile flag goes before the subcommand:** `hermes -p <profile> <command>`.

**In a profile, resolve paths from `$HERMES_HOME`, never hardcoded `~/.hermes`.**

**A skill in the default profile is readable from a child profile but not patchable from it.**
`skill_view` works; `skill_manage` is rejected. Edit from the owning profile or with file tools.

**Writes to `AGENTS.md` / `CLAUDE.md` always prompt for approval**, even under `--yolo`. By design.

**The gateway runs on your machine.** Lid shut means the bot is offline; messages queue and arrive
on wake. Always-on means hosting it somewhere else.

---

## Analysis

**Date every number.** A two-year-old market-size figure quoted as current is a trap.

**Where sources disagree, show the range and name each source.** Never silently pick one.

**If you cannot verify it, write "not publicly disclosed".** Never fill a gap with a plausible
guess — it will get quoted in a room.

**Never compare unlike things.** Total population against a filtered subset will flip a conclusion.

**A flag that fires every day has stopped being a flag.** A rate that has sat above threshold for a
month is a known condition, not news. Demote it to a structural review.
