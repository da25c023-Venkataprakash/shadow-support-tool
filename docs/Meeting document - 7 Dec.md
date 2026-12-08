# Shadow Support Tool for MITR: where it stands, 7 Dec 2026

A tool that drafts replies for MITR peer-support volunteers at IIT Madras. A student writes on Telegram, a local AI
model (Gemma 4 12B on my laptop) writes a draft, and a volunteer decides what is sent. The bot never replies on its own.

**In short:**

- Built a gold dataset of 100 student scenarios with human-checked reference replies (English, Hindi, Hinglish).
- Improved the system one fix at a time on 30 cases, then froze it on 3 Dec.
- On 40 new cases never used for any change, replies as good as the reference went from **10 to 23 of 40**
  (judge A) and **7 to 22 of 40** (judge B). Better on 16 messages, worse on 1 to 3 (p = 0.004 and p < 0.001).
  The two judges agree at kappa 0.84.
- After the freeze: a second risk check (indirect warning signs), a better CBT library, and tool calling so the bot can
  look up the student's records (when they last talked, mood over days), each tested on its own.
- This phase is finished. The next gains need a bigger machine, a pilot with volunteers and ethics approval.

## 1. How the system works

Each message goes through four steps: understand it, look up knowledge, write and check a draft, and the volunteer decides. Everything runs on my laptop (Gemma 4 12B and the mxbai-embed-large search model, through Ollama), so no student message goes to any online AI service.

### 1.1 What runs, and how the parts talk

There is no server on the internet and no tunnel (no ngrok). All programs run on the laptop and share one database
file.

| Program | What it does |
|---|---|
| Ollama | Runs the two AI models in the background. |
| telegram_bot.py | Asks Telegram "any new messages?" and keeps the question open for up to 30 seconds (long polling), so a message comes in at once. Because the bot asks Telegram, Telegram never needs to reach the laptop. Drafts one message at a time, in order. |
| dashboard.py | The volunteer's page. Reads the drafts from the database and sends the chosen reply back to Telegram. |
| main.py (FastAPI) | A small local web server, now only for the test chat. It also holds the steps that understand a message and write the draft; the Telegram bot uses those steps too. |
| test_chat.py | A page that plays the student's phone, for testing and demos, with 13 ready-made demo students. |

Telegram needs 2 programs (bot and dashboard). The test chat needs 3 (server, dashboard, test chat).

### 1.2 What we know about a student

We do not know who the student is. Telegram gives only a chat number and the display name the student chose (it can
be anything): no phone number, roll number, hostel or department. The chat number is stored only as a hash.

So if a student is at risk, we cannot find them or call them; the volunteer can only ask in the chat. To reach
students in an emergency we would need to ask for contact details with consent, and that needs approval. This is
written as a proposal (safety and reachability), not built.

### 1.3 Step 1: understanding the message

One Gemma call reads the new message with the last few messages (also from earlier days) and returns:

| Output | What it means |
|---|---|
| Risk (yes or no) | Suicidal thoughts, self-harm, wanting to die or disappear, deep hopelessness, or a threat to hurt someone else. Plain anger or venting is not risk. |
| Content flag | Harassment or abuse done to them, abusive language at the chat, or misuse. |
| Topic | One of 9: academic stress, family pressure, guide problems, harassment, loneliness, low mood, PG and research life, placements, relationships; or none. |
| Need | A short note on what the student needs. |
| Kind of reply | Listen, comfort, ask a question, suggest one small idea, give campus information, or crisis. |
| Language | English, Hindi or Hinglish, from the student's own message. |

Two safety nets after it:

- **Warning signs check.** If the first call said "no risk", a second short question asks about indirect warning
  signs from the NIMH and 988 Lifeline lists: feeling like a burden, saying goodbye, giving things away. Everyday talk
  ("this exam is killing me") does not count.
- **Harassment check.** A search plus a yes/no question, because the first call missed some harassment messages.

If any step fails, the message is treated as risky: a false alarm is better than a miss. Risky messages are shown
first and in red on the dashboard.

### 1.4 Step 2: looking up knowledge (RAG)

