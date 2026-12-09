# Hermes Model Routing: Audit Before Export

When exporting Hermes config, you must audit the routing table. The default state has **dormant tasks silently wired to your most expensive model**, and they will fire the first time you use that feature at the new workplace.

## Why This Matters

Hermes config keys under `auxiliary` define per-task model routing. Tasks with `provider: auto` and `model: ''` fall back to `model.default` — currently `claude-opus-5-5` — and are invisible to `hermes doctor`. They include:

- `review` — fires on every background code/work review
- `voice_chat` — fires when you use voice input
- `group_router` — fires in group chat sessions
- `moa_reference`, `moa_aggregator` — fires if Mixture-of-Agents mode is ever enabled
- `tts_audio_tags` — fires on text-to-speech tagging

If you export with these unrouted, they run on Opus in the new environment until you manually fix them — which you may not notice until several expensive inferences have fired.

## Audit Checklist

Before committing `config.yaml` to export:

```bash
# Check for unrouted tasks
grep -A2 'auxiliary:' ~/.hermes/config.yaml | grep -E '(provider: auto|model: .?.?.?$)'

# Should output nothing. If it does, you have unrouted tasks.
# Fix with:

for t in review voice_chat group_router tts_audio_tags moa_reference; do
  hermes config set auxiliary.$t.model claude-haiku-4.5
  hermes config set auxiliary.$t.provider anthropic
done

for t in moa_aggregator; do
  hermes config set auxiliary.$t.model claude-sonnet-5
  hermes config set auxiliary.$t.provider anthropic
done

# Verify
hermes config get auxiliary | grep -E '(provider|model):' | sort -u
```

After running the fix, every task should show an explicit `provider` and a non-empty `model`.

## Export Note

Add to your `REBUILD.md` as a step after Hermes installation:

```bash
# Fix unrouted tasks before they run on expensive models
hermes config set auxiliary.review.model claude-haiku-4.5
hermes config set auxiliary.voice_chat.model claude-haiku-4.5
hermes config set auxiliary.group_router.model claude-haiku-4.5
hermes config set auxiliary.tts_audio_tags.model claude-haiku-4.5
hermes config set auxiliary.moa_reference.model claude-haiku-4.5
hermes config set auxiliary.moa_aggregator.model claude-sonnet-5

for t in review voice_chat group_router tts_audio_tags moa_reference moa_aggregator; do
  hermes config set auxiliary.$t.provider anthropic
done
```

Do this immediately after installing Hermes, before you do any work in the new environment. The models will likely change over time (Opus 5 → Opus 6, Sonnet 4 → Sonnet 5, etc.), so check with `hermes models list` and use whatever the current cheap and middle models are, not the names from your old setup.
