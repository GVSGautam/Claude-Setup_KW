---
name: video-rendering-setup
description: Gautam renders AI video on a separate Claude account with Higgsfield access; this account writes the spec, not the render
metadata:
  type: project
---

Gautam has **Higgsfield access on a separate Claude account** and renders AI video
there. Work done in this account should therefore end at a **prompt-ready spec**, not
a finished render.

**Why:** splitting the work this way means the deliverable is a document someone else
(or another Claude session) executes from, so it has to stand alone — no "as we
discussed", every prompt complete and copy-pasteable.

**How to apply:** for video work, write shot lists with the generation prompt, camera
preset and audio note per shot. Always tag which shots are AI-generated vs composited —
**AI video models cannot render legible text**, so any shot with words must be motion
graphics (Remotion/AE) over a generated plate, and every generation prompt should end
with `no text, no watermark`. First worked example: `~/Projects/nityaveda-reveal/SCRIPT.md`.
