---
name: ai-upskilling-roadmap
description: "Use for AI role transition. Run free sprint first."
version: 1.0
author: Claude Code
license: MIT
metadata:
  tags: [ai, career-transition, data-engineering, bootcamp, roadmap, hermes, gemini, llmops]
  related_skills: [interview-preparation, portable-ai-stack]
---

# AI Upskilling Roadmap

Structure an AI career transition for a data engineer (or similar hands-on technical background) transitioning into an emerging AI role. The goal is to validate the chosen path with a free, self-paced 6-week sprint BEFORE committing budget to a bootcamp or formal program.

## Scope

This skill applies when:
- The person has 2+ years of professional technical experience (data engineering, backend, analytics, platform)
- They want to move into an AI/ML/GenAI role but have low AI exposure (used ChatGPT/Claude chat only, no API work)
- They have weak hardware (8GB laptop) with a local LLM already installed
- Budget exists for training but should not be committed until a real portfolio artifact validates the choice
- They are transitioning *themselves*, not being coached by you on how *you* would do it (use `interview-preparation` if they are in a live interview)

## Always-On Rules

### No deep-dive until the landscape is mapped

When you first encounter a potential path (LLMOps, Analytics Engineer, Agentic AI, etc.), do NOT write a comprehensive tutorial on why it is great. Instead, search broadly for 5–10 alternatives in that category, compare them side-by-side (bootcamp name, duration, cost, placement claims, instructor background), and present the landscape as a table or list with one sentence per option. Only after the user picks one, or asks for depth, should you write the full 6-week curriculum.

**Why:** A glossy deep-dive on the first option anchors the user to it; they may not know other programs exist. Showing the landscape forces them to choose actively, not passively.

### Tech stack must include BOTH free local AND free cloud LLM

A weak laptop (8GB M1/M2 Air) can run a 4B quantized model locally, which teaches "how inference works at tiny scale" but is not usable for real agent/RAG/tool-calling practice — it is too slow and weak. The solution is not to tell them to buy better hardware, but to add a free cloud API (Gemini, Groq, or free tier of another provider) so they have both: local for learning about deployment/offline, cloud for learning about orchestration/agents.

**Why:** Bootcamps assume you have access to a usable LLM. Without the free cloud key, every exercise stalls. With both, they learn two distinct skills (local serving vs. cloud orchestration) which is itself valuable.

### Validate path choice via free 6-week sprint, not bootcamp enrollment

Do not recommend a paid bootcamp until the person has built and published ONE real portfolio artifact (a GitHub repo with a README, deployed demo, or documented system) using free tools in that domain. The sprint plan should be explicit (W1-W6 with daily/weekly milestones), concrete (actual courses, not abstract skills), and end with a commit-to-GitHub moment.

**Why:** Bootcamp reviews and enrollment pages lie; a 6-week free sprint shows whether the path actually excites them or if they discover they hate it on day 3. A portfolio artifact is proof they can execute, not proof they can pass a multiple-choice test.

## Procedure

### Step 1 — Map the landscape of roles (20 min)

1. Identify 3–5 emerging AI roles that fit their background (e.g., LLMOps, Agentic AI Engineer, Analytics Engineer). Start with roles that are <2 years old or have fewer than 10,000 practitioners globally — avoid crowded fields like "Data Scientist" or classical ML roles where 50,000+ people already have 5 years' experience.
2. For each role, search for **bootcamp/course offerings** (not individual tutorial videos). Collect: name, duration, cost model (upfront/ISA/pay-after-placement), placement claim (if any), instructor background (companies they worked at).
3. Compile into a single table: role name | bootcamp name | duration | cost | unique feature.
4. Present the table without commentary — let them choose which row interests them, do not anchor to the first one.

**Tool:** `web_search` with queries like `"LLMOps bootcamp" India 2026 job placement` or `"GenAI engineer course" professionals 6 months`. Check instructor LinkedIn profiles when available.

### Step 2 — Understand their actual constraints (10 min)

Ask explicitly:
- Hardware: laptop specs, RAM, GPU?
- Existing tools installed: Python, Docker, IDE?
- Already-installed LLM: which model, which provider (Ollama, llama.cpp, other)?
- Budget: is there a hard ceiling, or flexibility to spend ₹1-5L after the sprint?
- Deadline: when do they want to start the new role (3 months, 6 months, flexible)?

Do NOT assume from earlier conversation — confirm these now.

### Step 3 — Set up the free tech stack (30 min)

