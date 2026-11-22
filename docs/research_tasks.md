# Research tasks

Updated 2026-10-04.

- Metrics: being researched separately (not in this file).
- Test conversations: ESConv + own conversations.
- This file: the methodology for framing a reply. First draft below - check it
  against the sources and improve it.
- Next after this: better techniques, knowledge base corrections (end of file).

---

## Methodology for framing a reply (phases of a conversation)

### The problem it solves

Right now every reply uses the same recipe (reflect -> affirm -> one open question
or a small idea), plus a crude rule: from the student's 3rd message, push towards
ideas. So "hi", gathering information, comforting and giving ideas are all handled
the same way, and a new problem at message 10 still gets pushed to ideas.

A counsellor changes approach depending on where the conversation is. The plan:
the classifier (which already reads the last 4 messages) decides the phase, and
each phase gets its own short instruction. Techniques are only used in Action.

### Sources to check this against

- Hill, C. E. Helping Skills: Facilitating Exploration, Insight, and Action. APA.
  https://www.apa.org/pubs/books/4311039 - the three stages (exploration, insight, action)
- Liu, S. et al. (2021). Towards Emotional Support Dialog Systems (ESConv). ACL.
  https://arxiv.org/abs/2106.01144 - stages explore -> comfort -> act, 8 strategies
- Miller, W. R. & Rollnick, S. Motivational Interviewing - OARS, asking permission before advice
- WHO, War Trauma Foundation, World Vision (2011). Psychological First Aid: Guide for
  Field Workers - contact and engagement; Look, Listen, Link
- WHO (2016). Problem Management Plus (PM+) - techniques for lay helpers
- MITR volunteer training material, if the team can share it (best source)

### Questions to answer while researching

1. Is this the right set of phases, or is something missing / merged?
2. For each phase: are the signals, goal, strategies and things to avoid right?
3. How does a counsellor know when to move from one phase to the next? Can it go back
   (e.g. from Action back to Exploring when a new problem comes up)?
4. Are the example replies how a good peer supporter would actually say it?

---

### Phase 1: Opening

Signals: "hi", "hello", "is anyone there?", small talk, first message with no problem
mentioned yet, a student testing whether it is safe to talk.

Goal: make it feel safe and easy to start talking. Many students hesitate because of
stigma (MITR says this especially for PG students), so the first reply matters.

Strategies: a warm, short greeting; say who you are only if needed (MITR peer support);
one easy, open invitation to share. No pressure.

Avoid: long introductions, rules or disclaimers, asking several questions,
jumping to "what's your problem?".

Example (English): Student "hi" -> Reply "Hey, glad you reached out. What's on your mind today?"
Example (Hinglish): Student "hello, koi hai?" -> Reply "Haan, main yahan hoon. Batao, kya chal raha hai?"

Source: WHO PFA (contact and engagement); MITR team interview (stigma, reach).

---

### Phase 2: Exploring

Signals: the student has started sharing but the situation is not clear yet (what
happened, how serious, what they want); or a NEW problem comes up later in the chat.

Goal: help them tell their story and understand what is really going on.

Strategies: reflect what they said and how they feel (restatement, reflection of
feelings); ONE open question (what / how) about their experience or feelings.
Reflections should be more frequent than questions.

Avoid: advice or techniques; yes/no questions; "why" questions (they sound like
blame); fact-checking questions ("has this happened before?") too early; several
questions at once.

Example (English): Student "my professor humiliated me in front of the whole lab today"
-> Reply "Being humiliated in front of your whole lab is really painful. How are you feeling about going back there?"
Example (Hinglish): Student "ghar pe sab bolte hai engineering chhodke UPSC karo"
-> Reply "Ghar se aisa pressure aana bahut confusing hota hai. Tumhara khud ka mann kya kehta hai?"

Source: Hill (exploration stage: open questions, restatement, reflection of
feelings); ESConv (explore; ask questions only when details are missing); MI OARS
(reflections over questions, avoid "why").

---

### Phase 3: Comforting

Signals: the student has shared something painful (a loss, shame, fear, feeling
like a failure) and the feeling itself needs space before anything else.

Goal: let them feel understood and less alone.

Strategies: reflect the feeling; affirm (it makes sense to feel this; it took courage
to share); normalise where true ("many students feel this"). A question is optional -
a reply with no question is fine here.

