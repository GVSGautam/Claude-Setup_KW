---
name: travel-itinerary-siem-reap-planning
title: Plan Siem Reap trip itinerary
description: Rebuild trip into grid format using research constraints.
last_updated: 2026-12-05
---

# Siem Reap Trip Itinerary Planning

## When to Use

Use when rebuilding a Siem Reap trip itinerary into the grid format, reconciling user choices (dates, pass type, tours) with published research findings, and making day-by-day recommendations.

## Context

Siem Reap has rich research on:
- 60+ places with opening hours, durations, planning tips, and cost (all in `/experiments/siem-reap/gen_places.py`)
- Phare circus show schedule by date/day-of-week
- Venue closures by day of week
- One-way road timing (Kulen summit)
- Visitor cap fills (Phnom Bakheng 300 people by 3:30–4pm in peak season)
- Angkor pass rules and the 4:45pm same-evening entry rule
- Guides and tour operators (Klook, Headout, Viator) with stated durations
- Overnight constraints (early sunrise pickups 4:30am, need recovery)

## Procedure

### 1. Collect user input and date range

- Dates of arrival and departure
- Flight times (especially morning departure, which limits the final day)
- Booked tours (operator, date, start time, duration, what's included)
- Tentative places from user's sheet
- Pass decision (1-day vs 3-day) — may be pending
- Preference: guided tours or independent, big day trips or not

### 2. Load research and surface conflicts

Check user's dates against these decision points:

**Phare timing (every trip should include it once):**
- Thu–Sat: 8pm show only
- Sun: 5pm matinee, 8pm show (5pm is better if next morning is 4:30am)
- Wed: 5pm matinee only
- Mon: Closed all day
- Dec 1–11: Khmer Angkor Village (family-friendly); Dec 12–21: White Gold; Dec 22–31: Sokha (the heaviest one, about surviving Khmer Rouge)
- Book a week ahead in December (sells out)
- Section B ($28) is "best value" — unreserved middle section, full view. Arrive by 7:30pm.

**Venue and site closures:**
- Art Center Night Market: closed Sundays
- Cuisine Wat Damnak (tasting menu): closed Sundays, books 1–2 weeks ahead
- Phare: closed Mondays
- Kulen summit road: one-way by time — up before ~10:30am, down only after ~noon. Commit early or not at all. $20 cash, requires car (tuk-tuk not allowed)
- Phnom Bakheng: cap 300 people, fills by 3:30–4pm in peak season (Dec). Be at bottom by 3:45pm or miss it. Pre Rup is the queue-free alternative.

**Big day trips and their time costs:**
- Klook Angkor sunrise tour (4:30am pickup, countryside included): ~8–10 hours
- Outer temple loop (Grand Circuit): ~8.5 hours, $23–28 tuk-tuk or $27–60 van + guide, plus pass
- Banteay Srei + outer loop backcount tour: ~9 hours total, $23–$28
- Kulen + Beng Mealea + Banteay Srei (full day): ~10 hours, $95
- Tonle Sap floating village (afternoon/sunset start): ~3–6.5 hours depending on village; Dec water is falling so Kompong Khleang (3.5h duration, works at any level) is safer than Kompong Phluk (2.75h, needs high water)

**Angkor pass economics (as of Dec 2026):**
- 1-day: $37
- 3-day: $62 (non-consecutive, valid 10 days)
- 7-day: $72
- **The 4:45pm rule**: Buy a pass dated for tomorrow after 4:45pm = get same evening free entry PLUS full next day. Only applies to 1-day passes; check if 3-day 4:45pm rule exists (unknown).
- If only one day uses the pass, buy 1-day; if two or more days go to Angkor temples, buy 3-day.

**Other constraints:**
- Sunrise is ~6:20am in late December (not 5:30am as older guides say)
- Cooking class: morning version (includes market walk, better half) vs afternoon
- Street food tour: evening only, books up in December
- Apsara dinner show: 7:30pm start, sold in December
- 4:30am Klook pickup = need to be in bed by ~9pm the night before

### 3. Identify the structural fork

The choice that changes everything: **temple coverage**.

- **Option A: Outer loop + Banteay Srei** (Grand Circuit, ~8.5h). Quieter, shorter drive, best carvings. Use 3-day pass ($62). Requires 1+ full day.
- **Option B: Kulen + Beng Mealea + Banteay Srei** (full package tour, ~10h). Waterfall, dry-season weakness, weekend crowds, one-way road timing. Use 3-day pass ($62). Requires 1+ full day.
- **Option C: Sunrise tour only, skip outer temples.** Use 1-day pass ($37). Frees up days 3–4 for town, food, massage, Apsara.

If user is undecided, lay it out as "Option A costs this in time, Option B costs this, let's see how they fit into 4 days".

### 4. Map dates → day themes and place structural incompatibilities

Fill in as a table showing:
- Date and day of week
- Fixed commitments (tour/flight)
- Available themes
- Conflicts (closures, timing gates, rest needs)

### 5. Load conflict-specific research

For each structural choice, extract from `gen_places.py` the places and their tips. Highlight date-specific constraints (Kulen 10:30am gate, Phnom Bakheng 3:30pm fill, Banteay Srei 7:30–8am arrival).

### 6. Present the structural choice

For each option, state:
- What it covers
- How many full days it needs
- Pass cost and consequence
- Day(s) it occupies
- One-line recommendation (and why)

### 7. Fill the grid once structural choice is made

Once the user picks, build the day-by-day grid with time bands (Morning / Noon / Post Lunch / Before Sunset / Evening / Night) and days. Side columns hold unscheduled reference (Places to cover, Eateries, Food to try).

**Principles:**
- One theme per day (stated)
- Clock times only where something forces them (Phare 8pm, Klook 4:30am, show time, booking slot)
- Soft bands are the primary structure. Traveller fills them with stops, not vice versa.
- 8–10 active hours per day including travel and meal breaks. Stop count falls out of stop durations, not fixed in advance.
- One day trips (Kulen, Tonle Sap) occupy 7am–6pm or 1pm–8pm bands depending on direction.
- Recovery day after 4:30am pickup: afternoon is light/indoor (massage, café, museum), not temples.

### 8. Finalise and note next steps

Check:
- Phare booking is a week ahead, with Section B recommended
- Angkor pass is bought online before tour day (to skip ticket office at 4:45am)
- Tour operator start time is confirmed
- 21st departure time is known (affects Day 4 structure)
- Food tours, cooking class, Apsara are booked in advance (they sell out)

## Pitfalls

**Phare show timing is date-specific, not day-generic.** Thurs = 8pm. Sun = 5pm option (better for 4:30am next day). Don't recommend Phare without checking which production runs on that date and whether user has a 4:30am alarm the next morning — that changes the section and time choice entirely. The "best value" is Section B for someone who can arrive by 7:30pm, not for someone arriving at 7:50pm.

**Venue closures are day-of-week, not date-fixed.** Art Center Night Market closed Sundays means it's unavailable if that day is a Sunday. Check your calendar projection against actual day-of-week. A place that "seems like a good evening activity" can be excluded entirely by the closure.

**One-way road timing (Kulen) is a commitment decision, not a scheduling preference.** "Arrive by 10:30am or don't go" is a gate that decides whether Kulen happens at all. If the user has a 4:30am pickup on Day 2 and doesn't wake until 8am Day 3, Kulen is structurally impossible Day 3 without a later half-day option. Flag this as a fork before filling it into the grid.

**Big day trips (Kulen, Beng Mealea, outer temples) are full-day commitments.** An 8–10 hour day does not leave room for another major activity that evening. When a user proposes "outer temples in the morning, Phare 8pm" on the same day, the math doesn't work: tour ends 2–4pm, Phare needs 2–3 hours food/arrival/seating time, results in 10–11 hour day. Surface this conflict explicitly — "If we do outer temples, the day ends around 4pm and Phare that night is tight. Better to move Phare to a different day." Never silently drop one activity.

**The 4:45pm pass rule is 1-day pass only (unclear for 3-day).** An FAQ states it applies when buying a 1-day pass for the next day after 4:45pm. The rule doesn't appear in published materials for the 3-day pass. If a user is on the edge between 1-day and 3-day passes, check the rule with the Angkor Enterprise FAQ before promising it as a time-saver.

**Phare sells out in December.** Book a week ahead, full stop. If the user waits until 2–3 days before, all sections can be gone.

**Outdoor activity in December is dry but crowded.** Phnom Bakheng's 300-person cap fills by 3:30–4pm. Kulen has weekend families. No amount of route optimisation fixes this — it's a date + day-of-week fact. Surface it as "peak season effect" when it appears.