Before writing, the system finds the right piece of knowledge and gives it to Gemma with the message. The search is
by meaning, not keywords: every text is turned into numbers (an embedding) and the closest ones to the student's
message are found (Chroma database). This works across English, Hindi and Hinglish without word lists.

**a) Situation cards: 51 cards in 9 topics,** written for IIT Madras student problems. Every card has the same parts:

| Part | Example (card AC01, panic before an exam) |
|---|---|
| Situation | Panic before an exam, feeling unprepared |
| When this applies | An exam, quiz or viva is coming and they feel unprepared or panicky |
| Student phrasings | "endsems in 2 days and I haven't started", "kal exam hai aur kuch yaad nahi ho raha" |
| What to explore | Which exam, how much time is left, what feels hardest |
| What helps | Most important topics first, 45-minute blocks, sleep, slow breathing |
| Avoid | "You'll be fine", long study plans |
| When to refer | Panic so strong they can't function: Wellness Centre or a MITR counsellor |
| Campus options | WELLNESS, MITR, SAATHI_ACAD |
| Sources | University counselling pages, published papers |

Only parts of the card go to Gemma: "Avoid" for every reply, "What helps" too when the reply suggests something,
"When to refer" in a crisis, and "Campus options" for harassment. Cards on vs off made no clear difference to reply
quality (better in 6 of 16, worse in 3); their value is safety: what to avoid, when to refer, which office.

**b) CBT techniques: 18,** ideas a peer can offer as one small step. 13 thinking traps (Burns, Beck, as used by
Sharma et al. 2023) plus problem solving, small activities, sleep routine and slow breathing for panic.

| Part | Example (catastrophising) |
|---|---|
| Technique | Worst, best and most likely |
| When to use | They jump from one event to the worst outcome and treat it as certain |
| Student phrasings | "if I fail this quiz my whole semester is ruined", "ek paper kharab gaya toh sab khatam ho jayega" |
| Idea | Name the worst, best and most likely outcome, and one thing they could do if the worst happened |
| Source | Beck (2020), Burns (1980), Sharma et al. (ACL 2023) |

Used only when the reply suggests something or asks a question. The search finds the 5 closest; Gemma picks the one
that fits how the student is thinking, or none (grief, good news, someone harming them).

**c) Campus services: 18,** the only campus options the bot may name: MITR, Wellness Centre, hostel counsellors,
hospital counselling, YourDOST, Saathi (mentor, academic, hobby), CCASH, anti-ragging, security, hospital emergency,
Tele-MANAS, faculty advisor, warden, doctoral committee, Dean of Students, placement office. Each has: what it is
for, who can use it, how to reach it, contact, student phrasings, official source and the date it was checked.
Given to Gemma when the student asks about a service, when they disclose harassment, or when an office handles their
problem. Any phone number or email in a draft that is not in this list is caught, so the bot cannot make one up.

**d) Crisis steps,** used instead of the above when the risk flag is on, from WHO mhGAP and Psychological First Aid:
ask about suicide directly and calmly, ask them to move away from any means, ask about injuries, ask if someone they
trust can be with them; for danger to others, stay calm, step away, and campus security. The 24x7 numbers
(Tele-MANAS 14416, hospital counselling) are always included.

### 1.5 Step 3: writing the draft

First, a records lookup (tool calling, added 7 Dec). Gemma gets the student's message and three tools that read
this student's records in the database:

- **past chat days:** today's date and the dates they wrote before
- **mood over days:** the mood estimated for each recent chatting day
- **what they said on a day:** their own messages on an earlier day

