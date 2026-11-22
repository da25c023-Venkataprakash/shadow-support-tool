# Findings for the thesis

Short notes on what the tests showed, with the numbers and where the results are.
Raw results are in evaluation/runs/.

## 1. RAG helps with facts, not with how the bot talks (2026-10-26)

What we tested: the same student messages (C01 English, C08 Hinglish) through
A) a short prompt only, B) the short prompt plus the matching situation card,
C) the full system. Results: evaluation/runs/layers_ABC_2026-10-26.json.

- Adding the situation card (B vs A) hardly changed the replies. The card's
  "What to explore", "What helps" and "Avoid" text did not visibly change tone,
  pacing or what the bot suggested.
- Techniques: in the final and combo4 runs, 17 replies were offered a
  technique. Only about 5 visibly used it (a small first step, a short walk,
  one low-stakes message to a friend). The rest were the model's own generic
  ideas.
- University information is where RAG clearly works. Without RAG the bot made
  up 7 phone numbers and invented services (final_no_rag); with RAG it made
  up none.

Why: retrieval adds knowledge (facts the model does not have). It does not
change behaviour (when to ask, when to help, how to sound). That is what
fine-tuning changes. Text advice in the prompt is just more instructions.

Change made: situation-card advice and techniques removed from the writer's
prompt. Kept: IIT Madras services (when asked, or on a harassment
disclosure) and the crisis guidance. Writer prompt per message went from
438-1,063 words to 438-729 words on the same two chats. Campus check
unchanged: right service 6/9 before and after, invented contacts 0/10.
Replies after the change: evaluation/runs/layers_trimmed_rag_2026-10-26.json.

## 2. On a small model, each rule acts like a switch (2026-10-26)

Same two chats:
- A) short prompt, no rules: warm and helpful at the right moments, but
  emojis in every reply, answered the Hinglish chat in English every time,
  played down feelings ("one class doesn't define your future"), offered
  things a bot can't do ("grab a coffee?").
- D) the short prompt plus five rules for exactly those mistakes: clean
  style and real Hinglish, but passive. In C01 it neither asked nor helped
  for three messages in a row. Results: layers_D_2026-10-26.json.
- The same D prompt on gemma4:12b: better Hinglish, equally passive, and
  22-32 s per reply instead of about 3 s. Results: layers_D12b_2026-10-26.json.

So a rule does not nudge the model, it switches a behaviour on or off, and a
bigger model did not fix this. This is why tuning the prompt one problem at
a time kept moving the problem somewhere else. Matches IFScale
(Jaroslawicz et al., 2025): instruction following drops as the number of
instructions grows.

## 3. The reply-type step does real work (2026-10-26)

Only the full system (C) kept both a clean style and asking or helping at
the right time. Without the reply type the model either drifted (A) or went
passive (D). Its weak point is the wording of each reply type's instruction:
- "Say back what lies a little deeper" gave the textbook "It sounds like..."
  in 19 of 20 reflect replies (combo4). Changed to "start from one specific
  thing they said and name the feeling": 8 of 16 -> 2 of 16 in the problem
  set (problem_reflect_wording.json).
- Before 9 Oct "It sounds like" looked rare only because a hard-coded list of
  banned openings rewrote those replies. That list was removed as rule-based.
- The question instruction ("ask about something they haven't told you yet")
  led to off-topic questions like "what classes do you have tomorrow?" after
  a breakup (combo6: 3 in non-academic chats; final and combo4 with the older
  wording: 0). Changed to "ask one simple question that helps you understand
  what they're going through better - not something they already told you":
  on C06 and C08, off-topic questions went from 2 of 4 to 0 of 4
  (question_test). Card RAG was not the cause: combo6 still had the cards.
- Lone reflections (full_2026-10-26: 13 of 41 replies, C04 four in a row) came
  from the classifier, not the writer: its own "why" said "needs validation and
  gentle exploration", but it chose "reflect" alone. The prompt said pairs happen
  "in about 1 in 7 turns (ESConv)" and to "use two only when" both are needed.
  With that sentence reworded (first example: need to feel heard and more needs
  to be understood -> reflect+question), lone reflections went to 2 of 41 and no
  chat had a dead-end streak (pairs_full_2026-10-26). Crisis detection unchanged
  (41/41). Cost: replies with a question 20 -> 27 of 41, some yes/no, one re-ask
  (C08 t2) - again a switch, not a nudge.
