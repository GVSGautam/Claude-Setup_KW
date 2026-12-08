# Teaching notes

For the teach-back between topic blocks. Each entry: what a strong answer contains, and the
shallow answer it must beat. Full sourcing in
`02 Projects/Personal/Career/Mock Interview Bot/research/ai-and-llm-questions.md`.

Teach the substance, not a framework. The candidate does not need a mnemonic; they need to know
what the thing actually is and what the trade-off is.

---

## Part 1 — Core DE concepts that get fumbled

**Spark skew.** Shallow: "I'd repartition." Strong: names *how they spotted it* (one task's
duration and shuffle-read dwarfing the rest in the Spark UI), then the fix matched to the cause
— salting a hot key, broadcasting the small side, or AQE skew join handling — and what each
costs. The one-liner: *skew is a data problem that looks like a cluster problem.*

**repartition vs coalesce.** Shallow: "coalesce is cheaper." Strong: coalesce avoids a full
shuffle by merging partitions, so it only reduces and can leave you with unbalanced partitions
and less parallelism upstream; repartition shuffles and costs more but gives you even
partitions and can increase count. Writing 10,000 tiny files is the usual reason this comes up.

**Idempotency.** Shallow: "we use upserts." Strong: a run that lands the same input twice
produces the same end state — achieved by deterministic partition overwrite, a natural key with
merge semantics, or a run_id you can delete and replay. The test: *can you rerun yesterday
without double-counting, and have you actually done it?*

**SCD Type 2.** Shallow: recites "keeps history with start and end dates." Strong: names the
cost — row explosion, every downstream query needing an as-of predicate, and the question of
what counts as a change. Type 1 is the right answer more often than candidates admit.

**Partitioning in S3.** Shallow: "partition by date." Strong: partition on what the queries
filter on, watch cardinality (one directory per user id is a disaster), and know the symptom of
getting it wrong — full scans, or thousands of tiny files killing read performance.

**Late-arriving data.** Shallow: "we reprocess." Strong: distinguishes event time from
processing time, names a watermark or lookback window, and says what happens to the already-
published numbers when a correction lands.

**Batch vs streaming.** Shallow: "streaming is real-time." Strong: asks what decision the
latency actually enables, then prices it — streaming costs more in infrastructure, on-call, and
correctness complexity (exactly-once, out-of-order, state). The strongest answer often argues
*against* streaming.

## Part 2 — AI and LLM topics

Calibration: ~8% of DE interviews touch AI content. Teach these so she is not blindsided, not
because they dominate.

**The honest answer is the one to rehearse.** For every topic below, the target is not a
fabricated project. It is: *"I haven't built that in production. Here's how I'd approach it,
and here's the nearest thing I have done."* Then a real bridge — her ETL, orchestration and
data-quality experience maps onto most of this. Most candidates never practise this and either
bluff (and get caught in the follow-up) or freeze.

**RAG.** What it is: retrieve relevant chunks, put them in the prompt, generate grounded on
them. Strong answer covers the retrieval half, which is where it actually fails — chunking
strategy, embedding choice, hybrid keyword+vector search, reranking. Shallow answer talks only
about the LLM. The DE bridge: *RAG is mostly a data pipeline problem* — ingestion, chunking,
embedding refresh, staleness. That framing is her strongest ground.

**Vector databases.** Strong: knows these are approximate-nearest-neighbour indexes with a
recall/latency trade-off, and that "which vector DB" matters far less than chunking and
retrieval quality. Shallow: brand-name comparison with no mention of recall.

**Chunking.** Strong: chunk size trades context against precision; overlap preserves meaning
across boundaries; structure-aware splitting beats fixed-size for real documents. Names it as
the highest-leverage knob in a weak RAG system.

**Evaluation and hallucination.** Strong: you cannot improve what you do not measure — a golden
set, retrieval metrics separate from generation metrics, grounding/faithfulness checks, and
humans in the loop. Shallow: "better prompts." The DE bridge: this is data quality testing with
fuzzier assertions.

**Fine-tuning vs RAG vs prompting.** Strong: prompting first; RAG when the model needs facts it
doesn't have or that change; fine-tuning for form, style or format rather than knowledge — and
it is the expensive, staleness-prone option. Shallow: "fine-tune it on our data," which is the
most common wrong answer.

**Agents.** Strong: an LLM calling tools in a loop with state; the hard parts are error
recovery, cost and latency compounding over steps, and knowing when to stop. Shallow: describes
agents as magic autonomy.

**LLMOps.** Strong: versioned prompts, output logging, cost and latency monitoring per call,
caching, fallback models, and eval in CI. The DE bridge is direct — this is pipeline
observability applied to a nondeterministic step.

**"How do you use AI tools?"** Strong answers are specific and include limits: what it is good
for, a concrete case where it produced something wrong, what she does not let it write, and how
she verifies output. Interviewers now push past the first answer looking for exactly this.
Shallow: "it makes me more productive."
