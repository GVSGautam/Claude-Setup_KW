---
name: ticketing-funnel-teardown
description: Use when mapping e-ticket funnels. Find design friction.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [competitive-analysis, product-teardown, conversion-funnel, e-commerce]
    related_skills: [web-app-surface-mapping, dogfood, blocked-page-recovery]
---

# Ticketing funnel teardown

Map the customer journey from landing to ticket purchase on a live ticketing platform.
Identify design decisions that create friction, feature gaps, and product-market fit risks.

## When to use

- Competitive analysis of ticket platforms (TKTS, TodayTix, Headout, Ticketmaster, Eventbrite).
- Root-cause analysis of a ticketing conversion loss (Q1 problem identification phase).
- Product teardown before writing a business case or strategy question.

## Procedure

### Step 1 — Map the **L-tier structure**

Start from the domain root and walk to a show page. Record the depth and naming:
- **L1**: Home, search, region/city landing
- **L2**: Category (genre, date range, venue type, price tier) → what filters exist?
- **L3**: Individual show/event → editorial (reviews, description, timing, policy)
- **L4**: Date/time/seat selection → first real price appears
- **L5**: Guest details & payment

**Record:** At what level does each **control** first appear?
- Date picker (calendar, text input, preset "today", "this week")?
- Price (anchor "from £X" or real per-date)?
- Venue/seat selection?
- Quantity?

**Key question:** Can a customer express intent ("I'm free Friday 15–17 March") before committing to a show title? Or must they always pick the show first?

### Step 2 — Browser walk of category page (L2)

Open category/filter page (e.g., `headout.com/london-theatre-tickets-c-167`). Do NOT scroll past initial load.

```bash
# In browser console or via browser_exec:
js("(() => {
  const h=[];
  document.querySelectorAll('button,select,[role=button],[role=tab]')
    .forEach(e => {
      const t = (e.innerText||e.getAttribute('aria-label')||'').trim();
      if(t && t.length<45) h.push(t);
    });
  return [...new Set(h)].slice(0,40).join(' | ');
})()")
```

List all:
- Filter buttons (genre, price, rating, date, venue)
- Sort options (popularity, price, rating, date)
- Pagination or "load more"
- Any "today" / "this weekend" / "trending" shortcut

**Record:** If you see NO date control on L2, this is **the first friction point** — the product forces show-led (not date-led) discovery. Count this as a design decision.

### Step 3 — L3 show page: what is editorial vs. CTA

Click through to any show. Record:
- H1/H2 headings (story, reviews, policy, timing)
- Number of CTAs ("Check availability", "Book now", "Add to cart")
- Pricing displays ("from £X", a range, or "starting at")

**Key observation:** If there is only ONE CTA button and no inline date/time/price selector, the funnel forces a commit-then-reveal pattern. L3 is editorial-only; L4 opens the picker.

### Step 4 — Browser walk L4: date/time/seat widget

Click the main CTA. Wait for the booking widget to render (5–8 sec).

```javascript
// Detect what appeared:
js("(() => {
  const h=[];
  document.querySelectorAll('*').forEach(e => {
    if(e.children.length) return;
    const t = (e.innerText||'').trim();
    if(t && t.length<70 && /date|calendar|seat|select|time|pm|am|stall|circle|balcony|band|premium|standard|restricted|guest|adult|child|quantity|total|proceed|book now/i.test(t)) 
      h.push(t);
  });
  return [...new Set(h)].slice(0,50).join(' | ');
})()")
```

Record what appears first:
- **Calendar**: One month, two months, or a list? Prices per date? Sold-out dates greyed out?
- **Time picker**: Dropdown, radio buttons, or implicit (one show time per day)?
- **Seat/ticket tier selector**: Stalls, circle, balcony, premium, standard? Or generic "best available"?
- **Quantity**: Guest count selector visible?
- **Total price**: Shown before checkout?

**Friction check:** 
- If a date picker opens but cells aren't standard buttons (e.g. custom divs with data-driven click handlers), clicks may fail in automated testing. Note this.
- If per-date prices appear here for the first time, record the range you see (e.g. £6.3K–£12.4K vs. L2 anchor "from £6.25").
- If seat selection is missing, record it — this is a feature gap vs. competitors (Ticketmaster, SeatPlan, TodayTix all show seat maps).

### Step 5 — Advance one step (pick a date)

Select a date from the calendar. Wait 6–8 sec.

**Record what appears next:**
- Does the page navigate (new URL) or render inline?
- If inline: does a new section appear (time picker, seat map, guest details) or is the same calendar replaced?
- If a seat map appears: how many seats visible? Can you see view-from-seat photos, or only a 2D grid with row/section labels?
- If a "best available" or tier selector appears: how many tiers are there? Are prices shown per tier?

**Do NOT proceed to payment.** Take a screenshot of this state to verify it rendered as intended.