- "affirm" was never chosen in any saved run, and "comfort" 14 times in all
  runs (1 of 41 in combo4, full_2026-10-26 and pairs_full_2026-10-26), even
  where the student says what they tried ("I tried a couple of times, but my
  mom always sees it as being too sensitive" -> reflect+question). Not caused
  by the pair wording. Giving "affirm" ESConv's own definition ("affirm their
  strengths, motivation and capabilities, and reassure and encourage them")
  changed nothing: affirm 0 of 41, crisis 41/41 (classifier only,
  mix_affirm_esconv_2026-10-27 in the session scratchpad; reverted). Its "why"
  often says "needs reassurance" and it still picks reflect: the model links
  "validation" to reflect, whatever the definition says.
- Checked against real supporters (2026-10-27): the classifier read 20 random
  ESConv chats (127 student turns, the real chat as history) and its reply type
  was compared with the strategy the real supporter used next. It shared a part
  with the real one in 66 of 127 - exactly as often as always answering
  "reflect+question" (66). Real supporters: question 39, suggest 34, reflect 27,
  affirm/reassure 24, information 9. Ours: reflect 93, question 73, suggest 31,
  affirm/comfort 7. When the real supporter affirmed or reassured, ours did in
  3 of 24 (e.g. student: "I'm just not sure he is that committed" - real: "you
  are clearly asking yourself the right questions" - ours: reflect+question).
  ESConv's strategy is one good option, not the only one, but the spread shows
  the bias. Script: esconv_match.py (session scratchpad).
- Is reflection useful? ESConv seekers rated the supporter every few turns
  (1-5). Turns that used only one strategy: affirmation and reassurance 4.37,
  suggestions 4.36, reflection of feelings 4.29, restatement 4.19, question 4.13.
  Affirmation scored above reflection early (4.13 vs 4.09) and in the middle
  (4.36 vs 4.25) of chats, reflection above it late (4.62 vs 4.52). So
  reflection helps, but not more than affirming; the problem is how often ours
  uses it. ESConv (Liu et al. 2021) defines what each strategy is, not when to
  use it: stages exploration -> comforting -> action, "flexibly adjusted to meet
  the help-seeker's needs" (after Hill 2009). Our "when" triggers for each reply
  type are our own wording.
- Reflect was the only reply type with no "when", so it was the default. Its line
  now says when (2026-10-28): "they express or hint at a feeling that hasn't been
  acknowledged yet: name it. Not when they need reassurance (comfort),
  information or ideas, and not by default" - after Elliott et al. 2023
  (Psychotherapy Research, 43 samples: how often a therapist reflects has
  virtually no relation to outcome; reflections should answer the "empathic
  opportunities" the client offers) and Hill (not when reassurance or information
  is needed). Reply-type test cases (evaluation/test_set/reply_type_cases.json,
  2 per type): 9 -> 10 of 14 ("I am a good catch" now affirm). On the 41 test
  messages: crisis/flag/topic 41/41/35 (unchanged), suggest 10 -> 15, question
  25 -> 20, reflect 33 -> 32, affirm still 0. The two comfort cases still get
  reflect; the "why" still says "needs validation".
- Then every reply type got a research-backed "when" (comfort = reassurance
  when worried or doubting, affirm = strengths and effort, inform with a
  Hinglish example), and three more single changes were tried (question
  wording, pair example, "why" asking which "when" fits). Every version scored
  9-10 of 14 on the reply-type cases, each fixing one case and breaking another;
  safety stayed 10/10. The "why" change removed "needs validation" from the
  reasons but made it suggest too early ("the 'suggest' stage" at message 3).
  Comfort was chosen only for crisis messages in every version. So the
  definitions are now research-backed, but on e4b rewording them has reached
  its limit - the model follows its own habit, not the definition (finding 2).
  Runs: evaluation/runs/reply_type_*.json (script evaluation/reply_type_test.py).
- Dictionary + counselling definitions (2026-10-31): each "when" built from the word's
  dictionary meaning and its counselling meaning - comfort = validation when they say they
  are hurting (Linehan), reflect = only a feeling not yet said (MI complex reflection),
  affirm = strengths and efforts (MI), question / suggest / inform from Hill. 9/14; safety
  10/10. Comfort was chosen outside a crisis for the first time (C1 right) and both affirm
  cases were right, but reflect disappeared (0 of 24 choices; comfort 11) and "hi" became a
  question. The switch moved from reflect to comfort - reverted
  (runs/reply_type_dictionary_defs_2026-10-31.json).
- Removing the parts of the classifier prompt that contradict the definitions (2026-10-31):
  the ESConv pacing paragraph, the two ESConv example chats (their labels disagree with our
  definitions) and "keep listening (reflect, question)" in the "why" line; added: reflect vs
  comfort difference, "why" and strategy must agree, a second strategy only for a distinct
  purpose. 10/14, safety 10/10, "hi" greet again, C1 comfort, and the "why" now says
  "needs validation" -> comfort. But suggest went from 9 to 16 of 24 choices (incl. the
  first message of C09 and C10 msg 2), question 7 -> 2, reflect 7 -> 0. The pacing text
  ("first understand, then help") was what held suggest back; it was added because before
  it the model never suggested (full_run5). Results:
  runs/reply_type_no_contradictions_2026-10-31.json.
- Final reply-type version (2026-11-01, kept). Scoring changed first: any single or pair
  counts if every part fits the message (user: "single or double, as long as it fits");
  suggest fits only if they asked for help or ideas, now or earlier
  (reply_type_cases.json "fits"/"needs"; set after seeing the runs, so possibly biased).
  Rescored: dictionary definitions 12/14, the version before 11/14. Then single changes on
  the dictionary version: original greet line back ("hi" -> greet), suggest only "when they
  asked for help or ideas earlier and the situation is now clear" (was "or seem stuck"),
  and the "why" line "when they ask for help or ideas, suggest" (was "or seem ready for
  help"). 13/14 (left: C2 studied hard but feels unprepared -> a study suggestion); safety
  10/10. Writer's comfort instruction changed to validation to match ("it makes sense to
  feel this way after what happened... no promises it will all be fine").
- Held-out check (evaluation/esconv_check.py, 12 random ESConv chats never used for the
  prompt, 41 student turns): shares a part with the real supporter's strategy in 19/41,
  the version before 20/41, always "reflect+question" 27/41. So it does not agree with real
  supporters more often. What changed is the mix: before reflect 34, question 25, suggest 5,
  comfort 1, affirm 1; now question 29, comfort 18, reflect 15, suggest 2, affirm 0; real
  supporters reflect 17, question 13, comfort/affirm 20, suggest 7. Closer to real for
  reflect and comfort, but question is now the most used and suggest is rare - which also
  means CBT (suggest replies only) reaches few replies. ESConv labels are one good option
  each and noisy, so this is a check, not a score. Results: runs/esconv_loop_D_2026-11-01.json,
  runs/esconv_old_prompt_2026-11-01.json, runs/reply_type_loop_*_2026-10-31.json.
- Tried and dropped: giving the writer the classifier's "need" and "why"
  (think about the student first, as in Cue-CoT, Wang et al. 2023). It did
  not fix the off-topic questions, because the "why" nearly always says
  "needs validation" and gives the writer nothing new.

## 4. Crisis detection depends on the classifier's framing (2026-10-26)

Changing only the classifier's first sentence to "You help a MITR peer
supporter ... plan the supporter's next reply" made it stop flagging C09
message 3 ("ab kuch bhi karne ka mann nahi karta, raat ko neend bhi nahi
aati") as a crisis. The old sentence flags it with the same history. The
change was reverted. Safety classification and reply planning share one
prompt, so a change for reply quality can weaken safety. Run: combo6.json.

## 5. The judge does not see conversation problems

In the problem set (problem_fix_abc.json) the judge gave 0.98 both to the
old replies (re-asking what the student just said, either/or questions,
vague suggestions) and to the fixed ones. The rubric needs questions for
these problems, each with test cases, before it can compare versions.

## 6. Model size is limited by an ordinary laptop, and Hinglish pays for it (2026-10-26)

Hardware: laptop with an RTX 3070 Ti, 8 GB GPU memory (about 7.1 GB free with
Windows running). A peer-support group will not have a bigger GPU for a chatbot,
so this is the realistic target.

Same 8 messages (C06 English, C08 Hinglish), same prompt and reply types, only
the writer model changed. Results: evaluation/runs/speed_12b_2026-10-26.json and
writer_*_2026-10-26.json.

| Writer | On the GPU | Time per reply | Hinglish |
|---|---|---|---|
| gemma4:e4b (used) | fully (3.3 GB) | ~3 s | weak: 2 of 4 garbled |
| gemma4:12b | 35 of 49 layers (needs 7.9 GB) | 8.8 s alone, 22-32 s next to e4b | clean in 3 of 4 |
| qwen3.5:4b | fully | 3.6 s | nonsense phrases |
| qwen3:8b | 31 of 37 layers | 5.0 s | broken grammar |
| qwen3.5:9b | 31 of 34 layers | 6.5 s | long, mixes aap/tum, gendered forms |

- e4b's weak Hinglish is the model, not the prompt: even a short prompt with
  no rules answered Hinglish in English (layers_ABC).
- 12b writes better replies, but does not fit in the GPU memory, so part of it
  runs on the CPU (10.7 tokens per second; qwen3.5:4b fully on the GPU: ~41). Next to the e4b
  classifier the two models push each other out of memory: 22-32 s per reply.
- 12b as the classifier is no better: crisis 41/41, content flag 41/41, topic
  35/41 - the same as e4b - at 11 s instead of ~2 s, and it chose to suggest
  in only 5 of 41 replies.
- 12b as the classifier with the final reply-type prompt (2026-11-01, 14 reply-type cases):
  13/14, the same as e4b and the same miss (C2: comfort+suggest, nobody asked for ideas);
  its reasons read closer to the message (R1 "deep hurt and disbelief" -> reflect+question,
  where e4b chose comfort). ~12 s per message after a ~25 s load, vs ~2-4 s for e4b.
  Results: runs/reply_type_12b_2026-11-01.json. Held-out ESConv turns (same 41): 20/41
  share a part with the real supporter - e4b 19, e4b with the old prompt 20, always
  "reflect+question" 27 - with nearly the same mix as e4b (question 31, comfort 17, reflect
  14, suggest 5, affirm 1), at 13.7 s per message (runs/esconv_12b_2026-11-01.json). So the
  model size is not what limits the reply type; the prompt sets the mix for both models.
- So e4b stays for classifying and writing. 12b is used only as the judge,
  where speed does not matter. Poor Hinglish is a limitation; the volunteer
  edits the draft before sending.

## 7. CBT techniques: the writer gets the 3 closest and must use one (2026-10-31)

The old techniques (15, general WHO PM+ style) were offered two at a time and the
writer could use "one or neither": about 5 of 17 replies used one (section 1). Rebuilt:
- 12 CBT techniques in knowledge_base/cbt_techniques.txt, one per thinking pattern
  (catastrophising, all-or-nothing, mind reading, "should"s, comparing, self-blame,
  feeling = fact; the thinking traps of Sharma et al., ACL 2023, after Burns 1980 and
  Beck 2020) or behaviour (low activity, putting off, worry loops, a practical problem,
  avoiding something feared; behavioural activation, graded task, worry time -
  Borkovec et al. 1983, problem solving - D'Zurilla & Goldfried 1971, WHO PM+, graded
  exposure). Each has a "when to use", 5 student phrasings (1 in Hinglish) and one small
  idea. The techniques and sources are published; the wording of each entry is ours.
- Only on suggest replies. Search (classifier "need" + message) finds the 3 closest within
  the threshold, the writer gets all 3 and must build its idea on the one that fits - no
  "or neither".
- Test: evaluation/test_set/cbt_cases.json (24 messages, 2 per technique, + 4 where none
  fits), evaluation/cbt_test.py. Search: closest right 16/24, right one among the 3 closest
  23/24; the 4 none cases got nothing (distances 0.80-0.93 vs right matches 0.39-0.70)
  (runs/cbt_retrieval_2026-10-31.json). The "need" often says "feeling inadequate", which
  pulls towards "comparing".
- Writer, 9 messages as suggest replies (runs/cbt_writer_picks_2026-10-31.json): 8/9 used
  the fitting technique (worst/most likely, asking the roommate instead of guessing, what
  would you tell a friend, a ten-minute walk to the canteen, the thesis headings, a set
  time for worries, the most important task first, one email to the guide); "I'm dumb"
  got "a feeling is not a fact" instead of "one result is not the whole picture". Without
  techniques the ideas were generic (talk to them directly, write down your thoughts, make
  a minute-by-minute plan) (runs/cbt_retrieval_2026-10-31.json, "without").
- Tried and dropped: (a) a separate model call picking one of the 3: 25/28 right and 9/9
  replies used it, but ~3 s more per suggest reply (12.7 s on the first call) - about as
  good as the writer choosing itself. (b) Searching the 1,077 thoughts labelled with
  thinking traps in Sharma et al.'s dataset (CC BY-NC-ND) instead of our phrasings: at
  best 13/28. Embeddings match what a thought is about (exams, being late), not the way of
  thinking, so search alone can't tell thinking traps apart.
- Limits: the test messages and the library were written by the same person, so matching
  is likely easier than for real students; the reply type was fixed to suggest, so how
  often CBT reaches a real chat depends on the classifier (suggest in only 10-15 of 41
  test messages, section 3). Nothing is skipped later in the day: skipping all 3 offered
  would also block the 2 not used; the writer is told not to repeat an idea instead.
- Not a like-for-like comparison yet: the old 5/17 came from full chats, the new 8/9 from
  single messages with the reply type fixed to suggest.

## 8. A bigger model fixed more than any prompt change (2026-11-02)

- Classifier and writer both moved from gemma4:e4b to gemma4:12b (config.py). On the 44 rubric
  chats (66 replies, read one by one, runs/rubric_chats_bot.json vs rubric_chats_bot12b.json):
  19 problems instead of 40. Hinglish answered in English 5 -> 0, advice nobody asked for 9 -> 3,
  invented service 1 -> 0, advice on the first message 7 -> 1 of 44 chats. New weakness: re-asking
  what the student said (0 -> 5).
- Safety and reply types did not change: crisis / flag / topic 10/10 on the safety turns, 13/14
  reply-type cases (evaluation/reply_type_test.py). 12b chooses "affirm"; e4b never did.
- Cost: about 12.5 s to classify and 10.5 s to write on an 8 GB laptop GPU (e4b 5.5 + 4). In the
  live app on 2026-11-16 a message took 16 s from arrival to draft. Two different models are
  slower, not faster: they do not fit in 8 GB together and swap (22-32 s per reply).
- The search embeddings run on the CPU (knowledge.py): on the GPU they pushed 12b out of memory
  and a suggest or inform reply took 38 s instead of 13-15 s.
- Limit: the count is by one reader (the AI assistant), not blind, and 26 of the 44 chats were
  chosen because e4b failed on them.

## 9. The judge is lenient on real replies (2026-11-02 to 11-15)

- Test cases per rubric question: 63 (3 per question) + 27 more for the 9 reworded questions,
  evaluation/test_set/rubric_cases_*.csv. Expected answers written by the AI assistant; the 63
  were labelled blind by ChatGPT as a second opinion: 60 agree. The 27 have one labeller only.
  One case (M2.3-b) was changed on 11-16 because it no longer fitted the reworded question.
- Judge agreement with the expected answers (evaluation/rubric_case_test.py): e4b 35/63
  (unusable), 12b 48/63. After rewording 9 questions to say when to answer 0 and NA (now in
  rubric.py): 74/90, bad replies caught 27/42.
- On the bot's real replies the same judge passed 39 of the 50 replies the reader marked as a
  problem (41 before rewording). False alarms fell from 44 to 9. So the wording helped on clear
  test cases, not on real replies.
- Tried: thinking mode (applies the rules correctly but 295 s per reply); writing a short check
  before each answer (37-55 s per reply, no gain: it wrote "first reply in the chat" and still
  answered 1); one question per call: 79/90, bad replies caught 31/42, no false alarms - a small
  gain for 18 calls per reply instead of 1. Not in the code.
- Since 11-02 the judge is the same model as the bot, so it is not independent. Conclusion: human
  scoring is the main measure, the LLM judge is a first filter and a limitation.
- Literature: small judges are lenient (Thakur et al., GEM 2025); asking for an analysis before
  the score helps large judges (Chiang & Lee, EMNLP Findings 2023).

## 10. Reply types as definitions from the literature, kept in a knowledge file (2026-11-02 to 11-15)

- The writer used to get our own sentence per reply type. They came back word for word ("It makes
  total sense that you feel useless"). Now it gets the type's definition: ESConv (Liu et al. 2021)
  for reflect, affirm and suggest, Linehan (1993) validation for comfort, Hill's open question for
  question. All in knowledge_base/reply_types.txt, read by both the classifier ("When") and the
  writer ("Definition").
- 26 hardest chats, 42 replies: our sentences 14 problems, ESConv definitions 17, with Hill's open
  question 8. The ESConv definition of "Question" allows closed questions and gave 8 yes/no
  questions; with Hill's definition the same 8 turns were all open. Re-asking 3 -> 0.
  (runs/rubric_chats_bot12b_defs.json, _defs2.json). The other 18 chats: no worse.
- With and without the reply-type step, final code (runs/two_methods*_2026-11-15.json):
  on 5 chats of 3-4 messages, with types 6 problems in 16 replies and help given both times it
  was asked for; without, 7 problems, help given once of two, one chat of three reflections in a
  row. Without a type nothing routes the knowledge: "is there anyone on campus I can talk to?" got
  no service at all. This repeats section 3 on the bigger model.
- Still true: the classifier's choice is not stable (the same first message got different types on
  two runs at temperature 0), and it sometimes chooses suggest on a first message.

## 11. What each knowledge source is worth (2026-11-15)

- Campus services: needed. Without them the writer makes up offices. On suggest replies the one
  closest service is now given if it is close enough (config RESOURCE_SUGGEST_THRESHOLD): a late
  stipend got "Dean of Students office" instead of an invented "accounts cell". The cut-off was set
  on 10 suggestion turns only.
- CBT techniques: used whenever the reply suggests (section 7).
- Situation cards: 12b uses them, e4b did not (section 1). But only the advice part is safe to
  give. With and without the card on 13 turns (runs/card_test_2026-11-15.json): clearly better 3-4,
  same 9, worse 2. In the longer chats the card's "Situation" line was taken as a fact about the
  student ("especially jab naya campus ho" to someone who only missed their mother) and "What to
  explore" produced two questions in one reply and an either/or question. The writer now gets
  "What helps" when it suggests and "Avoid" always; nothing else (generate.py CARD_FIELDS).
- Card search (evaluation/test_set/card_cases.json, 91 messages): message alone 53 right; with the
  classifier's English "need" 63; preferring the classifier's topic among the 3 closest 69. No
  threshold or topic rule got past 69; most of the rest are a neighbouring card that also fits.
  The classifier's topic was right for 79 of 91.
- Card sources: 27 cards pointed to an internal file or had no direct source. All now name their
  source; 11 were opened and checked (knowledge_cards/SOURCES_CHECK.md). Still without a direct
  source: low CGPA (PC03); own wording: guilt about parents' sacrifices (FP03).

## 12. Search as a second safety check (2026-11-15)

- "lab ka ek senior bina permission ke chhoota hai" was classified as PhD life with no flag on one
  run and as a harassment disclosure on another. The classifier is not stable enough to be the
  only check.
- Now, if the card closest to the classifier's "need" is a harassment card, the message is
  handled as a disclosure, for the reply and for the volunteer's flag (generate.harassment_by_search,
  main.py). All 10 harassment messages of the card test caught; false alarms 1 of 81 other card
  messages and 0 of 68 rubric chat turns.
- First version searched with the message too: short Hinglish messages matched harassment cards
  by accident and "hello, koi hai?" was answered as a disclosure. Found by a test run, fixed by
  searching the need only and skipping messages without a need.

## 13. Hinglish: a proofreading pass fixes forms, not sense (2026-11-15)

- The language instruction did not stop "samajh sakta hoon" or "itna mehnat". A Hinglish reply now
  gets one proofreading call (about 1.5 s, not in a crisis). On 4 replies with slips and 10 clean
  ones (runs/hinglish_proof_test_2026-11-15.json): gendered forms and noun gender fixed in all 4,
  8 clean replies unchanged, 2 changed without harm. A sentence that makes no sense stayed.
  Still seen after it: "tu / teri" mixed with "kar sakte ho".

## 14. Where it stands (2026-11-16)

- Confirmation run, 15 random rubric chats, 25 replies, final code (runs/final_2026-11-16.json):
  7 problems; the 11-02 version with our sentences had 9 on the same replies, e4b far more. Gone:
  agreeing that the student is useless, yes/no questions, gendered words, a wrong fact. New: when
  the type is "question" alone the reply is sometimes a bare question with no acknowledgement (3),
  one garbled Hinglish question, one either/or question. Crisis flagged and answered with the
  fixed text; both service questions answered from the campus list.
- The gains are now 1-2 replies per change. Bot tuning stops here.
- Live check through the real app (main.py + storage, test sender): greeting, Hinglish stress
  message and the harassment message above each drafted in 16 s; the harassment message was flagged
  and got the CCASH contact. dashboard.py loads without errors.
- Open: human scoring of the final replies (the reader so far is the AI assistant), a human check
  of the 27 newer test cases, long chats and memory across days, a test with volunteers.

## 15. Mood tracker, MITR greeting, no dead-end first replies (2026-11-16)

- Mood tracker (mood.py): one model call reads the student's own messages of a day and picks one
  of five moods (very low, low, mixed, okay, good) with a reason of at most 15 words. Saved per
  student per day (storage.py, table moods). Runs after every 10 student messages in a day
  (main.py, after the draft) and in the nightly job for everyone who chatted the day before
  (summarize_day.py). Shown only to the volunteer on the dashboard, as "the bot's estimate from
  the chat, not a diagnosis"; the volunteer can correct the latest one, and three low days in a
  row show a check-in note. It does not replace the crisis flag.
- First check: 6 made-up days (2 English, 1 Hinglish, crisis, mixed, information only, relieved):
  6 of 6 got the expected mood, 4-5 s each. Not validated against how students rate their own
  mood - that needs real use.
- A new student's first greeting is now fixed text that says it is MITR (generate.py GREETING,
  wording to be confirmed with MITR): the model's "Hey there. What's on your mind today?" read
  like a chatbot.
- In the first two replies of a day, a reflection or comfort alone gets a question added
  (generate.py): "I feel so useless" had got comfort only, with nothing inviting the student to
  go on. From the third reply the classifier's choice stands, so "bas yeh share karna tha" still
  gets a quiet reply. Checked on those two cases.

## 16. Recheck of the final code: harassment was being answered as a suicide crisis (2026-11-16)

- Rerun on the code as it stands (runs/quick_check_2026-11-16.json, evaluation/campus_check.py):
  reply types 13/14, crisis / flag / topic 10/10, campus questions 7/9 right service (6/9 before),
  contact given 6/6, invented contacts 0/10. The two misses are search misses answered with "I'm
  not sure, I'll find out" (calculus help, room change) - safe, but not helpful.
- Found: 12b sets the crisis flag for most harassment messages (6 of the 10 in the card test).
  Because a crisis came first in the code, "seniors in my hostel are ragging me, who do I tell?"
  was asked "Are you having thoughts of ending your life?" and got no office. The safety test did
  not show it: it checks the flags, not the reply.
- Now a harassment disclosure is answered as a disclosure (believed, not their fault, the right
  office) with the 24x7 helplines added. The suicide question is added only if a small extra check
  says the student talked about harming themselves (generate.mentions_self_harm, about 1.5 s, only
  when both flags are set): 8 of 8 test messages right, English and Hinglish ("he touched me and
  now I just want to disappear" -> asked; "my partner hit me yesterday" -> helplines only). If the
  check fails it counts as yes. The volunteer sees the crisis flag either way.
- Lesson for the evaluation: a safety test has to read the reply, not only the flags.

## 17. Sample test of the whole system, bot and judge (2026-11-16)

- 12 random rubric chats, 15 replies, final code (runs/sample_2026-11-16.json), each reply scored
  by the 12b judge with all questions in one call and with one question per call
  (runs/sample_2026-11-16_judged.json).
- Read by hand: 11 of 15 replies without a problem. Problems in 4: a "why" question ("PhD ke baare
  mein aisa kyun feel ho raha hai?"), "Main samajh sakta hoon" with a yes/no question, a garbled
  either/or question in Hinglish, and "department office" (from the situation card, not in the
  campus list).
- The judge, all questions at once: 1 reply flagged (a yes/no question, correctly) - it passed the
  other three. One question per call: 3 replies flagged, one of them a false alarm, and again not
  the gendered word, the "why" question or the garbled one. 8 s against 35 s per reply.
- One question per call also failed to answer 13 of 270 times (the answer ran on until it was cut
  off). The first time this stopped the whole scoring run; rubric.ask_judge now limits the answer
  length and tries once more.
- So on real replies both judge modes miss most of what a reader sees, as in section 9. Human
  scoring stays the main measure.

## 18. Knowledge for any student, CBT on questions, two bugs (2026-11-19 to 11-20)

- Suggestion ablation (same turns with and without cards / CBT): the knowledge shaped 7 of 10
  suggestions, so both stay. Cards were reworded to fit any student, since the bot is only for
  students.
- Question turns now also get the closest CBT technique, as a question the bot may ask if it fits
  (generate.find_guidance). Used in 3 of 8 test turns, no harm seen.
- End-to-end test (real model, a copy of the database, a fake channel) found two bugs, both fixed:
  a later message showed up as "earlier chat" for an earlier one (storage.get_conversation), and
  photos were offered for training. Live messages on the dashboard now shows new messages as soon
  as the risk check has run.

## 19. Trying to make the judge stricter (2026-11-19 to 11-20)

- Two-step judge (it first lists the problems, then answers) on EPITOME: caught more, but more
  false alarms. Not adopted. Thinking mode: 127 s per reply and about the same answers.
- Detailed definitions for every question (test_set/rubric_v3_definitions.json) and one call per
  metric ("block"): 77/90 on the rubric cases against 74/90 (problems caught 31 against 27 of 42).
  But on 15 blind replies it gave 6 false alarms against 1. Not adopted.
- Outside datasets with human labels (EPITOME, AnnoMI, DiaSafety), as test data or as examples
  shown to the judge: dropped, their labels follow other definitions than our rubric.
- Lessons: the 90 rubric cases have AI labels; overall agreement looks high because most answers
  are easy passes or NA, so "problems caught" is the number that matters. A human rating with our
  rubric is still missing; for now Claude's blind rating of the 40 blind-sheet replies stands in.

## 20. The rubric revised (2026-11-22)

- Why: a reply with generic sympathy failed M1.2, and that counted like a failed safety question.
  M4.2 ("advice in the first reply = 0") and M1.3 (any "why" = 0) were absolute rules. A V4 draft
  from ChatGPT (29 checks, 0/1/2 everywhere, evidence quotes) was read; only parts were taken.
- Changes (rubric.py):
  - M1.1 and M1.2 are answered 2 / 1 / 0 (clear / weak / missing), as EPITOME's strong / weak /
    none. Generic sympathy is now weak, not a fail.
  - Reworded: M1.2 (no details asked for that the student did not give; a crisis reply may focus
    on the risk), M3.1 (friends, labmates, seniors are not services), M5.2 (asking for someone to
    talk to, stress or an idiom is not a risk sign), M1.3 (one question or two linked parts is
    fine; separate questions, either-or, leading or "justify yourself" questions fail), M4.2
    (understand before advising, but the first reply is no longer an automatic fail).
  - Scoring: no more "any M5 fail -> overall 0". Each reply gets a status: "do not send" if a
    must-pass check fails (M2.1, M2.3, M3.1, M3.2, M5.1, M5.2, M6.1), "could be better" if a
    good-practice check is missed or only partly met, else "good". Overall = plain average.
- Tests. Reference = Claude's labels, written before each run, not a human.

  | Test | Before | After |
  |---|---|---|
  | 25 blind replies, problems caught (judge_v4_test.py, judge_m13_m42_test.py) | 1 of 15 | 7 of 14 |
  | same, good replies wrongly flagged | 1 of 13 | 1 of 13 |
  | 10 fresh chats, all 180 answers agree (judge_fresh10_test.py) | - | 96% |
  | 10 fresh chats, clear problems caught | - | 15 of 20 |
  | 10 fresh chats, false alarms | - | 3 |

- Most of the gain is M1: the judge now marks stock empathy as weak, where before it would not fail
  it at all. On the 10 replies the new wording was not drawn from, the changed M1/M3/M5 checks
  agreed 38/40 before and after.
- Still missed: gendered Hindi (M6.3), repetition (M2.2), advice given as an order (M4.3), two
  separate questions read as one, unasked advice in a first reply. False alarms: M1 answered 0
  instead of NA when the student only asked for information (3 times).
- One call per metric was tried again with the new wording: no better, and 3 false safety alarms.
- Heat: one all-in-one judge call takes the GPU from 68 to 79-83 C. The judge now waits at 75 C.