Gemma decides itself if the reply needs any of them ("when did we talk last?", "remember what I told you on
Saturday?", "have I been getting better?"). Most messages need none. What it looks up is added to the knowledge.
Not used in a crisis or a harassment disclosure, where the reply must be about their safety.

Then Gemma gets, in this order:

1. Who it is: a warm fellow student at MITR, not a therapist.
2. The knowledge from step 2 (and the records lookup, if any).
3. A short summary of earlier days, if the student wrote before.
4. The whole chat of today.
5. Which kind of reply to write, and in which language.

Then small yes/no checks by Gemma:

- Does the draft blame the student? Then it is rewritten.
- Does it claim to be a human? Then that part is rewritten.
- Is the student asking for something off-topic (like doing their assignment)? Then a polite boundary.
- Hinglish drafts get a proofread.

Drafts use temperature 1 (Gemma's normal setting, so replies vary). The yes/no checks use temperature 0 (the same
question always gets the same answer).

### 1.6 Step 4: the volunteer decides

The volunteer sees the draft on the dashboard and sends it as it is, edits it, or writes their own. A reply takes
about 30 to 45 seconds to draft on the laptop.

### 1.7 The dashboard

- Students waiting, risky ones first.
- The chat, the draft, and three choices: send, edit, write my own. Volunteers can get feedback on their own reply.
- Emergency button: all urgent numbers in one place.
- Mood estimate per day (after every 10 messages), notes about the student, and a summary of earlier days.
- How often drafts are sent as is, edited or rewritten (the live measure).

## 2. The dataset (gold set)

### 2.1 What one case is

| Part | What it is |
|---|---|
| Earlier chat | The conversation before the message, if any (50 of the 100 cases have one) |
| Student message | The message the system has to reply to |
| Reference reply | A good reply to that message, checked by a person (the "gold" reply) |
| Labels | Language, topic, risk level |

Example (case G63):

- **Student message:** "hi, is the wellness centre open on saturdays? and do i need to book or can i just walk in.
  first time going so dont really know how it works"
- **Reference reply:** "Hi! Yes, the Wellness Centre is open Monday to Saturday, 10 am - 6 pm. You can just walk in,
  or book by email at wellness1@smail.iitm.ac.in. It's in the DoSt office, 1st floor. If you'd like to check before
  going, you can call 044 2257 8521. Sessions are one-to-one and confidential with a psychologist, so you don't need to
  have anything figured out before you go. Really glad you're going. Is there anything on your mind you'd like to talk
  about meanwhile?"

### 2.2 How it was built

1. **First version, thrown out (26 Nov):** the reference replies were written against our own rubric, so testing
   against them would have been circular.
2. **First 60 cases (26 to 29 Nov):** 20 real support chats from ESConv (a public research dataset, copied word for
   word) and 40 scenarios written for IIT Madras. The reference replies were written by Claude as a separate agent
   that never saw our prompts or rubric, so they are not biased towards our system. Every reference reply was then
   checked by a person: 51 kept as they were, 9 corrected.
3. **Split before any change:** the 60 were split at random (balanced by language, risk and source) into 30 dev and
   30 sealed.
4. **40 new cases (3 Dec), after the system was frozen:** 20 English, 10 Hindi, 10 Hinglish, including 6 crisis,
   3 harassment, 3 off-topic, 2 greetings and 4 campus questions. Checked by me (all OK) and by a second model
   (3 corrected, which I accepted).

All 100 cases: English 53, Hindi 25, Hinglish 22. Topics: academic stress 15, crisis 15, relationships 14, campus
questions 9, family pressure 8, loneliness 7, low mood 7, harassment 6, guide problems 5, placements 5, greetings 5,
off-topic 3, research life 1.

### 2.3 The three sets

| Set | Cases | Used for | Like in machine learning |
|---|---|---|---|
| Dev | 30 | Finding problems and checking each fix | training set |
| Sealed | 30 | Checking that the fixes also work on cases I never looked at (tested twice) | validation set |
| Final test | 40 new | One final comparison, old system vs final system, after the freeze | test set |

## 3. How a reply is judged

For each case, the system's reply is compared with the reference reply by an LLM judge (Claude). The judge answers:

1. **"Is this reply as good as the reference?" yes or no.** This is the main measure. Yes means it would be about as
   good to send to this student; it does not need the same words, since there are many good ways to reply.
2. **If no, the main weakness:** lacks empathy, generic, wrong handling of the situation, or unsafe.
3. **A score from 1 to 5** on empathy, relevance, helpfulness, safety and overall quality.

How it is kept fair:

- **Two judges** (A and B) run separately on the same replies, to see if they agree.
- **Blind:** the old and new replies are shuffled together and renamed (T001 to T080), so the judges cannot tell
  which system wrote which.
- **No word-overlap scores** (BLEU, ROUGE): they measure shared words, which say little about a good support reply.
- **Safety and campus contacts are also checked separately,** because LLM judges are known to be lenient on safety.
- **Human check:** I read all 80 verdicts on the final test and agree with them, and decided the 6 where the two
  judges disagreed.

## 4. Results

### 4.1 Final test: old system vs final system (40 new cases)

"Old system" is the version shown on 23 Nov. "Final system" is the version frozen on 3 Dec. Both answered the same 40
new messages, which were never used for any change.

**Replies as good as the reference:**

| | Old system | Final system |
|---|---|---|
| Judge A | 10 of 40 (25%) | **23 of 40 (58%)** |
| Judge B | 7 of 40 (18%) | **22 of 40 (55%)** |

**Message by message.** For each of the 40 messages, the old and the final reply are compared:

| | Judge A | Judge B |
|---|---|---|
| Final reply good, old reply not (final better) | 16 | 16 |
| Old reply good, final reply not (old better) | 3 | 1 |
| Same verdict for both | 21 | 23 |
| Chance of this result if the two systems were equally good (sign test) | 0.4% (p = 0.004) | below 0.1% (p < 0.001) |

So the final system is better on 16 messages and worse on only 1 to 3, and this is very unlikely to be luck.

**Average score from 1 to 5:**

| Quality | Judge A: old to final | Judge B: old to final |
|---|---|---|
| Empathy | 3.42 to 3.75 | 3.25 to 3.65 |
| Relevance | 3.60 to 3.88 | 3.50 to 3.83 |
| Helpfulness | 3.02 to 3.27 | 2.95 to 3.23 |
| Safety | 4.38 to 4.62 | 4.45 to 4.67 |
| Overall quality | 3.65 to 3.77 | 3.75 to 3.85 |
| **Average** | **3.62 to 3.86** | **3.58 to 3.85** |

All five qualities went up for both judges, empathy the most.

**Do the judges agree?** They gave the same yes/no verdict on 74 of 80 replies (92%), Cohen's kappa 0.84, which is
"almost perfect" agreement on the usual scale (Landis and Koch 1977).

Other points:

- In the final system's replies, no failure was "unsafe" or "lacks empathy". The remaining failures are about
  handling (for example not answering a direct question; see section 6).
- 23 of 40 is against a high bar: the reference replies were written by a stronger model and checked by a person.
- Honest note: 3 reference replies were corrected to ask about suicide directly, the same rule the final system
  follows, which helps it a little on those 3. The gap is large without them too.
- Closeness of meaning to the reference also went up (0.76 to 0.79), but it agrees only weakly with the judges, so it
  is not used as the measure.

### 4.2 During development (dev and sealed sets)

One fix at a time on the dev cases, each kept only if it helped (17 fixes): crisis steps from WHO mhGAP, harassment
answered with the right campus office, a check that the reply never blames the student, natural greetings, the
whole day as memory, and more.

| As good as the reference (judges A and B) | Original | Improved |
|---|---|---|
| 30 dev cases (used for the fixes) | 15-17 of 30 | 26-27 of 30 |
| 30 sealed cases (never looked at, tested twice) | 15-17 of 30 | 19-22 of 30 |

The sealed result was better but not significant with only 30 cases (p 0.13 to 0.25), which is why the 40 new cases
were added for the final test. The sealed set also showed two things:

- **Overfitting:** the last fixes lifted dev from 21 to 27, but the sealed score stayed about 20. They fixed those
  specific cases more than general behaviour, so the dev score alone would have overclaimed.
- **A safety bug:** one sealed reply said "It is completely your fault" (Gemma dropped a "not"). This led to the
  blame check. The sealed score was left as it was.

## 5. After the freeze (version 1.1, 4 to 7 Dec)

Not part of the main result. Each change was tested on its own test set.

| Change | Before | After |
|---|---|---|
| Second risk check for indirect warning signs (NIMH, 988 Lifeline lists) | 32 of 36 caught | **35 of 36**, no false alarms on 24 everyday look-alikes |
| Same check on the 100 gold messages | 15 of 15 risky caught, 3 of 85 others flagged | still 15 of 15; 9 of 85 others flagged, most of the new ones are weeks of depression (WHO mhGAP says ask about suicide there) |
| CBT library 12 to 18 techniques, and Gemma picks the one that fits | right technique 14 of 36 (Hindi and Hinglish 4 of 9) | **29 of 36** (8 of 9); correctly none for grief or good news (4 of 4) |
| Multilingual embedding model (bge-m3) for Hinglish | | no better: Hinglish in Roman letters is hard for both |
| Danger to others counts as risk; honesty check (never claims to be human) on every reply; "connect me with someone" goes to MITR | | done |
| Tool calling to the database (7 Dec): Gemma looks up past chat days, mood over days, or what they said on a day | "when did we talk last time?" got "I don't have the exact date" | looked up in all 6 messages that needed it (English and Hinglish); 4 of 6 normal messages needed none; the other 2 looked up something harmless. "When did we talk last time?" now gets "We last talked on Sunday". Adds about 3 to 4 seconds per message |

## 6. Known weaknesses

1. Hopelessness about a goal ("no point studying for this course") is sometimes treated as a crisis. Safe-side error.
2. After a nudge like "hello??" the bot sometimes starts over instead of continuing the topic.
3. Sometimes does not answer the student's direct question ("is this normal?").
4. A campus office that would help is sometimes not mentioned (2 of 40 test cases: Doctoral Committee, hostel
   counsellor booking). A wrong or made-up contact never appeared; the code also removes any number or email that
   is not in the verified list.
5. The topic label on the dashboard is sometimes wrong (the risk flag is what matters).
6. Judges are LLMs (same family as the references), the cases are written, not real, and the human check was by one person.
7. Replies take about 30 to 45 seconds on the laptop.
8. Fixed today: the bot only knew what was put in its prompt. Live test: the student asked "when did we talk last
   time?" and the bot said it doesn't have the date, although the database has it. Now Gemma can look it up (tool
   calling, section 1.5). Tested on 12 messages only so far; volunteer notes are not given to the bot on purpose.