See `references/hermes-gemini-setup.md` for step-by-step credential setup (this avoids repeating the same setup instructions across skills). The reference covers:
- Getting free-tier Gemini API access
- Connecting it to Hermes (three options: interactive wizard, CLI, manual)
- Verifying it works
- Adding optional second provider (Groq) for multi-provider learning

Domain-specific tools to install after Gemini works:
- **All roles:** Python virtualenv with standard packages (langchain, chromadb, streamlit).
- **LLMOps:** Add observability and service-deployment packages.
- **Agentic AI:** Add orchestration frameworks (LangGraph, crewAI).
- **Analytics Engineer:** Add data warehouse and semantic-layer tools.

**Why this order:** A working cloud LLM handles 80% of practice exercises. The domain tools come later; they learn by reading them, not by using them in week 1.

### Step 4 — Design the 6-week sprint (60 min)

For the chosen role, build a week-by-week plan that:
- **Ends with a GitHub push** (portfolio artifact).
- **Includes concrete free courses** (DeepLearning.AI, Weights & Biases, or vendor-specific tutorials), not vague "learn about X".
- **Has a tool chain** that reuses what they already know (AWS pipeline engineers → MLOps tooling; Tableau → semantic layers; n8n users → LangGraph).
- **Avoids bootcamp material** in weeks 1–6 (discover it independently first).

Template structure:
- **W1:** Intro course + first hands-on (run a model call, deploy a simple script).
- **W2:** Domain-specific deep course + build something small.
- **W3:** Add observability/monitoring (the operational skill, not the ML skill).
- **W4:** Wrap it in a service or interface (Streamlit, FastAPI, dashboard).
- **W5:** Formal evaluation course + build an eval harness or metric.
- **W6:** Polish, publish to GitHub, then apply to paid bootcamps.

See `references/role-roadmaps.md` for three detailed 6-week templates (LLMOps, Agentic AI, Analytics Engineer).

### Step 5 — Monitor and pivot (ongoing, weeks 1–6)

After W1 and W3:
- Ask: Does this feel like real work or feel like a chore?
- If chore: the role may not fit. Pivot to a different role's sprint before week 4 (sunk cost is low).
- If exciting: continue through W6.

At the end of W6:
- Portfolio artifact (GitHub repo) exists and is polished.
- Bootcamp applications are submitted in parallel, with the sprint artifact as proof of engagement.
- Decision: Commit to paid track, or pivot to a different W1-W6 sprint, or move on.

## Pitfalls

### Pitfall: Anchoring to the first bootcamp option
If you present one course in depth ("This bootcamp is amazing because..."), the user assumes it is the best and does not search for others. Even if it is genuinely the best, **surface the landscape first** (5–10 alternatives as a table, one sentence each). Let them read the table, ask questions about specific rows, THEN deep-dive the one(s) they pick. This surfaces hidden options and forces active choice.

### Pitfall: Skipping LLM API setup and trying to teach with the weak local model
A 4B quantized model on 8GB RAM is slower than typing and weaker than a free API. Lessons fail when the model cannot hold a multi-turn conversation or run tool calls reliably. **Free API setup is 30 min of copy-paste; do not skip it.** Once it works, every sprint exercise is usable.

### Pitfall: Recommending a bootcamp before they build anything
A polished marketing page is not proof a bootcamp works for this person. A free 6-week sprint with a real output (GitHub repo, deployed demo, documented system) *is* proof they can execute in that domain. **Wait for the artifact.** If they finish W6 with nothing to push, that is actionable data — the path may not fit, or they need more structure than self-paced allows.

### Pitfall: Giving one generic 6-week plan for all roles
LLMOps emphasizes infrastructure/observability (W3 focus). Agentic AI emphasizes tool calling and state (W2 focus). Analytics emphasizes semantic layers and SQL (W4 focus). **Each role reuses different parts of their background.** A generic "Week 1: learn Python basics" wastes their time and misses the edge they already have. See the role-specific roadmaps in `references/role-roadmaps.md` and adapt, never reuse.

### Pitfall: Presenting portfolio work as optional
"You can learn the course and apply later" usually means nothing gets built. By W6, the learned theory disconnects from real code. **Make W6 a commit-to-GitHub milestone**, not a suggestion. The artifact is not a resume padding exercise — it is the proof that the path is viable for them before they spend time and money on a bootcamp.

## Outcome

At the end of this process:
- The person has a free, working LLM setup with a usable API for all 6 weeks.
- They have completed a 6-week self-paced sprint in a chosen AI role.
- They have published a portfolio artifact (GitHub repo, demo, documented system) proving they can execute in that domain.
- They can apply to paid bootcamps with proof of serious engagement, not just interest.
- They have discovered whether the role fits them, before committing 5 months and significant budget.
