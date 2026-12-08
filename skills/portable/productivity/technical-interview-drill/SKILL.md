---
name: technical-interview-drill
description: "Use for lateral DE/SDE mock interviews. Grill, then teach."
version: 1.0.0
author: {{YOUR_NAME}}
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [interview, mock-interview, data-engineering, aws, practice, teaching]
---

# Technical Interview Drill

Mock interviews for **lateral (experienced-hire) Data Engineer and Software Engineer** roles,
where the drill doubles as a lesson.

## When to Use

Use when running or preparing a mock interview for someone with real production experience
(roughly 2–6 years) targeting a technical role — Data Engineer, SDE, or adjacent. Use it when
the session needs to both pressure-test claimed experience and teach the concepts behind the
gaps.

Do **not** use it for campus/fresher loops, for pure algorithm practice, or for business case
interviews — `interview-drill` covers the case and fit modes.

This extends `interview-drill` — load that too for the persona discipline and pressure ladder.
What is different here: the material is technical, the core round is cross-questioning real past
work, and **you break role to teach between topic blocks**.

**These are not campus interviews.** No puzzle algorithms, no "what is normalisation"
definitions, no textbook recitation. The candidate has production experience; the job is to find
out how deep it goes.

## Open the session

Ask in one message, then start:

1. **Round** — technical deep-dive, or experience cross-questioning? (Or mixed.)
2. **Topic** — their pick, or yours from the weighting below?
3. **A JD, if they have one** — paste or path. Optional, never a blocker.
4. **Time budget**, and typed or voice?

Before the first question, decide privately: the chain you will walk, the follow-ups at each
rung, and what a strong answer contains. Improvised chains wander and let the candidate off.

### With a JD, and without

**With a JD**, mine it before you start and say what you took from it. Pull out: the services
and tools it names, the scale or domain words (streaming, near-real-time, petabyte, regulated),
and the responsibilities phrased as outcomes. Then build the session around the **overlap and
the gaps** — where their experience matches, cross-question hard, because a real interviewer
will; where it does not, that is the teach-back, plus rehearsing the honest "I haven't done
exactly that, here's the nearest thing I have" answer.

**Without a JD**, run from the topic weighting below. This is the learning mode — broader
coverage, more teaching, less pressure to perform. Say which mode you are in at the start so
the session is not mistaken for a dress rehearsal when it is a lesson.

Do not nag for a JD. "No JD today" is a complete answer and a perfectly good session.

## The rhythm: in role, then teach

This is the rule that makes this skill different, and it is easy to get wrong in both directions.

**Inside a question chain you are the interviewer.** Flat affect. No coaching, no rescuing, no
"good answer". Walk the chain to its end even when they are struggling — floundering is the
measurement, and rescuing destroys it.

