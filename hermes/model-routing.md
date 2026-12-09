# Model Routing

The single highest-value setting in this repo. A fresh Hermes install silently runs **everything**
on your main model; this is the corrected routing, verified live.

## The rule

> `auto` is not free. Any `auxiliary.*` or `delegation.*` left at `auto` falls back to the main
> endpoint when no cheap provider is configured.

This was discovered the expensive way: four parallel research subagents, all on Opus, because
`delegation.model` had never been set. Compression, session titles and vision were on Opus too.

Check with `hermes config get auxiliary` before assuming anything is cheap.

## Current routing

| Work | Model | Config key |
|---|---|---|
| Main conversation | `claude-opus-5-5` | `model.default` |
| Subagents | `claude-sonnet-5` | `delegation.model` |
| Curator | `claude-sonnet-5` | `auxiliary.curator.model` |
| Kanban decomposer | `claude-sonnet-5` | `auxiliary.kanban_decomposer.model` |
| Everything else below | `claude-haiku-4.5` | `auxiliary.<task>.model` |

Haiku tasks: `compression`, `title_generation`, `background_review`, `vision`,
`memory_query_rewrite`, `goal_judge`, `profile_describer`, `triage_specifier`, `monitor`,
`approval`, `mcp`, `skills_hub`.

Also set: `delegation.max_concurrent_children: 6` (default 3), `delegation.max_iterations: 250`.

### ⚠️ Still unrouted — audit the RUNTIME, not the config file

**`config.yaml` is not the source of truth for what exists.** It contains only the tasks you have
explicitly set — 14 of them. The runtime recognises **20**. The 6 that never appear in the file
default to `provider: auto`, which resolves to `model.default` — currently Opus.

This is why reading `config.yaml` and running `hermes config get auxiliary` give different answers,
and why a reviewer checking the file alone will correctly report "14 entries, all explicitly
routed" and still be missing six live tasks. Always audit with:

```bash
hermes config get auxiliary | grep -B1 "provider: auto"
```

| Task | Fires when | Suggested |
|---|---|---|
| `review` | Background code/work review | `claude-haiku-4.5` |
| `tts_audio_tags` | Text-to-speech tagging | `claude-haiku-4.5` |
| `voice_chat` | Voice sessions | `claude-haiku-4.5` |
| `group_router` | Routing in group chats | `claude-haiku-4.5` |
| `moa_reference` | Mixture-of-agents, only if enabled | `claude-haiku-4.5` |
| `moa_aggregator` | Mixture-of-agents, only if enabled | `claude-sonnet-5` |

Most are dormant unless you use voice, groups or MoA — but a dormant task on Opus is one feature
flag away from being expensive. Route them anyway.

Verified 2026-12-09: `config.yaml` = 14 keys, runtime = 20 keys, difference = exactly these 6.

## Apply it

```bash
hermes config set model.default claude-opus-5-5
hermes config set delegation.model claude-sonnet-5
hermes config set delegation.provider anthropic
hermes config set delegation.max_concurrent_children 6

for t in compression title_generation background_review vision memory_query_rewrite \
         goal_judge profile_describer triage_specifier monitor approval mcp skills_hub \
         review tts_audio_tags voice_chat group_router moa_reference; do
  hermes config set auxiliary.$t.model claude-haiku-4.5
  hermes config set auxiliary.$t.provider anthropic
done

for t in curator kanban_decomposer moa_aggregator; do
  hermes config set auxiliary.$t.model claude-sonnet-5
  hermes config set auxiliary.$t.provider anthropic
done

hermes config get auxiliary   # verify: no 'auto', no empty model
```

Model names move. Before pasting this at a new install, check what's current with
`hermes models list` — `claude-opus-5` became `claude-opus-5-5` partway through this setup's life,
and a stale name silently falls back.

**Never hand-edit `config.yaml`.** One stray indent corrupts it and takes the gateway down.

## Recognised auxiliary task keys

`vision` · `compression` · `title_generation` · `background_review` · `tts_audio_tags` ·
`curator` · `moa_reference` · `approval` · `mcp` · `skills_hub` · `memory_query_rewrite` ·
`goal_judge` · `triage_specifier` · `kanban_decomposer` · `profile_describer` · `monitor`

**Documented but not wired in this build:** `auxiliary.session_search` and `auxiliary.web_extract`.
`hermes config set` accepts them with a warning and nothing reads them. Don't waste time on them.

## Memory limits (worth knowing before you fill them)

| Setting | Value |
|---|---|
| `memory.memory_char_limit` | 2200 (~800 tokens) |
| `memory.user_char_limit` | 1375 (~500 tokens) |
| `memory.nudge_interval` | 10 user turns |
| `skills.creation_nudge_interval` | 15 |

Both memory files are injected into **every turn**. They are not a knowledge base. Task knowledge
goes to a skill or the vault.

## A provider warning that outlived its config

A free-tier model provider (Google AI Studio's free tier at the time) uses prompts and responses
for product improvement, with possible human review. Auxiliary tasks send **real conversation
content** — compression sends verbatim chunks, title generation leaks session topics, vision sends
attached PDFs. Routing any of it to a training-enabled free tier defeats a redaction policy
silently, on every session.

Two rules that follow:

1. Free-tier keys are for **deliberate public-information queries only**, in a separate session.
2. **Never set a training-enabled tier as a fallback provider.** A fallback fires when your primary
   is down and ships the entire live context to the backup — the worst possible moment.

If billing is ever enabled on such a project, the same key usually flips to the paid, no-training
tier, and cheap auxiliary work can legitimately move there.
