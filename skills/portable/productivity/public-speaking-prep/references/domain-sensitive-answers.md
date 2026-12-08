# Domain-Sensitive Answers: Fintech, Collections, and Regulatory Topics

When speaking on stage about domain-specific work (payments, collections, lending, compliance), answers have tighter constraints than general product work. This reference covers how to handle sensitive topics — regulatory ambiguity, internal data, vendor responsibility, and customer impact — without sounding evasive.

## Pattern 1: Operational rules vs. outcomes

**The difference matters enormously on stage.**

An operational rule is something you have designed and can describe: "Every message ends with 'ignore this if you have already paid'." This is defensible because it describes a choice you made.

An outcome is something you have measured: "Calling reduced our MPIN setup time by 15%." This requires real data and comparison (usually a holdout or control).

**Common mistake:** Describing a new program as if it has outcomes when it doesn't have any yet.

Program launch timeline:
- **Week 0–2:** Design phase. Say nothing on stage. Wait for live customers.
- **Week 2–8:** Early live, small cohort. This is the "design" phase. When you speak: *"This is how we've designed it."* You can describe the operational rules, the reasoning, the customer journey. You cannot cite results.
- **Week 8–12:** Live across full cohort, measurement underway. Early read might show something; still moving. When you speak: *"Early reads suggest..."* Acknowledge you don't have the full cycle yet.
- **Week 12+:** Full measurement cycle done, holdout data available. Only NOW can you say *"Calling beats the holdout because..."*

**The honest version of a new program:**

Not: "We've started collections calling and it's working great." (Implies results without data.)

But: "We've started collections calling as of [month]. The way we've designed it is [operational rules]. We'll have a full measurement read in [timeline]." (Design + timeline, no claim about outcomes.)

## Pattern 2: Vendor responsibility and your responsibility

When a fintech or regulated entity partners with a vendor (a calling platform, an AI vendor, a collections vendor):

- **You own the responsibility** for what gets said on your behalf, regardless of who said it.
- **The vendor's terms describe what they promise**, but your compliance obligation does not change because of their contract.
- **You must audit the vendor's output**, not trust their claims about what they built.

**How to frame this on stage:**