### Step 6 — Document the **L4 → L5 boundary**

The exact spot where the buyer must leave the ticket-selection view and enter guest details:
- Is it a "Continue", "Add to cart", "Book now" button?
- Does the site ask for email/name before confirming the ticket choice?
- Can the buyer review their entire selection (dates, tiers, quantity, total price) before entering payment details?

## Analysis: Turn observations into findings

### Friction points to flag

1. **Show-led vs. date-led discovery**: If L2 has no date filter, the funnel forces customers to commit to a show title before expressing when they're free. This inverts the natural intent ("I'm free Friday") and increases cognitive load.
   - **Q1 signal**: Large Session → Select Page drop (45–50%) often correlates with this design.

2. **Anchor-price mismatch**: If L2 shows "from £X" but L4 reveals a 2–3× range per date, buyers discover real pricing too late. They may abandon when the actual cost (peak date, premium seat) appears.
   - **Q1 signal**: Large Select Page → Checkout drop (25–35%) often correlates.

3. **Missing date-of-sale/rush/lottery entry**: If the site has no "today", "this weekend", or same-day filter, it misses the last-minute buyer (22–26% of theatre revenue in London). Competitors (TKTS, TodayTix) own this via dedicated rushes and daily lotteries.
   - **Q1 signal**: Same-day bookings collapsed (from 22.6% to 12.7% → -44%).

4. **No seat selection**: If the buyer never sees a seat map or view-from-seat photo, the site competes on price only, not experience. This weakens upsell to premium sections.
   - **Q1 signal**: Premium tier revenue flat or declining, volume concentrated in budget tiers.

5. **Calendar UX**: If date cells are non-standard elements (divs instead of buttons), clicks may fail or feel unresponsive. Users abandon thinking the site is broken.
   - **Q1 signal**: Low click-through on date pickers despite visible calendar.

## Pitfalls

- **Assume a missing control is intentional, not broken.** A missing date picker on L2 is a product decision, not a bug. State it as "the design does not support date-led discovery" and connect it to the Q1 metric (Session → Select drop).
- **Do not click through to payment.** Collect screenshots and observations of L4, then stop. Proceeding to guest details or payment may trigger analytics alerts or rate-limiting.
- **Date-of-visit matters.** If a date appears "sold out" (greyed out) on the live site, it may be legitimately unavailable, or it may be a data freshness issue. Record the observation but do not infer "no inventory" from one visit.
- **Competitor comparisons must be explicit.** When you note that Competitor X has feature Y and your target platform does not, cite what you observed on Competitor X's L4, not what their marketing says they have.
- **Record the control path, not the user emotion.** "The date picker is confusing" is interpretation. "The calendar opens inline on L3 instead of navigating to L4, and date cells render as divs instead of buttons" is observation. The analysis (friction) is then derivable.

## Examples

### Example 1: Show-led design

**Observation:**
- L1: City landing (London)
- L2: Genre grid (Musicals, Plays, Kids, Immersive) — NO date filter, NO "Today", NO "This weekend"
- L3: Show page (editorial, one "Check availability" button)
- L4: Inline calendar opens; first time the user can express "I'm free on the 15th"

**Finding:** The funnel is **show-led, not date-led**. A user who searches "theatre tickets for Friday" lands on a city page with no way to filter by date, forcing them to either (a) already know a show they want, or (b) browse all shows and then narrow by date. This adds friction for the "I'm free on X date" user.

**Q1 connection:** Session → Select Page drop of 45% suggests many landing-page visitors do not find a show relevant to their date/interests within the first few clicks.

### Example 2: Anchor-price mismatch

**Observation:**
- L2 shows: "Mamma Mia! from £21.88"
- L4 real prices: £21.88 (Tue 2 Dec), £43.75 (Fri 5 Dec), £6.3K (Sat 7 Dec)

**Finding:** The "from" anchor (£21.88) is real but only for one date. 70% of date/time combos are 2–10× higher. A buyer clicking the card expecting £21.88 discovers the actual price only after navigating to L4.

**Q1 connection:** Select Page → Checkout drop of 32% correlates with this price-discovery delay. Buyers commit to a show, open the date picker, see the premium-date pricing, and leave.

## Lessons

- **Inability to reach L5 (checkout state) may mean the interactive widget is built with non-standard controls.** If browser_exec clicks on date cells fail silently, the cells are likely custom divs, not buttons. Verify with vision_analyze instead, then note it as a UX friction point.
- **Calendar data freshness affects reproducibility.** Run the walk-through once; a second run may show different availability/pricing (last-minute sellouts, dynamic pricing). Record one observation and move on.
- **"From" anchors on L2 are rarely the market price.** The range (actual observed on L4) is 2–8× the "from" on 60+ percent of date/tier combinations. Report this as an expectation gap, not a bug.

