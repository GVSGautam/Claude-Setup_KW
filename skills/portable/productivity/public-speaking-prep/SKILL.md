---
name: public-speaking-prep
description: "Use when prepping live panels, keynotes. Answer under time."
author: You
version: 1.0.0
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [speaking, panel, presentation, pitch, public-speaking, delivery]
---

# Public Speaking Preparation

## When to Use

Use this skill when prepping for live speaking events: panels, keynotes, investor pitches, conference talks, or guest lectures. Build it the day-of or the day before, and iterate if you have new information close to the event.

## Overview

Structure answers for live speaking across multiple question types: panel discussions, investor questions, audience Q&A, and keynote framing. The goal is **high signal-to-noise under time pressure** — answers that answer the question, anticipate follow-ups, and flag vulnerabilities before the audience finds them.

## User Preferences

- **90 seconds per turn, ruthlessly.** One claim, one piece of evidence, then stop.
- **No filler, no frameworks, no restating.** "Great question" and "Best practices show" are dead air.
- **Write all answers in plain language, as if explaining to someone outside your industry. This is not optional.** No jargon, no compressed phrasing, no assumed context. Each concept gets its own sentence. "Noise is expensive" becomes "every call we make that wasn't needed tells them we are a company that phones them." "Containment number" becomes "the call ended without an escalation, which is not the same as the outcome happening." Read every answer aloud before you finalize it. If you rush a phrase, stutter, or add an explanation immediately after it, rewrite it in plain language. If you have to do this more than twice on the same phrase, delete the sentence — if it needs that much explaining, it's not adding signal. Jargon-compressed answers sound smart to insiders and lock out everyone else. On a panel where RBI, vendors, and customers are in the same room, the person who makes themselves understood wins credibility, not the person who sounds smart.
- **Ground everything in your work, not theory.** A specific campaign that broke, a measurement you built, a thing you learned. Never an example, always your example.
- **Flag what will hurt before the room finds it.** Vulnerabilities are strongest when you name them first.
- **Separate public from internal figures.** Mark which numbers can be said aloud and which are for reference only.
- **Know the hostile version of every answer.** When you state a strength, have the counter-question ready.
- **Stop talking after the answer.** Silence means they're thinking. Wait. Don't fill it.

## Workflow: from brief to speaking

### Step 1: Understand the room AND understand the program maturity

**For panels:**
- Who are the other panelists and what do they sell?
- What incentives does each one have to claim credit or minimize risk?
- Which of my claims will they disagree with on stage?
- Who in the audience has the power to decide or recommend?
- Which audience member will ask the hostile version of this question?

**CRITICAL: What programs are you speaking about, and have they been measured yet?**

Separate what you have DESIGNED from what you have PROVEN. This distinction is the entire foundation of credibility in fintech/regulated work:
- **Design (1–8 weeks live):** "This is how we've built it." Describe the operational rules, the logic, the customer journey. Do not cite results.
- **Early reads (8–12 weeks live):** "Early data suggests..." but flag that you don't have a full cycle yet.
- **Measured results (12+ weeks live with control/holdout data):** "Calling beats the holdout because..." Only now cite outcomes.

If you conflate design with results, you'll sound like every other vendor claiming fake numbers. The room will catch it. See `domain-sensitive-answers.md` Pattern 1 for the full framework.

**For keynotes / investor pitches:**
- What is the stated goal (share a finding, ask for money, recruit)?
- What story does the audience expect vs. what story do you have?
- Where is the gap, and can it be bridged in the time given?
- What outcome would be failure (versus success)?

### Step 2: Build the answer framework

**For each question or talking point, write three layers:**

1. **The safe version** — defensible, correct, says the minimum required
2. **The honest version** — what you actually learned or think, with no hedging
3. **The hostile version** — the counter-question that lands hardest, and your answer to it

Example:
- Safe: "Our calling doesn't uniformly outperform a holdout."
- Honest: "Calling beats the holdout on form drops and KYC pending. It doesn't on MPIN or on credit line leads."
- Hostile: "Isn't that just picking the low-hanging fruit?"
- Counter: "No. The holdout is the people we never called. If calling worked, we'd beat it everywhere. We don't. So either calling has limited scope, or we're dialling the wrong segment."

**Special handling for new programs and unpublished data:**