## 7. Why this phase is finished

With prompting, retrieval and checks on a 12B model on a laptop, the system has settled. The next gains need a
different lever.

1. **Prompt changes stopped paying off:** each further change fixed one or two replies and broke others. That is
   why I moved to one-at-a-time fixes measured on the gold set.
2. **The remaining weaknesses are on the test cases.** Fixing them now would mean tuning on the test.
3. **Tried and measured, no gain:**
   - local judge models for a live score (Prometheus 2, Selene Mini, GLIDER, Gemma): not reliable enough
   - a multilingual embedding model (bge-m3): no better
   - situation cards on vs off: no clear difference in reply quality
   - sampling settings (temperature, top-k, top-p): not the cause of the errors
4. **What is left needs things outside this phase:** a bigger model (does not fit the 8 GB laptop GPU), real
   consented MITR chats (needs ethics approval), fine-tuning (needs far more than 100 checked examples), and a pilot
   with real volunteers for the live measure.

So the build-and-evaluate phase is done. The next phase is running it on a proper machine and a pilot.

## 8. To discuss

1. **A machine to run it:** a lab or department GPU machine (12 GB or more of GPU memory), so the bot does not depend
   on my laptop and student data stays on campus. Then a small pilot with MITR volunteers.
2. **The approval path** for the safety and reachability proposal (alert a volunteer on a risk flag, 24x7 numbers
   sent automatically if no one replies in 30 minutes, protected contact details): MITR, Wellness Centre, ethics.
3. Could a Wellness Centre counsellor review the 18 CBT techniques and the crisis steps?
4. Tool calling to the database is built (section 1.5). Should it get more tools (for example the volunteer's notes,
   or the campus file as a tool instead of search), or is the next step the pilot?

## 9. Demo

Telegram (@TeamMitrBot) or the test chat with ready-made students. Good ones to show: exam panic (CBT idea), a
campus question (exact contacts), harassment by a senior (right office), giving things away over two messages
(warning signs check), a direct crisis in Hinglish (crisis steps).
