# Knowledge base plan

Saved 2026-10-03. Main use cases come from the MITR team (see mitr_interview_notes.md).
Extra topics are added only where research shows they are common for university
students, especially in India / IITs.

## What goes where

| What | Where |
|---|---|
| How to talk (reflect first, one question, no early advice, match language) | System prompt - applies to every message |
| What to know about a situation (what's behind it, what to explore, what helps, where to refer) | Knowledge base, one file per topic |
| What a good reply looks like (student message -> good reply) | Knowledge base, inside each topic file |

The knowledge base is guidance for the volunteer, not advice for the student.

## Topic list

### Core - from the MITR team
1. Relationship issues (most common) - existing, restructure
2. Competitive / academic comparison stress (topper shock) - existing, restructure
3. Guide / supervisor conflicts (Master's, PhD) - existing, restructure
4. Homesickness / adjustment - existing, restructure
5. Self-harm risk (cross-cutting, used whenever escalation is flagged) - existing escalation_guidelines.txt

### Added - backed by research
6. Low mood / feeling empty, without diagnosing - NEW
   (CCMH: depression in 51.8% of counseling centre clients)
7. Family pressure / expectations - NEW
   (study of top Indian engineering undergrads: linked to parental pressure; CCMH: 34.8% relationship or family conflict)
8. Placement / career anxiety - NEW
   (Insight IIT Bombay survey 2020: 72.6% had experienced mental health issues. The earlier "52.2%" figure could not be verified and was removed)
9. PG / PhD research life: stipend and money, lab environment, job insecurity - NEW
   (Indian doctoral studies: financial instability, toxic lab, inadequate mentorship. Also fits MITR's gap: PG students are the hardest to reach)
10. Harassment / ragging / abuse disclosure - how to respond - NEW
    (the classifier already flags abuse_disclosure but there is no guidance for it)

### Supporting - existing, keep and restructure
11. Anxiety (CCMH: most common concern, 64.4%)
12. Exam stress
13. Burnout
14. Procrastination (CCMH: academic distress / executive dysfunction 46.5%)
15. General coping techniques

### Later, if time
- Sleep problems (comes with almost every topic)
- Academic setback / failed course / disciplinary case
- Social anxiety / making friends (CCMH: fastest growing concern over 13 years; partly in homesickness now)
- Financial stress for UG, grief / loss, identity-based discrimination

## Template for every topic file

```
Topic: <name>

Signs / what it often looks like:
<what students say, what usually sits underneath>

What to explore:
<useful questions, asked one at a time>

What helps (once the situation is clear):
<practical steps, IITM-specific where possible>

What to avoid:
<things that make it worse>

When to refer:
<MITR / Wellness Centre / faculty advisor / ICC, and when>

Example:
Student: "..."
Good reply: "..."
(one English, one Hinglish)
```

Each section becomes one chunk with the topic line on top (CHUNK_BY = "paragraph").

## Sources

- MITR team interview, IIT Madras, Aug 2026
- CCMH annual reports: https://ccmh.psu.edu/assets/docs/CCMH%202024%20Annual%20Report.pdf
- IIT student mental health (IIT-B survey figures): https://www.theweek.in/news/health/2025/09/10/the-pressure-cooker-effect-student-mental-health-under-siege-in-india-s-education-system.html
- Top Indian engineering undergrads, academic stress and parental pressure: https://www.researchgate.net/publication/380759162
- Former IIT director on pressure, hostels, bullying: https://www.forbesindia.com/article/upfront/column/a-former-iit-directors-blueprint-tackling-the-student-mental-health-crisis/2998765/1
- Indian doctoral students, 9 stressors: https://www.sciencedirect.com/science/article/pii/S2590291125000099
- Money and mental health in Indian academia: https://discuss.indiabioscience.org/t/2032/