When you have recent internal data that is not yet published or measured:
- **Distinguish "running" from "proven".** If a program launched weeks ago, say *"this is how we have designed it"* (present tense, active, defensible) rather than *"this is what we have proven"* (implies results).
- **Flag when first results arrive.** If you know when you will have real numbers ("first full read on December 14"), state it. This shows rigour and prevents follow-ups catching you claiming results you don't have.
- **Never invent measured outcomes.** If asked for results on something launched recently, the honest answer is "early to report on that" rather than inventing a baseline.
- **Identify compliance checks not yet complete.** If your design includes something that requires partner or regulatory sign-off (like timing windows), and that sign-off is in progress, say so: *"We've built to that standard and we're validating against our partner's recovery policy before the cycle starts."* This is true, concrete, and anticipates the follow-up.

Use the honest version on stage unless forced to choose. The hostile version trains you not to get blind-sided.

### Step 3: Separate public from internal figures — with a protocol

**Bucket your numbers:**
- **Public** (safe to quote on stage): published funding, card volumes, quoted market numbers, your own published posts or interviews
- **Internal only** (for reference, never aloud): monthly metrics, conversion rates, CAC, unit economics, any figure that lets a room back-calculate margins or vendor costs
- **Conditional** (safe with right context): aggregate figures that don't disclose individual vendors or cohort sizes

**Mark each category explicitly.** When on stage and asked for a number, you will not have time to reason through safety — it must already be colour-coded.

**When you have a number but cannot say it aloud:**

Never invent a rounded number to avoid giving the real one. Instead:
1. Use a plain-language version instead (shape without data): "Most people pay close to the due date" instead of "40% of payers settle in the last 4 days."
2. If pushed for the exact number and you must give it, give it and accept the follow-up risk: cite the data truthfully, then stop (do not add caveats or defences).
3. If it's a table or multi-part figure, never read the table aloud — say the headline instead: "about twelve percentage points higher" and "roughly a quarter better" rather than "11.8 points, 24% relative improvement." If pushed for exact numbers: *"I can't put our numbers on stage, but I'll tell you the methodology."*

See `domain-sensitive-answers.md` Pattern 3 for the full protocol with examples.

**The exception:** Figures you've already published are always safe to repeat, even if you wouldn't say them for the first time now.

### Step 4: Compose the cheat sheet

Build a **single-screen, scannable reference** you can hold or glance at without it looking like reading from notes. Format:

- **B-level headings** for each section
- **One sentence per claim**
- **Quoted text in full** where you want exact wording
- **Bullet-pointed evidence or cross-questions** underneath
- **Warn tags** for figures, co-panelist names, or sensitive facts
- **Follow-up lines** for the hostile questions you'll get

Make it **high-contrast and phone-sized** so you can read it at arm's length in low light. Use `.docx` or `.html`, not PDF.

**Don't script your answers.** Write them as short notes and bullet points. Reading a full script is obvious and kills presence. Memorise the structure (claim → evidence → stop), and trust the evidence to come back when you need it.

### Step 5: Time-box your segments

**For panels:**
- Opening statement: 60–90 seconds
- Each panelist turn: 60 seconds strict
- Rebuttal: 30 seconds
- Audience Q&A: 60–90 seconds per answer

**Call out the structure to the moderator before the panel starts.** "I'll aim for 60 to 90 seconds a turn — do you want to flag when I'm running long?" This makes it their job to cut you off.

### Step 6: Flag the traps

Before you walk in, list three things that could hurt you:

1. **A co-panelist's false claim** you'll hear. Script your response now: What would you say if they said it and nobody contradicted them? What's the evidence-based version?
2. **An audience member's hostile question** you'll get. Have your answer ready. The first time you think of it cannot be live.
3. **A vulnerability or stale fact** in your own story. Own it first, with texture that shows you're not naive.

If a vulnerability connects to two different answers, weave it through both so it becomes a through-line, not an isolated weakness.

### Step 7: Run through the hostile round

**Before you present, do one full run-through where every question is adversarial.** Have someone (or imagine someone) asking:

- "But didn't you try that and fail?"
- "Isn't that just marketing spin?"
- "Why should we believe you over X?"
- "What are you hiding by not saying Z?"

For each hostile question, **answer it once, then stop.** Defensiveness when pushed is a tell that you're worried. Calm, one-sentence answers to hostile questions are the gold standard.

## Specific case: Panel discussions

See `references/panel-discussions.md` for the full workflow — co-panelist dynamics, turn management, cadence-based framing, rebuttal phrasing, and when to concede vs. push back.

