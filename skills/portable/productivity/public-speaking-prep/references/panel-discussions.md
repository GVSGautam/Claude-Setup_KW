# Panel Discussions

Panel-specific workflow for navigating co-panelist dynamics, managing turns, and rebuttals.

## Before the panel: know the other panelists

Research each co-panelist:
- What is their company and what do they sell?
- What claims have they made in public before (LinkedIn, talks, interviews)?
- What incentive do they have to downplay a certain finding or emphasize another?
- If there's tension between your position and theirs, how will they frame it?

Example: A vendor on the panel will want to make automation rates look higher. A customer will want to validate their current choice. A competitor will want to position for the same buyer.

**Before the panel starts, brief the moderator:**

"I'll aim for 60 to 90 seconds a turn. If I'm running long, feel free to flag it. And just so you know, if someone says X on stage and I think the data shows Y, I might ask for a rebuttal turn to introduce the evidence. That OK?"

This makes it their job to cut you off, not yours to self-police. And it signals that you're prepared to engage substantively, not just dodge questions.

## During the panel: turn management

### Opening statement (60–90 seconds)

Use this to:
1. Introduce yourself and your role
2. State one unexpected thing about your position or finding (this makes you memorable)
3. Flag the frame you'll be using for the rest of the panel

Example bad:
"Hi, I'm {{YOUR_NAME}}, VP of Operations at {{COMPANY}}. We issue a regulated fintech product and we're focused on improving the customer experience through voice."
(Vanilla, could be anyone's opener.)

Example good:
"Hi, I'm {{YOUR_NAME}}, VP Operations at {{COMPANY}}. We run a regulated fintech product. What I want to flag upfront is that everything I'll say tonight is backed by a never-called holdout — a cohort we deliberately didn't reach out to, so we can measure what calling actually added. That's the frame I'll be using: not 'did we succeed', but 'did calling beat not calling'."
(Specific, positions you as the person who measures rather than claims, sets up your whole evening.)

### Each panelist turn (60 seconds strict)

**Structure: claim → evidence → stop.**

**Claim (20 seconds):** One sentence. State it clearly.

Example: "Calling is most useful where the customer is stuck and needs unblocking."

**Evidence (30 seconds):** One specific piece of data, one real example from your work, or one methodological point.

Example: "We run a never-called holdout, and calling beats the holdout on form drops and KYC pending — where the customer is trying but blocked. On MPIN not set, where the customer just got the card, the holdout converts just as well as the called arm. So calling doesn't help uniformly."

**Stop (10 seconds):** Silence. Do not add a summary, do not explain the implication, do not hedge. The evidence speaks.

**Pitfall:** You'll want to add "and that's why..." after the evidence. Don't. Silence is uncomfortable. Panelists and moderators will fill it with their own thinking. That's the goal.

### Rebuttals (30 seconds strict)

You don't have to rebut every claim. Rebut only when:
1. The claim is false or misleading enough that silence could cement it
2. You have evidence the room hasn't heard yet
3. The evidence actually changes the conclusion

**Structure: acknowledge → introduce evidence → stop.**

**Acknowledge (10 seconds):** "I'd push back on that only because..." or "That's one way to look at it, but..."

Do NOT name the co-panelist or their company. Do NOT say "That's wrong." Do NOT get heated.

**Evidence (15 seconds):** One specific counter-fact or methodological point.

Example (if a vendor claims 60–70% automation):
"The 60–70% number is usually containment — the call ended without an escalation. That's not the same as the outcome happening. If you run it against a real control, the number is much lower for most journey types."

**Stop (5 seconds):** Silence. Do not add a summary or a dig at them.

**Pitfall:** You'll want to follow up with "So [Company X] is overselling." Don't. The evidence stands.

### Audience Q&A (60–90 seconds per answer)

Audience questions often come in three flavors:

1. **Genuine technical question** ("How do you define connectivity?")
   - Answer directly, one sentence definition + one example
   - If the person is a vendor or co-panelist, they may push you on definitions; stand by your grain (unique users reached over users dialled, or whatever it is)

2. **Gotcha question** ("Isn't AI just replacing jobs?")
   - Acknowledge the concern (do NOT dismiss it as naive)
   - State your honest position
   - Connect to your actual work, not theory
   - Example: "It's a real concern. For us, the jobs we're automating are high-volume, repetitive list dialling. The jobs we're not automating are collections, lending decisions, exceptions. We've actually hired more for those roles, not fewer."

3. **Hostile question from someone in the room** ("Why should we believe you over what [Vendor X] just said?")
   - Stay calm. Do not get defensive.
   - Restate what they said, acknowledge it's one framing
   - Introduce your evidence
   - Example: "[Vendor] is probably measuring automation rate, which is a valid metric. I'm measuring effectiveness against a holdout, which is different. That's the distinction I'd draw."

## Cadence-based framing: when you call, not just whether you call

One of the strongest ways to answer the "isn't calling intrusive?" question is **operational, not conceptual**. Different campaigns have different cadences based on what the customer needs:

- **Real-time (D+0):** Form drop where the customer was filling the form and stopped halfway. Intent is already established (they started), so friction is the only question — either they didn't understand a step or something broke. Calling in the next few minutes fixes both. This does not feel intrusive because the customer was mid-task.
- **Next day (D+1):** Leads requiring one quick input (a callback number, one missed document). Customer has had one day to find or remember it.
- **Three days (D+3):** KYC pending or document submission where the customer might need two days to gather what's needed. Calling immediately is nagging someone who is doing the right thing — that's the intrusive version.

**Why this framing is powerful on stage:**

1. It is **concrete and defensible** — you can cite how each cadence was chosen, backed by what you learned about customer behavior.
2. It **separates product decision from technology decision** — the question "isn't calling intrusive" becomes "have you chosen the right timing for the right reason."
3. It **maps to regulation** (RBI limits on calling frequency and time-of-day), showing that your cadence discipline is compliance as well as courtesy.
4. It is **specific to your business**, which co-panelists and vendors cannot directly counter — they would have to explain how they handle the same decision, which forces them to either copy your logic or reveal they do not think about timing.

**Example form-drop answer (uses both cadence and the diagnostic logic):**

"Think about a form drop. The customer was filling the form and stopped halfway. What do we know? They want the product — they started. Intent is not the question. So what stopped them? Either they did not understand a question, or something was broken. Both get harder to fix the longer you wait. We call that one straight away, and it does not feel intrusive at all, because we are helping them finish something they started. That's the difference between noise and service — it's the difference between calling someone to sell them something and calling someone to help them."

This logic is yours, it's operational (not aspirational), and it closes the intrusion question by redefining it as a timing question you have already solved.

**Pitfall:** Never claim "real-time calling" on stage without verifying the actual data first. A campaign launched as real-time can unknowingly batch into two daily dumps. Always check the timestamp distribution. If you cite a timing strategy and it turns out the system did not execute that way, you lose credibility and you give co-panelists ammunition.

## Conceding vs. pushing back

**Always concede specific facts that are true and can be verified:**

- "You're right, the connectivity was 50% that month" (safe if it's true; shows you know your data)
- "That's accurate, we did run MPIN with that vendor" (safe, verifiable, specific)
- "Good catch, we were only live in 12 cities then" (safe, makes you look rigorous)

**Never concede conclusions you disagree with:**

- Do NOT say: "So calling doesn't work, as [Co-panelist] points out." (This concedes the conclusion.)
- DO say: "Connectivity was 50% that month, which was below our target, but what matters for effectiveness is what happened to conversion. And this is where the holdout matters..." (You concede the fact, but reframe what it means.)

**Pitfall:** You'll be tempted to build your credibility by conceding points you don't actually believe. Concede facts, not framings.

## What to never do on a panel

1. **Don't name a vendor or co-panelist when criticizing a claim.** Say "I'd push back on that claim" not "I'd push back on what [vendor] said." The moment you name them, it becomes personal rather than professional.
2. **Don't get baited into a debate.** If a co-panelist wants to argue, give them one clear rebuttal and then answer the next moderator question. You don't win a debate on stage; you win by looking like the adult.
3. **Don't volunteer internal metrics.** You will regret every internal number you say. If asked, say "I can't put the exact number on stage, but here's the pattern..." and pivot to what you can say.
4. **Don't excuse, explain, or add caveats after your answer.** The urge to add "But what that really means is..." or "To be fair, the reason we didn't..." makes you sound defensive. Answer, then stop.
5. **Don't engage with follow-ups during your turn.** If a co-panelist or the moderator starts to push you mid-answer, say "That's a good question, but let me finish this point first, and then we can come back to it." This is not rude; it's managing your airtime.

## After the panel

If you said something you regret or misstated a fact:
- Do NOT send a DM to the co-panelist or moderator trying to "clarify."
- Do NOT post on social media "Actually, what I meant to say was..."
- If it was important enough to matter, it will come up again and you can correct it then.
- If it was a minor stumble, moving on is usually the right call.

If a co-panelist made a false claim and you didn't catch it in the moment:
- Do NOT send them a correction email afterwards. It signals that you were bothered.
- If the topic comes up in a future forum, correct it then with evidence.
- If it's material and you have a reason to follow up (you're on the same stage again, they're a vendor you're evaluating), send it once to the relevant stakeholder (your CFO, your PM), not to them.