Bad: "We use [Vendor X]'s AI for calling. They make sure the calls are compliant."
(This suggests the vendor owns the compliance. It doesn't work that way.)

Good: "Every call we make is our responsibility. We work with [Vendor X] on the platform, but we audit the calls ourselves — the content, the timing, the outcomes. That's not something you can delegate."

**When a compliance check is not done yet:**

If your design requires validation against a partner's policy or a regulator's rules, and that validation is in progress:

Do NOT say: "Our calls comply with [Partner] policy." (This claims something you haven't verified.)

Do say: "We've built to [Partner]'s stated rules and we're validating our actual execution against their policy before the cycle goes live. It's the conversation we're having with them right now." (This is true, it's concrete, it shows rigour.)

## Pattern 3: Internal metrics vs. public equivalents

You will often know three versions of a number:

1. **The raw internal metric** (e.g., "40% of people pay in the last 4 days before the due date") — powerful but internal, can be used to back-calculate customer segments or behavior
2. **A public equivalent** (e.g., "most people pay close to the due date") — the same insight, no number that exposes internals
3. **A competitor's inflated metric** (e.g., vendor claims "60–70% automation") — claims you have read on stage

When asked for a number on stage, your options in order:

1. Use the public equivalent (the safest option)
2. If pushed, use the internal number and accept the downside (someone may ask follow-ups about sample size, cohort, timing)
3. Never invent a number to avoid giving the first two

**Example:**

Q: "What % of customers pay before the due date vs. near it?"

A1 (best): "Most people pay close to the due date, which is why the tone can stay calm right up to it. That behavior is normal." (Shape without data.)

A2 (acceptable if pushed): "In our data, about 40% of payers settle in the last 4 days. The distribution is heavily weighted to the last week." (Number given, but now they know something about payment concentration.)

A3 (never): "I'd say around 50% based on what I've seen." (Making up a number.)

## Pattern 4: Distinguishing design from results when programs are new

You're running collections calling. It's been live for 6 weeks on part of your customer base. A panelist asks: *"And what results are you seeing from collections calling?"*

**Three wrong answers:**

1. "It's working great." (Vague, no data, sounds like marketing.)
2. "We're seeing a 25% improvement in collections." (Made-up number, or extrapolated from 6 weeks of one campaign.)
3. "We haven't measured it yet." (Sounds like you don't know what you're doing.)

**Right answer:**

"It's running now, and we've designed the program around a specific principle — the tone moves with the calendar, not with how much we want the money. So day one past due is calm and factual. Day fifteen is firm. The script is different at every stage. We'll have our first full measurement read in [date]. What I can tell you now is what we decided to build and why." (Then describe the operational rules.)

This is honest (you don't have results yet), credible (you have clear design principles), and it invites the follow-up on the right question (the design, not fake numbers).

## Pattern 5: When you name an internal rule that is new or unproven

You're designing for the first time something that is not yet industry standard:

- "Every message ends with 'ignore this if you have already paid'" (new, helps customers)
- "We validate every call's compliance against our partner's recovery policy before it ships" (new for you, rigorous)
- "Collections messages are only sent 8 AM to 7 PM" (rule you've built, now validating against RBI)

**How to present without sounding tentative:**

Bad: "We're trying to make sure every message says..." (Sounds like you haven't decided.)

Good: "Every message we send ends with 'ignore this if you have already paid', because sometimes they have and our systems are the thing that's behind, not the customer." (Declarative, shows the reasoning.)

**If the rule is still being validated:**

Don't say: "We follow this rule." (If you're not enforcing it yet.)

Do say: "We've built in this rule [reason] and we're confirming it against [partner/regulator] before the cycle launches." (Honest about where you are.)

## Pattern 7: Feedback loops and vendor requirements (self-improvement as a claimed advantage)

When you have built a feedback mechanism into your program (quality audits, clustering of failures, automated testing), and you want to claim it as a category differentiator on stage:

**Common mistake:** Saying "our system self-improves" without explaining what that means. This sounds like marketing.

**What to do instead:** Break down self-improvement into five concrete operational mechanisms. This transforms a vague claim into a standard you are setting for vendors.

**The five mechanisms (in this order):**

1. **Detection:** The system knows when it failed without being told. Not just "the call ended." The customer repeated themselves (misunderstood), asked something the bot couldn't answer, got audibly annoyed, or the bot was unconfident. All detectable in the transcript. All invisible to current systems.

2. **Clustering:** Group failures by root cause instead of listing them one-by-one. "Four hundred calls stuck on the same question" is one problem, not four hundred. The system should rank problems by frequency and cost.

3. **Proposal:** When a pattern emerges, the system proposes a fix (a reworded explanation, a better objection handle, reordered questions) rather than just surfacing the problem. Your team approves a change, doesn't discover the need for one.

4. **Testing:** New scripts run against old scripts on a slice of live traffic, with real comparison, before they're declared better. This is not "reads better so it is better" — this is measurement.

5. **Routing:** The system knows what it may ship alone vs. what needs a human. Rewording an explanation? Ship it. Anything touching a fee, a bureau report, or a commitment? Stop for approval. The system has to know which is which.

**How to present this on stage:**

"Right now, quality control in this space is people pulling fifty recordings at random and editing scripts by hand. That moves at the speed of whoever has time to listen. What I'm asking vendors for is a loop that closes itself — it knows when it failed, it groups those failures, it proposes the fix, it tests before trusting, and it knows which changes it can ship on its own and which ones need a human. So the question I'm asking is not 'how good is your bot on day one', but 'show me what your system learned last month, and show me it learned it without one of my people telling it.'"

This reframes you from "we want better quality" to "here's what a next-generation vendor should look like."

**Pitfall:** Don't claim these five things are running if they're not. If you have done three of them and are building the other two, say so: "We've built detection, clustering, and proposal. We're currently testing before shipping. And routing — where we know what's safe to ship alone — that's the next piece." This shows rigour without overreaching.

**The strategic version:** When a co-panelist (vendor or competitor) claims their system improves itself, ask: "Can you show me detection without human input, the clustering, the proposed fix, the testing cycle?" They usually can't answer this in the moment. If they can, they're ahead and you've found your benchmark.