## Specific case: Domain-sensitive topics (fintech, compliance, collections)

See `references/domain-sensitive-answers.md` when speaking about regulated financial work, internal metrics, new programs, or compliance questions. Covers the distinction between operational design (which you can claim) and measured outcomes (which you need data for), vendor responsibility, and how to flag unproven rules without sounding tentative.

## Specific case: Moving from buyer to architect

See `references/category-defining-claims.md` when you want to elevate from "here's how we chose a vendor" to "here's what I've learned and what I'll require vendors to build next." This reframes you from someone executing tactics to someone defining what the category should become.

## Plain language discipline

See `references/plain-language-checklist.md` for a translation table of jargon-to-plain conversions, spotting compression in your own answers, and the read-aloud test to catch it before the panel.

**Key rules that apply across panels:**

1. **Know your co-panelists' incentives before you speak.** Vendor on the panel will oversell automation rates. Competitor will position for the same buyer. Customer will want you to validate their choice.
2. **One turn per question.** The urge to follow up reads as insecurity. If you didn't say it in 90 seconds, it probably wasn't that important.
3. **Concede specific facts, push back on conclusions.** "You're right the connectivity was 50% that month" (safe, specific, true) vs. defensive claims that can be checked.
4. **Rebuttals are not for proving you're right.** They're for introducing evidence the room hasn't seen yet. If the evidence doesn't change the conclusion, don't rebut.
5. **Don't name the vendor or the co-panelist when you disagree.** "I'd push back on that claim" is enough. Personal framing makes it about you, not the idea.
6. **Move from buyer to architect.** Don't just answer "here's what we do." Answer with "here's what we'll require vendors to do going forward" or "here's what we've learned and what vendors should build to." This reframes you from someone choosing a solution to someone defining what the category should be. See `references/panel-discussions.md` for the cadence-based framing example — it's the template for this move.

## Verification

- **Read the cheat sheet aloud at conversational pace.** If any answer runs over 90 seconds, cut it. If you stumble on a phrase, rewrite it.
- **Ask yourself the hostile question for each answer.** If you don't have a counter mapped, add one.
- **Check the public/internal split.** Every "don't say aloud" number should have a public equivalent you can quote instead.
- **Time your opening statement.** 70 seconds is the sweet spot.
- **Review co-panelist bios and recent talks.** If one has claimed something on stage before, expect it again and have your counter-evidence ready.
- **Read for jargon compression after the first draft.** On the first read, every sentence should be explainable to someone outside your domain. If a phrase requires unpacking (e.g., "containment rate", "loss framing"), either cut it or expand it into plain language. Compressed phrasing sounds smart to insiders and locks out everyone else. Test: read it aloud at conversational pace. If you rush the sentence or it doesn't land smoothly, it's too compressed.

## Common failure modes

| Failure | Fix |
|---------|-----|
| You're reading from your notes | Write bullet points, not paragraphs. Memorise structure, not words. |
| You fill the silence after your answer | Don't. Practice holding silence. It feels long and is actually 2 seconds. |
| Your answer is two claims, not one | Pick the one that matters most. The other is a follow-up question. |
| You hedge with I think, probably, arguably | Delete it. You're stating fact about yourself or your work. |
| Your answer uses jargon or compressed phrasing | Rewrite every sentence as if explaining to someone outside your industry. Add an extra sentence rather than compress two ideas into one. This fixes itself when you read aloud at conversational pace — if you stumble or rush, it's not plain. |
| You reference an internal metric and regret it | Pivot, don't apologise. "I can't put the exact number on stage, but what matters is the pattern." |
| A co-panelist says something false and moderator doesn't flag it | Raise your hand for rebuttal: "I'd push back only because the data shows..." Then cite evidence. |
| You didn't anticipate a question and get blindsided | Stay calm, say "That's a good question" (buys 2 seconds), then give your honest version. |
| You're describing something new (launched weeks ago, not months) | Use present tense: "This is how we've designed it", not "This is what we've proven". Separate design from results. |
| Compliance or partner sign-off is still in flight | Say so explicitly: "We've built to it, we're validating it against [partner/regulator].". Never claim a check is complete when it isn't. |
| You have one number that is internal but no public equivalent | Pivot, do not apologise: "I can't put the exact number on stage, but here's the pattern that matters..." and move to what you can cite. |
