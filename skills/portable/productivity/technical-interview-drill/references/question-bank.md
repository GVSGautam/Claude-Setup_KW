# Question bank — lateral Data Engineer (AWS)

Distilled from real reported interviews. Full sourcing with inline links lives in
`02 Projects/Personal/Career/Mock Interview Bot/research/data-engineer-questions.md`
(~55 sourced questions) and `experience-cross-questioning.md`.

**Use these as chain openers, not as a checklist to read out.** Every one should be followed
down with the five-move chain in SKILL.md. One question walked four levels deep beats six asked
once.

Where a question is marked *(constructed)* it was built from documented service behaviour
because no real reported question was found. Say so when you ask it.

---

## 1. Resume deep-dive — the near-universal opener

- Walk me through a pipeline you built end to end. Where does the data come from, and who
  consumes it at the other end?
- Which part of that did you personally build, and which part existed before you?
- What was the hardest bug you hit in it? How did you find it?
- If you rebuilt it today, what would you change?
- What broke in production, and what did you change so it stopped happening?

This is where most of the session's value is. Do not rush to the technical round.

## 2. Glue, S3, Lambda

- Glue job ran fine for months, now takes 4x longer, same data volume. Walk me through what you
  check.
- Why Glue over EMR, or over a Lambda doing the same transform? What made the call?
- A Lambda in your pipeline times out at 15 minutes. What are your options? *(constructed)*
- How do you handle schema drift in incoming S3 files?
- What file format do you land data in, and why? What would change your answer?
- How do you partition in S3, and what happens when you get the partition key wrong?
- Glue bookmarks — have you used them? What happens on a failed run? *(constructed)*

## 3. Redshift, Athena, modelling

- Star or snowflake for this case, and why?
- Explain how you'd implement SCD Type 2. When would Type 1 be the better call?
- How do you pick DISTKEY and SORTKEY? What goes wrong with a bad DISTKEY?
- A dashboard query that took 2 seconds now takes 40. Where do you look?
- Athena or Redshift for a given workload — which, and what makes you switch?
- How do you handle late-arriving data in a warehouse load?

## 4. PySpark — near-universal at 2+ years

- Your job is slow and one task takes 10x longer than the rest. What is happening and what do
  you do about it?
- repartition vs coalesce — when each, and what is the cost?
- What is a broadcast join, when does it help, and when does it blow up?
- Your job keeps spilling to disk. Walk me through the diagnosis.
- How do you handle a skewed join key in practice?
- Explain lazy evaluation in terms of something that bit you.

Note the framing: *symptom first, concept second*. "What is a broadcast join" is a campus
question; "this join is spilling, walk me through it" is the lateral version.

## 5. SQL — the heaviest-weighted topic everywhere

Expect to write it out, often without an editor.

- Second-highest salary per department.
- Deduplicate a table keeping the most recent row per key.
- Running total / month-over-month change using window functions.
- Find gaps in a sequence of dates per user.
- Self-join on a transactions table to find consecutive events.
- Why is this query slow, and what would you change? (Give them a query with a function wrapped
  around an indexed column.) *(constructed)*

Follow every one with "what does this do on 500 million rows?"

## 6. Python

- Parse this nested JSON into rows. What breaks when a key is missing?
- How do you use boto3 to move/list objects, and how do you handle pagination? *(constructed)*
- List vs tuple vs set — where does the choice actually matter in your pipelines?
- How do you test a transformation function? What do you mock?

## 7. Pipeline design (scope to one component)

- Design the ingestion for a daily 50GB vendor drop into a warehouse. Walk me through it.
- Same pipeline, but the business now wants it near-real-time. What changes, and what does it
  cost?
- How do you make a pipeline idempotent? What does a replay look like?
- Where do you put data quality checks, and what happens when one fails?
- How would you monitor this? What alerts, and who gets woken up?

Drive the requirements yourself at this level — see the scoping section in SKILL.md.

## 8. Orchestration, IAM, cost — thin evidence, mostly constructed

Say so when you ask these.

- Step Functions vs Airflow vs an EventBridge-triggered chain — what decides it?
- A step fails halfway through a 10-step workflow. What happens to the rest?
- How do you scope IAM for a Glue job? What does least privilege look like here?
- Your AWS data bill doubled. Where do you look first?

## 9. Behavioural, scenario

Heavier at product companies, lighter at service companies.

- Tell me about a time you disagreed with a technical decision. What did you do?
- A stakeholder says the numbers in the dashboard are wrong. Walk me through your next hour.
- Tell me about something you shipped that you later regretted.
- Describe a time you had to say no, or push back on a deadline.

## 10. The AI question that is always fair

- How do you use AI tools in your work? — then push past the opener: where did it give you
  something wrong, what did you not accept, how do you verify what it writes?

---

## Known gaps in the sourcing

No real reported questions were found for: EventBridge, CloudWatch or IAM specifically in an
India lateral DE loop; DynamoDB partition-key design in the same; Azure DevOps paired with a DE
(rather than generic DevOps) interview; Tableau or n8n in any DE interview. Several aggregator
sites appear AI-generated and were used only for background facts, never quoted as real
questions.
