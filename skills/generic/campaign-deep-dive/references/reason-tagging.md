# Tagging agent/contact notes — the traps

## 1. Outcome-adjacent tags masquerade as reasons

A keyword that can only appear **after** the user passed a step measures progress, not
persuasion. At an early funnel step, tags like these are definitional and will score
unrealistically high:

- eligibility rejection (the policy only runs post-step)
- a later step's name mentioned (e.g. "pincode", "employment type")

Exclude them or grey them out with the reason stated. An earlier version of an analysis that
ranked them as top converters was meaningless.

**Test**: ask "could this note exist if the user had NOT passed the step?" If no, it is an
outcome. **Verify by reading the notes**: a tag that looked like a strong reason at a far
above-control rate may, on spot-checking 50 raw notes, turn out to fire on users who had
already succeeded at the step in question and were stuck on a *later* one — a post-success
friction, not a pre-conversion objection. Flag it contaminated in place rather than deleting
it; the reader needs to know why it ranks so high.

## 2. Never name a bucket after its rarest member

A bucket like "document unavailable (type A/type B)" can hold hundreds of users whose actual
composition is overwhelmingly a different, earlier-stage document type, with only a handful
matching the rarer, later-stage type named in the bucket label. If the rare keyword
represents a later-stage requirement (e.g. income verification, which sits after an earlier
step), its mere presence at the earlier step is the signal that something is wrong. Always
break a bucket down by matched keyword before labelling it.

Split correctly into, e.g., **ID proof** (registration-stage) and **income documents**
(post-progress-stage) as two separate buckets rather than one blended one.

A domain expert spotting "why is that step here?" is usually spotting a tagging bug. Chase
it before defending the number.

## 3. Negative lookahead on overloaded words

A substring match like `rejec` catches both "application rejected" (eligibility) and "call
rejected" (telephony, meaning the customer declined the call itself). Use a negative
lookahead or exclusion filter, e.g. `note RLIKE 'rejec' AND note NOT RLIKE 'call rejec'`.

## 4. Step attribution inherits the source's staleness

Step = where the user was when contacted, derived from step-completion timestamps. If those
timestamps come from a truncated snapshot, users who HAVE progressed look like they have
not, and late-stage notes get attributed to an earlier step. Derive step boundaries from
live timestamps.

## 5. Conversion at a step defined by that step's own timestamp is circular

If step 2 is "contacted after step A, before step B", then by construction almost nobody in
step 2 has reached step B. Report the **distribution** at such steps and say plainly why
there is no conversion column. Do not rank on an artefact.

## 6. A backend "verdict" event is not a user-facing screen

An event that looks like "user was rejected here" can actually be a backend eligibility
verdict **re-emitted on every step submission** — several times per user on average, up to
dozens, sometimes in the same second as an unrelated step submission.

Illustrative real sequence from such data:

```
16:47:16  <verdict event>
16:47:38  <next step submit>      (22s later)
16:47:47  <step after that>       (9s later)
```

Nobody reads a rejection screen and submits the next step 22 seconds later.

**Consequences:**

- Never use a backend-verdict event timestamp to order a user's journey, or to split
  "rejected here" from "rejected earlier". That distinction is an artefact of when the
  repeated event happened to fire.
- A binary "was this user ever flagged?" IS valid, and is enough for the useful split:
  progressed / flagged ineligible / genuine drop-off.
- Before claiming a user saw anything, search for a user-facing event (grep the event list
  for screen/view/shown variants). If only the backend verdict event exists, the moment of
  notification is **unmeasurable** — say so rather than narrating it.

**Smell test that catches this**: if your story requires a human to act within seconds of
being told bad news, the event is probably not what you think. A domain expert will spot it
instantly ("if they were rejected, that screen would never come") — check before defending.

## 7. The stable finding (a pattern worth watching for, not a fixed number)

Across repeated instances of this kind of analysis, a recurring shape appears: **an
objection converts, a refusal does not.**

| Tag category | Typical direction vs control |
|---|---|
| Technical/product issue | Converts well above control — the customer is mid-journey and stuck |
| Charges/fees raised | Converts above control — an objection means engagement |
| ID/document friction | Converts above control |
| Confusion/needs guidance | Converts above control |
| Deferral ("will do it myself") | Converts modestly above control |
| Language barrier | Converts below control — usually a list-build/targeting failure, not a decision |
| Flat refusal | Converts below control — contacting these customers is worse than leaving them alone |

Customers who raise a specific obstacle tend to convert multiples above control. Flat
refusals tend to convert below never-contacting — i.e. dialling them can be worse than
leaving them alone. A language-barrier cluster is usually a targeting/list-build failure,
not a customer decision, and should be routed out at list-build time rather than treated as
a persuasion problem.