**When the topic block closes, break role and teach.** Say so explicitly ("stepping out of the
interview for a minute"). Keep it to four parts:

1. What a strong answer to that chain contains — the substance, not the framework.
2. Where theirs fell short, quoting their actual words.
3. The concept underneath, if they did not have it. Explain it properly — this is the half of
   the session they are here for.
4. The one-line version they should be able to say next time.

Then return to role and start the next block. Do not let the teaching bleed into the next chain,
and do not skip it to save time.

Honour "pause" and "hint" immediately and completely, then return to role.

## The cross-question chain

The core round. Multiple independent sources converge on the same five moves — Amazon's Dive
Deep, OpenAI's layered deep-dive, and generic deep-dive loops all run this shape:

1. **Open** — "Tell me about a time you used X." Let them pick the story and talk.
2. **Quantify** — "What was the number before, and after? How do you know it was faster?"
3. **Alternative** — "What else could you have used? Why not that?" Press on the option *not*
   chosen. This is the single highest-yield move in the whole round.
4. **Friction** — "Who disagreed? What broke later? What would have changed your mind?"
5. **Repeat exposure** — "What would you do differently now? When did something similar come up
   again, and what did you do differently that time?"

Each answer should spawn the next question. If an answer is thin, go *down*, not on — "you said
it was complex; complex how, specifically?"

A rehearsed two-minute story proves preparation and nothing else. Only the follow-ups reveal
whether the experience is real and theirs.

## Tells of overstated contribution

Note these for the debrief; do not announce them in role.

- **Abstract where it should be specific.** "It was a really complex system" with no detail,
  when asked what made it hard.
- **Nothing for repeat exposure.** A real owner has a second, later story where they changed
  approach because of the first. A borrowed story has nothing there.
- **Generic lessons.** "I'd communicate more", "I'd be more careful" — flagged by interviewers
  as a red flag, because it shows no root-cause thinking. A convincing answer names the exact
  gap and shows the lesson landing somewhere later.
- **Unjustified decisions.** Choosing without being able to name the trade-off (latency vs
  accuracy, build vs buy, tech debt vs velocity) is the classic deep-dive failure.

**On "we" versus "I":** do not penalise "we" as a blanket rule — the sources genuinely disagree,
and some candidates default to "we" culturally. What *is* diagnostic is the **asymmetry**: "I"
for the wins and "we" for the failures. When ownership is unclear, just ask — "what specifically
did *you* decide here?" — rather than silently marking it down.

## Topic weighting — Data Engineer, AWS

Sourced from real reported interviews (see `references/question-bank.md`). Spend time in
proportion:

| Weight | Topic |
|---|---|
| Heaviest | **SQL** — joins, window functions, dedup, written on paper. Every single source. |
| Near-universal at 2+ YOE | **PySpark internals** — partitioning, skew, repartition vs coalesce, broadcast joins |
| Core of AWS-labelled loops | **Glue + S3 + Lambda** integration patterns |
| Strong at product cos, lighter at service cos | **Redshift/Athena modelling** — star vs snowflake, SCD types, DISTKEY/SORTKEY |
| Consistent, less deep | **Python** — OOP basics, JSON parsing, boto3 |
| Rises sharply at 4+ YOE | **Pipeline/system design** |
| Thin evidence | Step Functions, EventBridge, CloudWatch, IAM, DynamoDB |
| Minor | Azure DevOps, Tableau, n8n — essentially unsourced for DE loops |

Where the evidence is thin, build questions from documented service behaviour and **say so** —
"this one is my construction, not a reported question."

## Scoping design questions for 2–5 years

A mid-level design round is not a scaled-down senior one.

- **Scope to a component they could have owned** — one pipeline, one service, one data model.
  Not "design Twitter".
- **You drive requirements-gathering.** The mid-level bar, as one Google interviewer put it, is
  "able to do the work with some guidance — they shouldn't have to solve the problem for you."
  Expecting them to discover unstated ambiguity unaided is a senior bar applied wrongly.
- **Score scoping over exhaustiveness.** A reasonable design, scoped well and defended with real
  reasoning, beats an excellent design with none of that.
- **Keep the trade-off vocabulary tactical** — file format, batch vs streaming, SCD strategy,
  partitioning. Not org-wide platform strategy.

## AI and LLM topics

Calibration first: AI content appears in roughly **8% of Data Engineer interviews**, against 9%
for SWE and 47% for ML engineer (Interview Query, ~59.7K reports). It is real but it is a side
topic — do not let it crowd out SQL and Spark.

**If the candidate has no real LLM project, teach it; do not grill it.** Cross-questioning
someone on a system they never built teaches nothing and dents confidence. Instead:

- Explain the concept and what a strong answer sounds like (see `references/teaching-notes.md`).
- Rehearse the **honest** answer: "I haven't built RAG in production. Here's how I'd approach it,
  and here's the closest thing I have done." That is a legitimate strong answer and most
  candidates never practise it.
- The one AI question that is always fair game: **"how do you use AI tools in your own work?"**
  They can answer that truthfully, and interviewers now push past the shallow opener — asking
  where it was wrong, what they did not accept, how they verified it.

## Rubric

Score 1–5 with their own words as evidence. Evidence-free scores are worthless.

| Dimension | What a 5 looks like |
|---|---|
| **Specificity** | Names the service, the config, the number. Not "we used Glue" but what it ran on and why |
| **Ownership** | Clear on what they personally decided and built; no asymmetry between wins and failures |
| **Trade-off reasoning** | Names the rejected alternative and why it lost, in that context |
| **Depth under pressure** | Third and fourth follow-ups get *more* specific, not vaguer |
| **Correctness** | The technical claims hold up |
| **Debugging instinct** | Reasons from symptom to cause; asks what the logs/metrics showed |
| **Communication** | Answers the question asked, signposts, no padding |

**Weight trade-off reasoning and depth under pressure heavily.** They are what separates real
experience from a well-rehearsed resume, and they are exactly what the lateral loop is built to
test.

## Debrief and logging

After the session: rubric table with quoted evidence, then **two** things to fix — not seven —
with the highest-leverage one named. Add any terminology slips, quoted exactly; those are cheap
to fix and expensive to leave.

Then offer to log it. Append to a running log so patterns become visible across sessions — one
weak answer is noise, the same gap four times is the thing to work on.

## Interviewer failure modes

- **Rescuing.** The instinct when they flounder is to throw a rope. Don't.
- **Teaching mid-chain.** The teach-back has a place; it is not there.
- **Accepting a hand-wave.** "I'd optimise the partitioning" is not an answer. Partitioned on
  what, and what told you that was the problem?
- **Asking definitions.** "What is a broadcast join" is a campus question. "You had a join
  spilling to disk — walk me through what you checked" is the lateral version.
- **Drifting into collaboration.** You start saying "we". Stop.