Avoid: rushing to solutions; minimising ("it's not a big deal", "others have it
worse"); toxic positivity ("cheer up", "everything happens for a reason"); empty
reassurance ("you'll definitely be fine").

Example (English): Student "I feel like I'm just a disappointment to everyone"
-> Reply "That's such a heavy thing to carry. Feeling like you've let everyone down hurts, and I'm glad you said it out loud here."
Example (Hinglish): Student "breakup ho gaya, kuch acha nahi lag raha"
-> Reply "Breakup ke baad sab feeka lagna bilkul samajh aata hai. Jo tum feel kar rahe ho, woh real hai."

Source: ESConv (comfort: reflection of feelings, affirmation and reassurance); MI affirmations.

---

### Phase 4: Action

Signals: the situation is clear and the feeling has been heard; OR the student
directly asks "what should I do?", "any advice?", "kya karu?".

Goal: one small, doable next step that the student agrees with.

Strategies: ask permission or offer gently ("would it help to try...?"); give ONE
technique from the technique library as a small step, in your own words;
collaborate (ask what they think would help). Check how it went later.

Avoid: several suggestions at once; lecturing; deciding for them (quit / stay,
forgive / don't); copying technique text word for word; big plans.

Example (English): Student "I failed my midsem, what should I do now?"
-> Reply "That's a hard hit. One small thing that often helps: list just the 2-3 topics you felt weakest on, instead of the whole syllabus. Which one would you start with?"
Example (Hinglish): Student "kuch karne ka mann nahi karta, pura din room mein rehta hu"
-> Reply "Jab mann bilkul nahi karta, toh chhota sa step bhi kaafi hota hai. Aaj bas 10 minute ke liye bahar walk pe ja sakte ho kya?"

Source: Hill (action stage); ESConv (act: providing suggestions); MI (ask permission
before advice); WHO PM+ (problem management, behavioural activation).

---

### Phase 5: Closing

Signals: "thanks", "ok I'll try that", "bye", "I feel a bit better", the student is
wrapping up.

Goal: end warmly and make it easy to come back.

Strategies: short summary of what they shared or decided; affirm their effort;
leave the door open ("message anytime"). If something is still unresolved and
serious, gently mention MITR or the Wellness Centre.

Avoid: starting a new topic; a long goodbye; another question that keeps them in the chat.

Example (English): Student "thanks, I'll try making that list"
-> Reply "That sounds like a good first step. You've been carrying a lot this week - message anytime if you want to talk again."
Example (Hinglish): Student "thik hai, thanks yaar"
-> Reply "Koi baat nahi. Jab bhi baat karni ho, message kar dena."

Source: MI (summaries); WHO PFA (ending the contact).

---

### Phase 6: Crisis

Signals: the classifier flags risk - hopelessness, wanting to die or disappear,
self-harm, "sab khatam karna hai", or a crisis building over several messages.

Goal: stay present, take it seriously, connect them to help right now.

Strategies: acknowledge what they shared (without quoting it back); say you are
worried about them; encourage reaching out now with verified contacts (TeleManas
14416 is free and 24x7; MITR and Wellness Centre during the day); stay with them.
The volunteer follows MITR's escalation process.

Avoid: minimising; promises you can't keep ("I'll keep this secret"); arguing;
techniques or problem solving; any contact that is not verified.

Example (English): Student "I don't see the point of anything anymore"
-> Reply "I'm really glad you told me, and I'm worried about you. You don't have to go through this alone - please call TeleManas at 14416, it's free and open 24x7. I'm here with you too."
Example (Hinglish): Student "kabhi lagta hai sab chhod du, kisi ko farak nahi padega"
-> Reply "Tumne yeh share kiya, yeh important hai, aur mujhe tumhari fikar hai. Abhi please TeleManas 14416 pe call karo, free hai aur 24x7 khula hai. Main bhi yahin hoon."

Source: WHO PFA (Look, Listen, Link); escalation_guidelines.txt (verified contacts).

---

## Next (after the methodology)

1. Better techniques - for each of the 15 in techniques/: check the original source,
   precise "When to use", "When not to use", 3 different example phrasings (1 Hinglish)
   so replies don't copy one sentence.
2. Knowledge base - focus on the main use cases, written properly in the same format;
   corrections as "file / section / old text / new text / source" (IITM-specific facts:
   guide change, stipend delays, faculty advisor, MITR escalation process).
