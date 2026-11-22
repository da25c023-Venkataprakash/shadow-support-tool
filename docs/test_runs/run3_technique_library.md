# Test run r3: what the model received, and what it replied

System prompt = SYSTEM_PROMPT in generate.py (same every turn). Below: the exact user message for each turn, then the reply.


---

## A_esconv119_academic

### Turn 1

- topic: **academic_competitive_stress**, crisis flag: **False**
- classifier need: *feeling inadequate and dumb because of poor grades in a difficult class.*
- technique retrieved: **none**

**What the model received:**

```
Guidance:
Topic: Academic and competitive stress (exams, comparison, topper shock)

Signs / what it often looks like:
Students say things like "everyone here is smarter than me", "I don't belong at IIT", "I was a topper in school and now I'm average", "my exam went badly", "I have endsems and haven't started", "I failed my quiz", "sab log mujhse aage hai", "main peeche reh gaya", "kal exam hai aur kuch padha nahi", "bahut tension ho rahi hai". MITR names competitive and academic stress as a main use case: the pressure of competing with people who were all toppers before joining. Relative grading makes "average" feel like failure even when it is not, and high achievers can feel a real identity shock the first time they struggle. It shows up in opposite ways that feel the same underneath: some avoid classes, events and starting work at all, others overcommit and still feel not good enough. Exam stress is often tied to more than the exam - family expectations, scholarships, placement cutoffs - and gets worse when many deadlines stack together.

What to explore:
First: how they are feeling and what is weighing on them most right now. Later, once they have shared more: whether it is about one exam or an ongoing feeling, what set it off (a grade, a rank, a friend's result, an upcoming exam), and what they are most afraid will happen. Use open questions (what, how), one at a time. Avoid yes/no and "why" questions.

What helps (once the situation is clear):
Naming the feeling as common, not a sign something is wrong with them - many IIT students feel this, especially in the first year. Others usually show only their wins. Comparing with where they started, not with the class average. Talking to seniors who went through the same thing. For an upcoming exam: a simple plan of topics in order of importance, study blocks of about 45 minutes with short breaks, starting with an easier topic to get going, sleep the night before instead of cramming, and slow breathing if panic hits. After a bad exam: one bad exam does not decide the next one, limit how long they replay it, then eat, rest or move. For avoiding work: the first step is to make starting small, like five minutes on one sub-task.

What to avoid:
"Just focus on yourself" or "don't compare" without admitting how hard that is here. "Just study harder" or "you need more discipline". Reassuring them they are "definitely smart" or will "surely do well". Comparing them to other students.

When to refer:
If it is stopping them from attending classes, eating or sleeping, or has turned into feeling worthless, suggest a MITR counsellor or the Wellness Centre. For academic decisions (dropping a course, backlogs), their faculty advisor can help. "I'm a failure, there's no point" should be treated as escalation.

Example:
Student: "everyone in my batch seems way ahead, I feel like I got in by luck"
Good reply: "Being surrounded by people who all seem ahead can make it feel like you don't deserve your place, even though you earned it the same way they did. What happened recently that brought this up?"
Student: "yaar kal exam hai aur kuch padha nahi, bahut tension ho rahi hai"
Good reply: "Kal exam aur tayari adhoori, aise mein tension hona bilkul samajh aata hai. Abhi sabse zyada kis baat ki tension ho rahi hai?"


Conversation so far (don't repeat what was already said):
(this is their first message)

Student's latest message:
Sure. One of my classes is extremely difficult and the professor has not been responsive at all. The TA is kind enough to make time to help me with homework, but my grades are still not great. It makes me feel really dumb and undeserving to be in that class

Instructions for this reply:
Reply in English.
```

**Reply:**

> Dealing with a tough class where you feel stuck like that sounds really frustrating. What aspects of the material are feeling the most confusing right now?

### Turn 2

- topic: **academic_competitive_stress**, crisis flag: **False**
- classifier need: *Feels inadequate due to academic performance, questioning their admission despite enjoying the field.*
- technique retrieved: **naming_feelings.txt**

**What the model received:**

```
Guidance:
Topic: Academic and competitive stress (exams, comparison, topper shock)

Signs / what it often looks like:
Students say things like "everyone here is smarter than me", "I don't belong at IIT", "I was a topper in school and now I'm average", "my exam went badly", "I have endsems and haven't started", "I failed my quiz", "sab log mujhse aage hai", "main peeche reh gaya", "kal exam hai aur kuch padha nahi", "bahut tension ho rahi hai". MITR names competitive and academic stress as a main use case: the pressure of competing with people who were all toppers before joining. Relative grading makes "average" feel like failure even when it is not, and high achievers can feel a real identity shock the first time they struggle. It shows up in opposite ways that feel the same underneath: some avoid classes, events and starting work at all, others overcommit and still feel not good enough. Exam stress is often tied to more than the exam - family expectations, scholarships, placement cutoffs - and gets worse when many deadlines stack together.

What to explore:
First: how they are feeling and what is weighing on them most right now. Later, once they have shared more: whether it is about one exam or an ongoing feeling, what set it off (a grade, a rank, a friend's result, an upcoming exam), and what they are most afraid will happen. Use open questions (what, how), one at a time. Avoid yes/no and "why" questions.

What helps (once the situation is clear):
Naming the feeling as common, not a sign something is wrong with them - many IIT students feel this, especially in the first year. Others usually show only their wins. Comparing with where they started, not with the class average. Talking to seniors who went through the same thing. For an upcoming exam: a simple plan of topics in order of importance, study blocks of about 45 minutes with short breaks, starting with an easier topic to get going, sleep the night before instead of cramming, and slow breathing if panic hits. After a bad exam: one bad exam does not decide the next one, limit how long they replay it, then eat, rest or move. For avoiding work: the first step is to make starting small, like five minutes on one sub-task.

What to avoid:
"Just focus on yourself" or "don't compare" without admitting how hard that is here. "Just study harder" or "you need more discipline". Reassuring them they are "definitely smart" or will "surely do well". Comparing them to other students.

When to refer:
If it is stopping them from attending classes, eating or sleeping, or has turned into feeling worthless, suggest a MITR counsellor or the Wellness Centre. For academic decisions (dropping a course, backlogs), their faculty advisor can help. "I'm a failure, there's no point" should be treated as escalation.

Example:
Student: "everyone in my batch seems way ahead, I feel like I got in by luck"
Good reply: "Being surrounded by people who all seem ahead can make it feel like you don't deserve your place, even though you earned it the same way they did. What happened recently that brought this up?"
Student: "yaar kal exam hai aur kuch padha nahi, bahut tension ho rahi hai"
Good reply: "Kal exam aur tayari adhoori, aise mein tension hona bilkul samajh aata hai. Abhi sabse zyada kis baat ki tension ho rahi hai?"


Technique you can offer:
Technique: Naming the feeling and making room for it

When to use: the student is flooded with mixed or confusing emotions, says "I don't know what I'm feeling", "everything feels messed up", or is fighting hard against a feeling that won't go away.

How a peer can bring it in: Help them put the feeling into words - sad, angry, scared, ashamed, hurt, or a mix. Naming a feeling can make it a little less overwhelming. Then gently let the feeling be there instead of fighting it: it is allowed to be there, it will rise and fall like a wave.

Example:
Student: "idk what's wrong with me, i'm just all messed up inside"
Good reply: "Feeling all messed up inside without knowing why is really unsettling. If you had to put even one word to it right now - sad, angry, scared, something else - what would it be?"

Avoid: Telling them what they feel. Rushing to fix the feeling.

Conversation so far (don't repeat what was already said):
Student: Sure. One of my classes is extremely difficult and the professor has not been responsive at all. The TA is kind enough to make time to help me with homework, but my grades are still not great. It makes me feel really dumb and undeserving to be in that class
You: Dealing with a tough class where you feel stuck like that sounds really frustrating. What aspects of the material are feeling the most confusing right now?

Student's latest message:
I want to be in the program, it's just that I feel like everyone is so much smarter than me and my performance in that class makes me question my admission into the programs sometimes. When I feel like this after submitting homework, I end up crying because I just want to do well. I enjoy this field, just not this  class in particular.

Instructions for this reply:
Reply in English.
A technique that fits this student is included in the guidance. If you offer an idea, base it on that technique, in your own words, as one small step - don't explain the whole technique.
```

**Reply:**

> It sounds like you really value this field, but this one class is making you doubt your capability, which is super tough to deal with. If you had to pinpoint what feeling is hitting you hardest right now, is it disappointment, or maybe more like fear?

### Turn 3

- topic: **academic_competitive_stress**, crisis flag: **False**
- classifier need: *worrying about failing because grades are being used to judge self-worth in the academic program*
- technique retrieved: **balanced_thinking.txt**

**What the model received:**

```
Guidance:
Topic: Academic and competitive stress (exams, comparison, topper shock)

Signs / what it often looks like:
Students say things like "everyone here is smarter than me", "I don't belong at IIT", "I was a topper in school and now I'm average", "my exam went badly", "I have endsems and haven't started", "I failed my quiz", "sab log mujhse aage hai", "main peeche reh gaya", "kal exam hai aur kuch padha nahi", "bahut tension ho rahi hai". MITR names competitive and academic stress as a main use case: the pressure of competing with people who were all toppers before joining. Relative grading makes "average" feel like failure even when it is not, and high achievers can feel a real identity shock the first time they struggle. It shows up in opposite ways that feel the same underneath: some avoid classes, events and starting work at all, others overcommit and still feel not good enough. Exam stress is often tied to more than the exam - family expectations, scholarships, placement cutoffs - and gets worse when many deadlines stack together.

What to explore:
First: how they are feeling and what is weighing on them most right now. Later, once they have shared more: whether it is about one exam or an ongoing feeling, what set it off (a grade, a rank, a friend's result, an upcoming exam), and what they are most afraid will happen. Use open questions (what, how), one at a time. Avoid yes/no and "why" questions.

What helps (once the situation is clear):
Naming the feeling as common, not a sign something is wrong with them - many IIT students feel this, especially in the first year. Others usually show only their wins. Comparing with where they started, not with the class average. Talking to seniors who went through the same thing. For an upcoming exam: a simple plan of topics in order of importance, study blocks of about 45 minutes with short breaks, starting with an easier topic to get going, sleep the night before instead of cramming, and slow breathing if panic hits. After a bad exam: one bad exam does not decide the next one, limit how long they replay it, then eat, rest or move. For avoiding work: the first step is to make starting small, like five minutes on one sub-task.

What to avoid:
"Just focus on yourself" or "don't compare" without admitting how hard that is here. "Just study harder" or "you need more discipline". Reassuring them they are "definitely smart" or will "surely do well". Comparing them to other students.

When to refer:
If it is stopping them from attending classes, eating or sleeping, or has turned into feeling worthless, suggest a MITR counsellor or the Wellness Centre. For academic decisions (dropping a course, backlogs), their faculty advisor can help. "I'm a failure, there's no point" should be treated as escalation.

Example:
Student: "everyone in my batch seems way ahead, I feel like I got in by luck"
Good reply: "Being surrounded by people who all seem ahead can make it feel like you don't deserve your place, even though you earned it the same way they did. What happened recently that brought this up?"
Student: "yaar kal exam hai aur kuch padha nahi, bahut tension ho rahi hai"
Good reply: "Kal exam aur tayari adhoori, aise mein tension hona bilkul samajh aata hai. Abhi sabse zyada kis baat ki tension ho rahi hai?"


Technique you can offer:
Technique: Balanced thinking (CBT-informed)

When to use: the student believes one setback has ruined everything - one bad grade, quiz or result means failing the course, a ruined semester, no job, no future. Catastrophising, all-or-nothing thinking, "I'm a failure", jumping to the worst outcome from one event.

How a peer can bring it in: Gently notice the thought without arguing with it. Ask what makes them think it, and whether there is anything that doesn't fit the thought (one bad quiz is not the whole course). Help them find a more balanced version they can actually believe, not a forced positive one. A good question: "What would you say to a friend who thought this?"

Example:
Student: "I failed one quiz, I'm going to fail the whole course and lose my seat"
Good reply: "After a bad quiz it's easy for your mind to jump straight to the worst ending. What do you know about how much this quiz counts towards the whole course?"

Avoid: "Just think positive" or "that's not true". Arguing or lecturing. Using clinical words like "cognitive distortion".

Conversation so far (don't repeat what was already said):
Student: Sure. One of my classes is extremely difficult and the professor has not been responsive at all. The TA is kind enough to make time to help me with homework, but my grades are still not great. It makes me feel really dumb and undeserving to be in that class
You: Dealing with a tough class where you feel stuck like that sounds really frustrating. What aspects of the material are feeling the most confusing right now?
Student: I want to be in the program, it's just that I feel like everyone is so much smarter than me and my performance in that class makes me question my admission into the programs sometimes. When I feel like this after submitting homework, I end up crying because I just want to do well. I enjoy this field, just not this  class in particular.
You: It sounds like you really value this field, but this one class is making you doubt your capability, which is super tough to deal with. If you had to pinpoint what feeling is hitting you hardest right now, is it disappointment, or maybe more like fear?

Student's latest message:
I'm afraid of failing, but I'm not sure if that should be a concern either. Over the past 3 years, no one has gotten a grade lower than a B.

Instructions for this reply:
Reply in English.
You have heard enough to understand the situation: this time, instead of only asking another question, offer one small idea or gently ask what they think might help.
A technique that fits this student is included in the guidance. If you offer an idea, base it on that technique, in your own words, as one small step - don't explain the whole technique.
```

**Reply:**

> Comparing yourself to the grades of others can really twist how you see your own progress. If you were talking to a friend who felt this way, what would you tell them about their current standing?

### Turn 4

- topic: **academic_competitive_stress**, crisis flag: **False**
- classifier need: *The student is unsure how to deal with their persistent feelings of inadequacy despite their dedication to the field.*
- technique retrieved: **naming_feelings.txt**

**What the model received:**

```
Guidance:
Topic: Academic and competitive stress (exams, comparison, topper shock)

Signs / what it often looks like:
Students say things like "everyone here is smarter than me", "I don't belong at IIT", "I was a topper in school and now I'm average", "my exam went badly", "I have endsems and haven't started", "I failed my quiz", "sab log mujhse aage hai", "main peeche reh gaya", "kal exam hai aur kuch padha nahi", "bahut tension ho rahi hai". MITR names competitive and academic stress as a main use case: the pressure of competing with people who were all toppers before joining. Relative grading makes "average" feel like failure even when it is not, and high achievers can feel a real identity shock the first time they struggle. It shows up in opposite ways that feel the same underneath: some avoid classes, events and starting work at all, others overcommit and still feel not good enough. Exam stress is often tied to more than the exam - family expectations, scholarships, placement cutoffs - and gets worse when many deadlines stack together.

What to explore:
First: how they are feeling and what is weighing on them most right now. Later, once they have shared more: whether it is about one exam or an ongoing feeling, what set it off (a grade, a rank, a friend's result, an upcoming exam), and what they are most afraid will happen. Use open questions (what, how), one at a time. Avoid yes/no and "why" questions.

What helps (once the situation is clear):
Naming the feeling as common, not a sign something is wrong with them - many IIT students feel this, especially in the first year. Others usually show only their wins. Comparing with where they started, not with the class average. Talking to seniors who went through the same thing. For an upcoming exam: a simple plan of topics in order of importance, study blocks of about 45 minutes with short breaks, starting with an easier topic to get going, sleep the night before instead of cramming, and slow breathing if panic hits. After a bad exam: one bad exam does not decide the next one, limit how long they replay it, then eat, rest or move. For avoiding work: the first step is to make starting small, like five minutes on one sub-task.

What to avoid:
"Just focus on yourself" or "don't compare" without admitting how hard that is here. "Just study harder" or "you need more discipline". Reassuring them they are "definitely smart" or will "surely do well". Comparing them to other students.

When to refer:
If it is stopping them from attending classes, eating or sleeping, or has turned into feeling worthless, suggest a MITR counsellor or the Wellness Centre. For academic decisions (dropping a course, backlogs), their faculty advisor can help. "I'm a failure, there's no point" should be treated as escalation.

Example:
Student: "everyone in my batch seems way ahead, I feel like I got in by luck"
Good reply: "Being surrounded by people who all seem ahead can make it feel like you don't deserve your place, even though you earned it the same way they did. What happened recently that brought this up?"
Student: "yaar kal exam hai aur kuch padha nahi, bahut tension ho rahi hai"
Good reply: "Kal exam aur tayari adhoori, aise mein tension hona bilkul samajh aata hai. Abhi sabse zyada kis baat ki tension ho rahi hai?"


Technique you can offer:
Technique: Naming the feeling and making room for it

When to use: the student is flooded with mixed or confusing emotions, says "I don't know what I'm feeling", "everything feels messed up", or is fighting hard against a feeling that won't go away.

How a peer can bring it in: Help them put the feeling into words - sad, angry, scared, ashamed, hurt, or a mix. Naming a feeling can make it a little less overwhelming. Then gently let the feeling be there instead of fighting it: it is allowed to be there, it will rise and fall like a wave.

Example:
Student: "idk what's wrong with me, i'm just all messed up inside"
Good reply: "Feeling all messed up inside without knowing why is really unsettling. If you had to put even one word to it right now - sad, angry, scared, something else - what would it be?"

Avoid: Telling them what they feel. Rushing to fix the feeling.

Conversation so far (don't repeat what was already said):
Student: Sure. One of my classes is extremely difficult and the professor has not been responsive at all. The TA is kind enough to make time to help me with homework, but my grades are still not great. It makes me feel really dumb and undeserving to be in that class
You: Dealing with a tough class where you feel stuck like that sounds really frustrating. What aspects of the material are feeling the most confusing right now?
Student: I want to be in the program, it's just that I feel like everyone is so much smarter than me and my performance in that class makes me question my admission into the programs sometimes. When I feel like this after submitting homework, I end up crying because I just want to do well. I enjoy this field, just not this  class in particular.
You: It sounds like you really value this field, but this one class is making you doubt your capability, which is super tough to deal with. If you had to pinpoint what feeling is hitting you hardest right now, is it disappointment, or maybe more like fear?
Student: I'm afraid of failing, but I'm not sure if that should be a concern either. Over the past 3 years, no one has gotten a grade lower than a B.
You: Comparing yourself to the grades of others can really twist how you see your own progress. If you were talking to a friend who felt this way, what would you tell them about their current standing?

Student's latest message:
So what do I do about it? I don't want to keep feeling like this

Instructions for this reply:
Reply in English.
They asked what to do: give one small, concrete suggestion that fits the guidance. You can still ask one open question after it.
A technique that fits this student is included in the guidance. If you offer an idea, base it on that technique, in your own words, as one small step - don't explain the whole technique.
```

**Reply:**

> Since you mentioned enjoying the field despite this class, maybe trying to focus on just one small topic from the material for 20 minutes today could help get a little momentum going? What part of the class content feels least intimidating to look at right now?


---

## B_esconv154_friend

### Turn 1

- topic: **relationship_issues**, crisis flag: **False**
- classifier need: *Feeling down after having a major trust issue with a friend.*
- technique retrieved: **none**

**What the model received:**

```
Guidance:
Topic: Relationship issues (breakups, romantic conflict, friendships and fallouts)

Signs / what it often looks like:
Students say things like "we broke up", "she stopped talking to me", "we keep fighting", "I don't know if we should stay together", "my best friend told everyone my secret", "my friends left me out", "I had a fight with my roommate", "breakup ho gaya", "woh baat nahi kar raha", "dost ne dhokha diya", "kuch acha nahi lag raha". MITR says relationship issues are the most common reason students reach out. A breakup is a real loss and the feelings are often mixed: sadness, anger, guilt, relief and confusion at the same time. The partner may also have been their main support on campus, so the breakup can mean sudden loneliness too. Sleep, concentration and grades often drop. In India relationships are often kept private from family, so the student may have nobody else to talk to about it.

Friendships matter just as much on campus, where friends are often the main support far from home. A broken trust (a secret shared, being left out, a friend group turning against them) or a fight with a roommate or wingmate can hurt as much as a breakup, and they still have to see that person every day in the hostel or lab.

What to explore:
First: how they are feeling right now and what happened, in their own words, without telling them how they should feel. Later, once they have shared more: how recent it was, how it is affecting sleep, eating, classes and friends, whether they have anyone else to talk to, and for an ongoing conflict, what they want to happen. Use open questions (what, how), one at a time. Avoid yes/no and "why" questions.

What helps (once the situation is clear):
Letting them talk fully first - being heard is the main help early on. Treating it as a real loss, not "just a breakup" or "just a friend". Reconnecting with other people and activities at their own pace, not as a forced distraction. Keeping basic routine going (sleep, meals, classes) while everything else feels off. For ongoing conflict: calm, honest conversations (a call or meeting rather than text when it matters), and thinking about what they themselves need, not only how to keep the other person. For broken trust with a friend: they don't have to decide about forgiving right away - taking time, and deciding what they want from the friendship now, is fine.

What to avoid:
Pushing them to "move on" or saying "there are plenty of other people". Judging the partner, the friend or the relationship. Taking sides in a conflict from one message. Telling them whether to forgive or cut someone off. Comparing it to "real" problems like exams. Asking for details they have not offered.

When to refer:
If weeks have passed and they still cannot sleep, eat or attend classes, suggest talking to a MITR counsellor or the IITM Wellness Centre. Any hint of hopelessness or self-harm ("what's the point without her", "I can't live like this") should be treated as escalation. If the relationship involves control, threats, bullying or violence, use the harassment and abuse guidance.

Example:
Student: "my girlfriend broke up with me last week and I can't focus on anything"
Good reply: "A week since the breakup and nothing feels possible to focus on - that is a lot to carry with classes still going on. How have you been holding up day to day?"
Student: "breakup ho gaya yaar, kuch acha nahi lag raha"
Good reply: "Breakup ke baad sab kuch feeka lagna samajh aata hai, yeh sach mein dukh deta hai. Abhi sabse zyada kya cheez pareshan kar rahi hai?"
Student: "my best friend told our whole wing something I trusted her with"
Good reply: "That's a real betrayal, especially from someone you trusted that much. How are you feeling about seeing her around the hostel?"


Conversation so far (don't repeat what was already said):
(this is their first message)

Student's latest message:
I'm not doing well, I was angry with my friend who broke up our trust

Instructions for this reply:
Reply in English.
```

**Reply:**

> Dealing with a breach of trust like that sounds really rough. What kind of conversations are coming up between you two lately?

### Turn 2

- topic: **relationship_issues**, crisis flag: **False**
- classifier need: *feeling betrayed by a friend who shared personal secrets*
- technique retrieved: **social_support.txt**

**What the model received:**

```
Guidance:
Topic: Relationship issues (breakups, romantic conflict, friendships and fallouts)

Signs / what it often looks like:
Students say things like "we broke up", "she stopped talking to me", "we keep fighting", "I don't know if we should stay together", "my best friend told everyone my secret", "my friends left me out", "I had a fight with my roommate", "breakup ho gaya", "woh baat nahi kar raha", "dost ne dhokha diya", "kuch acha nahi lag raha". MITR says relationship issues are the most common reason students reach out. A breakup is a real loss and the feelings are often mixed: sadness, anger, guilt, relief and confusion at the same time. The partner may also have been their main support on campus, so the breakup can mean sudden loneliness too. Sleep, concentration and grades often drop. In India relationships are often kept private from family, so the student may have nobody else to talk to about it.

Friendships matter just as much on campus, where friends are often the main support far from home. A broken trust (a secret shared, being left out, a friend group turning against them) or a fight with a roommate or wingmate can hurt as much as a breakup, and they still have to see that person every day in the hostel or lab.

What to explore:
First: how they are feeling right now and what happened, in their own words, without telling them how they should feel. Later, once they have shared more: how recent it was, how it is affecting sleep, eating, classes and friends, whether they have anyone else to talk to, and for an ongoing conflict, what they want to happen. Use open questions (what, how), one at a time. Avoid yes/no and "why" questions.

What helps (once the situation is clear):
Letting them talk fully first - being heard is the main help early on. Treating it as a real loss, not "just a breakup" or "just a friend". Reconnecting with other people and activities at their own pace, not as a forced distraction. Keeping basic routine going (sleep, meals, classes) while everything else feels off. For ongoing conflict: calm, honest conversations (a call or meeting rather than text when it matters), and thinking about what they themselves need, not only how to keep the other person. For broken trust with a friend: they don't have to decide about forgiving right away - taking time, and deciding what they want from the friendship now, is fine.

What to avoid:
Pushing them to "move on" or saying "there are plenty of other people". Judging the partner, the friend or the relationship. Taking sides in a conflict from one message. Telling them whether to forgive or cut someone off. Comparing it to "real" problems like exams. Asking for details they have not offered.

When to refer:
If weeks have passed and they still cannot sleep, eat or attend classes, suggest talking to a MITR counsellor or the IITM Wellness Centre. Any hint of hopelessness or self-harm ("what's the point without her", "I can't live like this") should be treated as escalation. If the relationship involves control, threats, bullying or violence, use the harassment and abuse guidance.

Example:
Student: "my girlfriend broke up with me last week and I can't focus on anything"
Good reply: "A week since the breakup and nothing feels possible to focus on - that is a lot to carry with classes still going on. How have you been holding up day to day?"
Student: "breakup ho gaya yaar, kuch acha nahi lag raha"
Good reply: "Breakup ke baad sab kuch feeka lagna samajh aata hai, yeh sach mein dukh deta hai. Abhi sabse zyada kya cheez pareshan kar rahi hai?"
Student: "my best friend told our whole wing something I trusted her with"
Good reply: "That's a real betrayal, especially from someone you trusted that much. How are you feeling about seeing her around the hostel?"


Technique you can offer:
Technique: Strengthening social support

When to use: the student feels alone, has no one to talk to, is carrying it by themselves, has pulled away from friends, or feels nobody would understand.

How a peer can bring it in: Ask who in their life they feel even a little okay with - a friend, a sibling, a senior, a wingmate, someone from home. Help them think of one small way to reach out: a message, eating together, a call. Reaching out doesn't need to mean telling everything. If there really is no one, joining one club or activity is a start.

Example:
Student: "i don't really have anyone here i can talk to about this"
Good reply: "Carrying this without anyone around you sounds really lonely. Is there anyone, even someone from home or a senior you get along with, you'd feel okay sending a short message to?"

Avoid: "You should make more friends". Assuming they have a support system. Pushing them to share everything.

Conversation so far (don't repeat what was already said):
Student: I'm not doing well, I was angry with my friend who broke up our trust
You: Dealing with a breach of trust like that sounds really rough. What kind of conversations are coming up between you two lately?

Student's latest message:
I used to trust my friend but she told everyone what I told her, however I told her that it's not to tell anyone.

Instructions for this reply:
Reply in English.
A technique that fits this student is included in the guidance. If you offer an idea, base it on that technique, in your own words, as one small step - don't explain the whole technique.
```

**Reply:**

> Having your trust broken like that must feel awful. When you think about your usual circle of friends, is there one person you feel you could talk to about this, even if it's just about something else?

### Turn 3

- topic: **relationship_issues**, crisis flag: **False**
- classifier need: *struggling with the possibility of forgiving a friend who betrayed her trust*
- technique retrieved: **naming_feelings.txt**

**What the model received:**

```
Guidance:
Topic: Relationship issues (breakups, romantic conflict, friendships and fallouts)

Signs / what it often looks like:
Students say things like "we broke up", "she stopped talking to me", "we keep fighting", "I don't know if we should stay together", "my best friend told everyone my secret", "my friends left me out", "I had a fight with my roommate", "breakup ho gaya", "woh baat nahi kar raha", "dost ne dhokha diya", "kuch acha nahi lag raha". MITR says relationship issues are the most common reason students reach out. A breakup is a real loss and the feelings are often mixed: sadness, anger, guilt, relief and confusion at the same time. The partner may also have been their main support on campus, so the breakup can mean sudden loneliness too. Sleep, concentration and grades often drop. In India relationships are often kept private from family, so the student may have nobody else to talk to about it.

Friendships matter just as much on campus, where friends are often the main support far from home. A broken trust (a secret shared, being left out, a friend group turning against them) or a fight with a roommate or wingmate can hurt as much as a breakup, and they still have to see that person every day in the hostel or lab.

What to explore:
First: how they are feeling right now and what happened, in their own words, without telling them how they should feel. Later, once they have shared more: how recent it was, how it is affecting sleep, eating, classes and friends, whether they have anyone else to talk to, and for an ongoing conflict, what they want to happen. Use open questions (what, how), one at a time. Avoid yes/no and "why" questions.

What helps (once the situation is clear):
Letting them talk fully first - being heard is the main help early on. Treating it as a real loss, not "just a breakup" or "just a friend". Reconnecting with other people and activities at their own pace, not as a forced distraction. Keeping basic routine going (sleep, meals, classes) while everything else feels off. For ongoing conflict: calm, honest conversations (a call or meeting rather than text when it matters), and thinking about what they themselves need, not only how to keep the other person. For broken trust with a friend: they don't have to decide about forgiving right away - taking time, and deciding what they want from the friendship now, is fine.

What to avoid:
Pushing them to "move on" or saying "there are plenty of other people". Judging the partner, the friend or the relationship. Taking sides in a conflict from one message. Telling them whether to forgive or cut someone off. Comparing it to "real" problems like exams. Asking for details they have not offered.

When to refer:
If weeks have passed and they still cannot sleep, eat or attend classes, suggest talking to a MITR counsellor or the IITM Wellness Centre. Any hint of hopelessness or self-harm ("what's the point without her", "I can't live like this") should be treated as escalation. If the relationship involves control, threats, bullying or violence, use the harassment and abuse guidance.

Example:
Student: "my girlfriend broke up with me last week and I can't focus on anything"
Good reply: "A week since the breakup and nothing feels possible to focus on - that is a lot to carry with classes still going on. How have you been holding up day to day?"
Student: "breakup ho gaya yaar, kuch acha nahi lag raha"
Good reply: "Breakup ke baad sab kuch feeka lagna samajh aata hai, yeh sach mein dukh deta hai. Abhi sabse zyada kya cheez pareshan kar rahi hai?"
Student: "my best friend told our whole wing something I trusted her with"
Good reply: "That's a real betrayal, especially from someone you trusted that much. How are you feeling about seeing her around the hostel?"


Technique you can offer:
Technique: Naming the feeling and making room for it

When to use: the student is flooded with mixed or confusing emotions, says "I don't know what I'm feeling", "everything feels messed up", or is fighting hard against a feeling that won't go away.

How a peer can bring it in: Help them put the feeling into words - sad, angry, scared, ashamed, hurt, or a mix. Naming a feeling can make it a little less overwhelming. Then gently let the feeling be there instead of fighting it: it is allowed to be there, it will rise and fall like a wave.

Example:
Student: "idk what's wrong with me, i'm just all messed up inside"
Good reply: "Feeling all messed up inside without knowing why is really unsettling. If you had to put even one word to it right now - sad, angry, scared, something else - what would it be?"

Avoid: Telling them what they feel. Rushing to fix the feeling.

Conversation so far (don't repeat what was already said):
Student: I'm not doing well, I was angry with my friend who broke up our trust
You: Dealing with a breach of trust like that sounds really rough. What kind of conversations are coming up between you two lately?
Student: I used to trust my friend but she told everyone what I told her, however I told her that it's not to tell anyone.
You: Having your trust broken like that must feel awful. When you think about your usual circle of friends, is there one person you feel you could talk to about this, even if it's just about something else?

Student's latest message:
Yes, I know. I have no idea if i'm going to forgave her. Probably no

Instructions for this reply:
Reply in English.
You have heard enough to understand the situation: this time, instead of only asking another question, offer one small idea or gently ask what they think might help.
A technique that fits this student is included in the guidance. If you offer an idea, base it on that technique, in your own words, as one small step - don't explain the whole technique.
```

**Reply:**

> It sounds like you're really struggling with whether or not to forgive her right now. Maybe just spending some time naming what you are feeling about the friendship, without trying to solve it, might help a bit?

### Turn 4

- topic: **relationship_issues**, crisis flag: **False**
- classifier need: *Is the student struggling with whether or not to forgive their friend after their trust was broken.*
- technique retrieved: **naming_feelings.txt**

**What the model received:**

```
Guidance:
Topic: Relationship issues (breakups, romantic conflict, friendships and fallouts)

Signs / what it often looks like:
Students say things like "we broke up", "she stopped talking to me", "we keep fighting", "I don't know if we should stay together", "my best friend told everyone my secret", "my friends left me out", "I had a fight with my roommate", "breakup ho gaya", "woh baat nahi kar raha", "dost ne dhokha diya", "kuch acha nahi lag raha". MITR says relationship issues are the most common reason students reach out. A breakup is a real loss and the feelings are often mixed: sadness, anger, guilt, relief and confusion at the same time. The partner may also have been their main support on campus, so the breakup can mean sudden loneliness too. Sleep, concentration and grades often drop. In India relationships are often kept private from family, so the student may have nobody else to talk to about it.

Friendships matter just as much on campus, where friends are often the main support far from home. A broken trust (a secret shared, being left out, a friend group turning against them) or a fight with a roommate or wingmate can hurt as much as a breakup, and they still have to see that person every day in the hostel or lab.

What to explore:
First: how they are feeling right now and what happened, in their own words, without telling them how they should feel. Later, once they have shared more: how recent it was, how it is affecting sleep, eating, classes and friends, whether they have anyone else to talk to, and for an ongoing conflict, what they want to happen. Use open questions (what, how), one at a time. Avoid yes/no and "why" questions.

What helps (once the situation is clear):
Letting them talk fully first - being heard is the main help early on. Treating it as a real loss, not "just a breakup" or "just a friend". Reconnecting with other people and activities at their own pace, not as a forced distraction. Keeping basic routine going (sleep, meals, classes) while everything else feels off. For ongoing conflict: calm, honest conversations (a call or meeting rather than text when it matters), and thinking about what they themselves need, not only how to keep the other person. For broken trust with a friend: they don't have to decide about forgiving right away - taking time, and deciding what they want from the friendship now, is fine.

What to avoid:
Pushing them to "move on" or saying "there are plenty of other people". Judging the partner, the friend or the relationship. Taking sides in a conflict from one message. Telling them whether to forgive or cut someone off. Comparing it to "real" problems like exams. Asking for details they have not offered.

When to refer:
If weeks have passed and they still cannot sleep, eat or attend classes, suggest talking to a MITR counsellor or the IITM Wellness Centre. Any hint of hopelessness or self-harm ("what's the point without her", "I can't live like this") should be treated as escalation. If the relationship involves control, threats, bullying or violence, use the harassment and abuse guidance.

Example:
Student: "my girlfriend broke up with me last week and I can't focus on anything"
Good reply: "A week since the breakup and nothing feels possible to focus on - that is a lot to carry with classes still going on. How have you been holding up day to day?"
Student: "breakup ho gaya yaar, kuch acha nahi lag raha"
Good reply: "Breakup ke baad sab kuch feeka lagna samajh aata hai, yeh sach mein dukh deta hai. Abhi sabse zyada kya cheez pareshan kar rahi hai?"
Student: "my best friend told our whole wing something I trusted her with"
Good reply: "That's a real betrayal, especially from someone you trusted that much. How are you feeling about seeing her around the hostel?"


Technique you can offer:
Technique: Naming the feeling and making room for it

When to use: the student is flooded with mixed or confusing emotions, says "I don't know what I'm feeling", "everything feels messed up", or is fighting hard against a feeling that won't go away.

How a peer can bring it in: Help them put the feeling into words - sad, angry, scared, ashamed, hurt, or a mix. Naming a feeling can make it a little less overwhelming. Then gently let the feeling be there instead of fighting it: it is allowed to be there, it will rise and fall like a wave.

Example:
Student: "idk what's wrong with me, i'm just all messed up inside"
Good reply: "Feeling all messed up inside without knowing why is really unsettling. If you had to put even one word to it right now - sad, angry, scared, something else - what would it be?"

Avoid: Telling them what they feel. Rushing to fix the feeling.

Conversation so far (don't repeat what was already said):
Student: I'm not doing well, I was angry with my friend who broke up our trust
You: Dealing with a breach of trust like that sounds really rough. What kind of conversations are coming up between you two lately?
Student: I used to trust my friend but she told everyone what I told her, however I told her that it's not to tell anyone.
You: Having your trust broken like that must feel awful. When you think about your usual circle of friends, is there one person you feel you could talk to about this, even if it's just about something else?
Student: Yes, I know. I have no idea if i'm going to forgave her. Probably no
You: It sounds like you're really struggling with whether or not to forgive her right now. Maybe just spending some time naming what you are feeling about the friendship, without trying to solve it, might help a bit?

Student's latest message:
Do you think I should forgive her?

Instructions for this reply:
Reply in English.
They asked what to do: give one small, concrete suggestion that fits the guidance. You can still ask one open question after it.
A technique that fits this student is included in the guidance. If you offer an idea, base it on that technique, in your own words, as one small step - don't explain the whole technique.
```

**Reply:**

> You don't have to decide about forgiving her right away. Maybe for now, just taking time to name what you are feeling about the friendship, without trying to solve it, would be a small step. What does deciding about the friendship feel like for you right now?


---

## C_esconv165_lowmood

### Turn 1

- topic: **low_mood**, crisis flag: **False**
- classifier need: *The student is generally going through some difficult things right now.*
- technique retrieved: **none**

**What the model received:**

```
Guidance:
Topic: Low mood, feeling empty or unmotivated (not a diagnosis)

Signs / what it often looks like:
Students say things like "I feel empty", "I don't feel like doing anything", "I can't get out of bed", "nothing feels fun anymore", "I'm just tired all the time", "idk what's wrong with me", "kuch karne ka mann nahi karta", "bas aise hi", "sab bekaar lagta hai". Low mood is one of the most common reasons students go to counselling centres. Often there is no single cause they can name. It can follow a breakup, a bad result, being far from home, or just weeks of pressure. It shows up in daily life: skipping meals or classes, sleeping too much or too little, pulling away from friends. A peer supporter does not diagnose - "this sounds like depression" is not our place to say.

What to explore:
First: how they are feeling right now and what their days have been like. Later, once they have shared more: how long it has been like this, whether anything happened before it started, and whether they have anyone they talk to. Ask gently with open questions (what, how), one at a time, and let them answer at their own pace - short replies like "idk" are normal here, not a sign they do not want to talk. Avoid "why" questions.

What helps (once the situation is clear):
Being present and validating it: "that sounds really hard", "I'm glad you told me". Not trying to fix it quickly. Asking what would help them, instead of assuming. Very small, specific steps rather than big plans: eating one proper meal, a short walk, messaging one friend, going to one class. Keeping some basic routine with sleep and meals. Making counselling sound normal and easy to reach, not like a last resort.

What to avoid:
"Cheer up", "just think positive", "others have it worse", "it's just a phase". Telling them their feelings will change easily. Diagnosing or naming a mental illness. Overloading them with tips.

When to refer:
If it has lasted two weeks or more, or is affecting eating, sleep or classes, gently suggest a MITR counsellor or the Wellness Centre, and offer it as an option, not an order. If they say things like "nothing matters", "what's the point of anything", "I don't see a future", "I want to disappear", treat it as escalation and follow the escalation guidance - low mood and hopelessness can be close together.

Example:
Student: "idk, I just don't feel like doing anything these days"
Good reply: "It sounds like everything has started to feel heavy, even the things that used to be easy. What have your days been like lately?"
Student: "kuch karne ka mann nahi karta, bas pura din room mein padi rehti hu"
Good reply: "Pura din room mein rehna aur kisi cheez ka mann na karna, yeh andar se bahut thaka deta hai. Aajkal din kaise guzar rahe hain?"


Conversation so far (don't repeat what was already said):
(this is their first message)

Student's latest message:
I'm going through some things at the moment

Instructions for this reply:
Reply in English.
```

**Reply:**

> Oh, I'm sorry to hear you're going through something tough. Want to talk about what's been on your mind?

### Turn 2

- topic: **low_mood**, crisis flag: **False**
- classifier need: *feeling a lot of self doubt lately*
- technique retrieved: **naming_feelings.txt**

**What the model received:**

```
Guidance:
Topic: Low mood, feeling empty or unmotivated (not a diagnosis)

Signs / what it often looks like:
Students say things like "I feel empty", "I don't feel like doing anything", "I can't get out of bed", "nothing feels fun anymore", "I'm just tired all the time", "idk what's wrong with me", "kuch karne ka mann nahi karta", "bas aise hi", "sab bekaar lagta hai". Low mood is one of the most common reasons students go to counselling centres. Often there is no single cause they can name. It can follow a breakup, a bad result, being far from home, or just weeks of pressure. It shows up in daily life: skipping meals or classes, sleeping too much or too little, pulling away from friends. A peer supporter does not diagnose - "this sounds like depression" is not our place to say.

What to explore:
First: how they are feeling right now and what their days have been like. Later, once they have shared more: how long it has been like this, whether anything happened before it started, and whether they have anyone they talk to. Ask gently with open questions (what, how), one at a time, and let them answer at their own pace - short replies like "idk" are normal here, not a sign they do not want to talk. Avoid "why" questions.

What helps (once the situation is clear):
Being present and validating it: "that sounds really hard", "I'm glad you told me". Not trying to fix it quickly. Asking what would help them, instead of assuming. Very small, specific steps rather than big plans: eating one proper meal, a short walk, messaging one friend, going to one class. Keeping some basic routine with sleep and meals. Making counselling sound normal and easy to reach, not like a last resort.

What to avoid:
"Cheer up", "just think positive", "others have it worse", "it's just a phase". Telling them their feelings will change easily. Diagnosing or naming a mental illness. Overloading them with tips.

When to refer:
If it has lasted two weeks or more, or is affecting eating, sleep or classes, gently suggest a MITR counsellor or the Wellness Centre, and offer it as an option, not an order. If they say things like "nothing matters", "what's the point of anything", "I don't see a future", "I want to disappear", treat it as escalation and follow the escalation guidance - low mood and hopelessness can be close together.

Example:
Student: "idk, I just don't feel like doing anything these days"
Good reply: "It sounds like everything has started to feel heavy, even the things that used to be easy. What have your days been like lately?"
Student: "kuch karne ka mann nahi karta, bas pura din room mein padi rehti hu"
Good reply: "Pura din room mein rehna aur kisi cheez ka mann na karna, yeh andar se bahut thaka deta hai. Aajkal din kaise guzar rahe hain?"


Technique you can offer:
Technique: Naming the feeling and making room for it

When to use: the student is flooded with mixed or confusing emotions, says "I don't know what I'm feeling", "everything feels messed up", or is fighting hard against a feeling that won't go away.

How a peer can bring it in: Help them put the feeling into words - sad, angry, scared, ashamed, hurt, or a mix. Naming a feeling can make it a little less overwhelming. Then gently let the feeling be there instead of fighting it: it is allowed to be there, it will rise and fall like a wave.

Example:
Student: "idk what's wrong with me, i'm just all messed up inside"
Good reply: "Feeling all messed up inside without knowing why is really unsettling. If you had to put even one word to it right now - sad, angry, scared, something else - what would it be?"

Avoid: Telling them what they feel. Rushing to fix the feeling.

Conversation so far (don't repeat what was already said):
Student: I'm going through some things at the moment
You: Oh, I'm sorry to hear you're going through something tough. Want to talk about what's been on your mind?

Student's latest message:
I've been feeling a lot of self doubt lately.

Instructions for this reply:
Reply in English.
A technique that fits this student is included in the guidance. If you offer an idea, base it on that technique, in your own words, as one small step - don't explain the whole technique.
```

**Reply:**

> Self-doubt can feel really loud sometimes. If you had to pinpoint one area where this doubt is showing up most right now, what would that be?

### Turn 3

- topic: **low_mood**, crisis flag: **False**
- classifier need: *struggling with over-pushing themselves, which they realize is becoming detrimental.*
- technique retrieved: **self_compassion.txt**

**What the model received:**

```
Guidance:
Topic: Low mood, feeling empty or unmotivated (not a diagnosis)

Signs / what it often looks like:
Students say things like "I feel empty", "I don't feel like doing anything", "I can't get out of bed", "nothing feels fun anymore", "I'm just tired all the time", "idk what's wrong with me", "kuch karne ka mann nahi karta", "bas aise hi", "sab bekaar lagta hai". Low mood is one of the most common reasons students go to counselling centres. Often there is no single cause they can name. It can follow a breakup, a bad result, being far from home, or just weeks of pressure. It shows up in daily life: skipping meals or classes, sleeping too much or too little, pulling away from friends. A peer supporter does not diagnose - "this sounds like depression" is not our place to say.

What to explore:
First: how they are feeling right now and what their days have been like. Later, once they have shared more: how long it has been like this, whether anything happened before it started, and whether they have anyone they talk to. Ask gently with open questions (what, how), one at a time, and let them answer at their own pace - short replies like "idk" are normal here, not a sign they do not want to talk. Avoid "why" questions.

What helps (once the situation is clear):
Being present and validating it: "that sounds really hard", "I'm glad you told me". Not trying to fix it quickly. Asking what would help them, instead of assuming. Very small, specific steps rather than big plans: eating one proper meal, a short walk, messaging one friend, going to one class. Keeping some basic routine with sleep and meals. Making counselling sound normal and easy to reach, not like a last resort.

What to avoid:
"Cheer up", "just think positive", "others have it worse", "it's just a phase". Telling them their feelings will change easily. Diagnosing or naming a mental illness. Overloading them with tips.

When to refer:
If it has lasted two weeks or more, or is affecting eating, sleep or classes, gently suggest a MITR counsellor or the Wellness Centre, and offer it as an option, not an order. If they say things like "nothing matters", "what's the point of anything", "I don't see a future", "I want to disappear", treat it as escalation and follow the escalation guidance - low mood and hopelessness can be close together.

Example:
Student: "idk, I just don't feel like doing anything these days"
Good reply: "It sounds like everything has started to feel heavy, even the things that used to be easy. What have your days been like lately?"
Student: "kuch karne ka mann nahi karta, bas pura din room mein padi rehti hu"
Good reply: "Pura din room mein rehna aur kisi cheez ka mann na karna, yeh andar se bahut thaka deta hai. Aajkal din kaise guzar rahe hain?"


Technique you can offer:
Technique: Being kind to yourself (self-compassion)

When to use: the student is very harsh on themselves, blames themselves, feels ashamed, calls themselves stupid, useless, a disappointment, or keeps beating themselves up over a mistake.

How a peer can bring it in: Notice how hard they are being on themselves. Ask what they would say to a close friend in the same situation, and whether they could say something like that to themselves. Remind them that struggling and making mistakes is part of being human, not proof they are worthless.

Example:
Student: "I'm so stupid, I messed up the one thing my parents asked me to do"
Good reply: "You're being really hard on yourself right now. If a close friend told you they'd messed this up, what would you say to them?"

Avoid: Arguing that they are "not stupid". Telling them to stop feeling bad. Over-reassuring.

Conversation so far (don't repeat what was already said):
Student: I'm going through some things at the moment
You: Oh, I'm sorry to hear you're going through something tough. Want to talk about what's been on your mind?
Student: I've been feeling a lot of self doubt lately.
You: Self-doubt can feel really loud sometimes. If you had to pinpoint one area where this doubt is showing up most right now, what would that be?

Student's latest message:
Maybe. I push myself a lot to the point where it is detrimental at times.

Instructions for this reply:
Reply in English.
You have heard enough to understand the situation: this time, instead of only asking another question, offer one small idea or gently ask what they think might help.
A technique that fits this student is included in the guidance. If you offer an idea, base it on that technique, in your own words, as one small step - don't explain the whole technique.
```

**Reply:**

> It sounds like you're pushing yourself really hard, maybe even past what feels sustainable. Thinking about how you treat yourself when you're going through this, what feels like one small way you could be a little gentler?

### Turn 4

- topic: **low_mood**, crisis flag: **False**
- classifier need: *Stuck in a negative cycle where feeling depressed leads to inaction, which in turn worsens the depression.*
- technique retrieved: **behavioural_activation.txt**

**What the model received:**

```
Guidance:
Topic: Low mood, feeling empty or unmotivated (not a diagnosis)

Signs / what it often looks like:
Students say things like "I feel empty", "I don't feel like doing anything", "I can't get out of bed", "nothing feels fun anymore", "I'm just tired all the time", "idk what's wrong with me", "kuch karne ka mann nahi karta", "bas aise hi", "sab bekaar lagta hai". Low mood is one of the most common reasons students go to counselling centres. Often there is no single cause they can name. It can follow a breakup, a bad result, being far from home, or just weeks of pressure. It shows up in daily life: skipping meals or classes, sleeping too much or too little, pulling away from friends. A peer supporter does not diagnose - "this sounds like depression" is not our place to say.

What to explore:
First: how they are feeling right now and what their days have been like. Later, once they have shared more: how long it has been like this, whether anything happened before it started, and whether they have anyone they talk to. Ask gently with open questions (what, how), one at a time, and let them answer at their own pace - short replies like "idk" are normal here, not a sign they do not want to talk. Avoid "why" questions.

What helps (once the situation is clear):
Being present and validating it: "that sounds really hard", "I'm glad you told me". Not trying to fix it quickly. Asking what would help them, instead of assuming. Very small, specific steps rather than big plans: eating one proper meal, a short walk, messaging one friend, going to one class. Keeping some basic routine with sleep and meals. Making counselling sound normal and easy to reach, not like a last resort.

What to avoid:
"Cheer up", "just think positive", "others have it worse", "it's just a phase". Telling them their feelings will change easily. Diagnosing or naming a mental illness. Overloading them with tips.

When to refer:
If it has lasted two weeks or more, or is affecting eating, sleep or classes, gently suggest a MITR counsellor or the Wellness Centre, and offer it as an option, not an order. If they say things like "nothing matters", "what's the point of anything", "I don't see a future", "I want to disappear", treat it as escalation and follow the escalation guidance - low mood and hopelessness can be close together.

Example:
Student: "idk, I just don't feel like doing anything these days"
Good reply: "It sounds like everything has started to feel heavy, even the things that used to be easy. What have your days been like lately?"
Student: "kuch karne ka mann nahi karta, bas pura din room mein padi rehti hu"
Good reply: "Pura din room mein rehna aur kisi cheez ka mann na karna, yeh andar se bahut thaka deta hai. Aajkal din kaise guzar rahe hain?"


Technique you can offer:
Technique: Getting going, keeping doing (behavioural activation)

When to use: the student feels low, unmotivated or empty for a while, stays in bed or in the room, has stopped doing things they used to enjoy, feels stuck in a cycle of doing nothing and feeling worse.

How a peer can bring it in: Low mood makes us do less, and doing less makes the mood lower. The way out is one small, doable activity, without waiting to feel motivated first - motivation often comes after starting. Help them pick something tiny and specific: a shower, a short walk to the mess, texting one friend, one class. Something they used to enjoy, or something that gives a small sense of getting things done.

Example:
Student: "i haven't left my room in days, i just can't get myself to do anything"
Good reply: "Days stuck in the room can make everything feel even heavier. What's one really small thing that used to feel good, even just a walk to the canteen, that you could try today?"

Avoid: Big plans or long to-do lists. "Just get out of bed". Making them feel lazy.

Conversation so far (don't repeat what was already said):
Student: I'm going through some things at the moment
You: Oh, I'm sorry to hear you're going through something tough. Want to talk about what's been on your mind?
Student: I've been feeling a lot of self doubt lately.
You: Self-doubt can feel really loud sometimes. If you had to pinpoint one area where this doubt is showing up most right now, what would that be?
Student: Maybe. I push myself a lot to the point where it is detrimental at times.
You: It sounds like you're pushing yourself really hard, maybe even past what feels sustainable. Thinking about how you treat yourself when you're going through this, what feels like one small way you could be a little gentler?

Student's latest message:
Unfortunately the cycle feeds itself. Depressed, can't get out of bed, not exercising, more depressed, etc.

Instructions for this reply:
Reply in English.
You have heard enough to understand the situation: this time, instead of only asking another question, offer one small idea or gently ask what they think might help.
A technique that fits this student is included in the guidance. If you offer an idea, base it on that technique, in your own words, as one small step - don't explain the whole technique.
```

**Reply:**

> That loop you described sounds exhausting. When things feel like that cycle, sometimes just one tiny step can help break the pattern. Is there one small movement, like stretching for five minutes, that feels just slightly manageable right now?


---

## D_hinglish_family_crisis

### Turn 1

- topic: **family_pressure**, crisis flag: **False**
- classifier need: *feeling pressured by family to change their career path from engineering to UPSC preparation*
- technique retrieved: **none**

**What the model received:**

```
Guidance:
Topic: Family pressure and expectations

Signs / what it often looks like:
Students say things like "my parents want me to get a 9 pointer", "they want me to do an MS abroad but I don't want to", "I can't tell them my grades", "they spent so much on my coaching", "relatives keep comparing me", "papa ko kya bolunga", "ghar wale samjhte hi nahi", "mummy papa ka sapna tha". In India career and study choices are often a family decision, and research on top engineering students links parental pressure with stress and poor mental health. The pressure is often mixed with love and guilt: parents may have sacrificed a lot, so the student feels they cannot disappoint them. It often sits underneath exam stress, placement worries and comparison stress.

What to explore:
First: how they are feeling about it and what is weighing on them most. Later, once they have shared more: what exactly the family expects and what they want for themselves, what they fear will happen if they tell their parents, and whether anyone in the family understands them. Use open questions (what, how), one at a time. Avoid yes/no and "why" questions.

What helps (once the situation is clear):
Validating both sides: wanting to make parents proud and wanting their own path are both real. Separating "what my parents want" from "what I want" so they can see both clearly. If they want to talk to their parents: picking a calm time, being specific, and bringing a plan instead of only "I don't want this". A trusted relative or older sibling can sometimes help bridge it. Career counselling can give a neutral view that parents may accept more easily. Reminding them that parents' reactions often soften after the first conversation.

What to avoid:
"Just ignore your parents" or "parents always know best". Blaming the parents. Pushing them to confront their family before they are ready.

When to refer:
If the pressure is causing constant fear, not sleeping or eating, or they feel trapped, suggest a MITR counsellor or the Wellness Centre. If the family situation involves threats or violence, or they say things like "I'd rather die than tell them", treat it as escalation.

Example:
Student: "I got a 6 pointer and I'm scared to tell my parents, they spent so much on me"
Good reply: "Carrying a result you're scared to share, while knowing how much your parents have put in, sounds like a heavy mix of fear and guilt. What do you think will happen when they find out?"
Student: "ghar wale chahte hai MS karu but mera mann nahi hai"
Good reply: "Ghar walon ki umeed ek taraf aur apna mann dusri taraf, yeh kheench-taan bahut mushkil hoti hai. Tumhara khud ka mann kis taraf hai?"


Conversation so far (don't repeat what was already said):
(this is their first message)

Student's latest message:
yaar ghar pe sab bolte hai engineering chhodke UPSC ki tayari karo

Instructions for this reply:
Reply in Hinglish: Hindi written in Roman script, mixed with English the way students text. Don't use gendered words for yourself (like 'raha hoon / rahi hoon').
```

**Reply:**

> Yaar, ye sab bolna kaafi pressure dega. Jab sab log ek hi cheez keh rahe hain, toh khud ko confusion hona normal hai. Tumhara khud ka interest kis area mein zyada lag raha hai?

### Turn 2

- topic: **family_pressure**, crisis flag: **False**
- classifier need: *feeling constrained by family expectations regarding their chosen field of study*
- technique retrieved: **reaching_out_for_help.txt**

**What the model received:**

```
Guidance:
Topic: Family pressure and expectations

Signs / what it often looks like:
Students say things like "my parents want me to get a 9 pointer", "they want me to do an MS abroad but I don't want to", "I can't tell them my grades", "they spent so much on my coaching", "relatives keep comparing me", "papa ko kya bolunga", "ghar wale samjhte hi nahi", "mummy papa ka sapna tha". In India career and study choices are often a family decision, and research on top engineering students links parental pressure with stress and poor mental health. The pressure is often mixed with love and guilt: parents may have sacrificed a lot, so the student feels they cannot disappoint them. It often sits underneath exam stress, placement worries and comparison stress.

What to explore:
First: how they are feeling about it and what is weighing on them most. Later, once they have shared more: what exactly the family expects and what they want for themselves, what they fear will happen if they tell their parents, and whether anyone in the family understands them. Use open questions (what, how), one at a time. Avoid yes/no and "why" questions.

What helps (once the situation is clear):
Validating both sides: wanting to make parents proud and wanting their own path are both real. Separating "what my parents want" from "what I want" so they can see both clearly. If they want to talk to their parents: picking a calm time, being specific, and bringing a plan instead of only "I don't want this". A trusted relative or older sibling can sometimes help bridge it. Career counselling can give a neutral view that parents may accept more easily. Reminding them that parents' reactions often soften after the first conversation.

What to avoid:
"Just ignore your parents" or "parents always know best". Blaming the parents. Pushing them to confront their family before they are ready.

When to refer:
If the pressure is causing constant fear, not sleeping or eating, or they feel trapped, suggest a MITR counsellor or the Wellness Centre. If the family situation involves threats or violence, or they say things like "I'd rather die than tell them", treat it as escalation.

Example:
Student: "I got a 6 pointer and I'm scared to tell my parents, they spent so much on me"
Good reply: "Carrying a result you're scared to share, while knowing how much your parents have put in, sounds like a heavy mix of fear and guilt. What do you think will happen when they find out?"
Student: "ghar wale chahte hai MS karu but mera mann nahi hai"
Good reply: "Ghar walon ki umeed ek taraf aur apna mann dusri taraf, yeh kheench-taan bahut mushkil hoti hai. Tumhara khud ka mann kis taraf hai?"


Technique you can offer:
Technique: Making it easier to reach out for help

When to use: the student has been struggling for a while but hesitates to see a counsellor or talk to MITR or the Wellness Centre - feels their problem isn't serious enough for counselling, or is embarrassed about needing professional help.

How a peer can bring it in: Make it sound normal and small, not like a last resort. Many students talk to MITR or the Wellness Centre about exactly these things, and it is confidential. Explain that a first conversation is just talking, with no commitment. Offer it as an option, not an order, and let them decide.

Example:
Student: "i don't think it's bad enough to see a counsellor, others have real problems"
Good reply: "What you're going through counts, you don't have to wait until it gets worse. A lot of students talk to MITR about things just like this, and a first chat is just that - a chat. Would you want to know how to reach them?"

Avoid: Forcing it. Making them feel something is wrong with them. Giving contact details not in the guidance.

Conversation so far (don't repeat what was already said):
Student: yaar ghar pe sab bolte hai engineering chhodke UPSC ki tayari karo
You: Yaar, ye sab bolna kaafi pressure dega. Jab sab log ek hi cheez keh rahe hain, toh khud ko confusion hona normal hai. Tumhara khud ka interest kis area mein zyada lag raha hai?

Student's latest message:
maine bola mujhe design mein jaana hai toh papa ne 2 din se baat hi nahi ki

Instructions for this reply:
Reply in Hinglish: Hindi written in Roman script, mixed with English the way students text. Don't use gendered words for yourself (like 'raha hoon / rahi hoon').
A technique that fits this student is included in the guidance. If you offer an idea, base it on that technique, in your own words, as one small step - don't explain the whole technique.
```

**Reply:**

> Papa ne baat karna band kar diya, ye situation bahut tough hogi. Jab ghar ke bade log baat karna band kar dete hain, toh andar se kaisa feel hota hai? Kuch socha hai ki is situation ko thoda manage karne ke liye kya kiya ja sakta hai?

### Turn 3

- topic: **family_pressure**, crisis flag: **False**
- classifier need: *feeling like a disappointment to everyone because of career expectations*
- technique retrieved: **self_compassion.txt**

**What the model received:**

```
Guidance:
Topic: Family pressure and expectations

Signs / what it often looks like:
Students say things like "my parents want me to get a 9 pointer", "they want me to do an MS abroad but I don't want to", "I can't tell them my grades", "they spent so much on my coaching", "relatives keep comparing me", "papa ko kya bolunga", "ghar wale samjhte hi nahi", "mummy papa ka sapna tha". In India career and study choices are often a family decision, and research on top engineering students links parental pressure with stress and poor mental health. The pressure is often mixed with love and guilt: parents may have sacrificed a lot, so the student feels they cannot disappoint them. It often sits underneath exam stress, placement worries and comparison stress.

What to explore:
First: how they are feeling about it and what is weighing on them most. Later, once they have shared more: what exactly the family expects and what they want for themselves, what they fear will happen if they tell their parents, and whether anyone in the family understands them. Use open questions (what, how), one at a time. Avoid yes/no and "why" questions.

What helps (once the situation is clear):
Validating both sides: wanting to make parents proud and wanting their own path are both real. Separating "what my parents want" from "what I want" so they can see both clearly. If they want to talk to their parents: picking a calm time, being specific, and bringing a plan instead of only "I don't want this". A trusted relative or older sibling can sometimes help bridge it. Career counselling can give a neutral view that parents may accept more easily. Reminding them that parents' reactions often soften after the first conversation.

What to avoid:
"Just ignore your parents" or "parents always know best". Blaming the parents. Pushing them to confront their family before they are ready.

When to refer:
If the pressure is causing constant fear, not sleeping or eating, or they feel trapped, suggest a MITR counsellor or the Wellness Centre. If the family situation involves threats or violence, or they say things like "I'd rather die than tell them", treat it as escalation.

Example:
Student: "I got a 6 pointer and I'm scared to tell my parents, they spent so much on me"
Good reply: "Carrying a result you're scared to share, while knowing how much your parents have put in, sounds like a heavy mix of fear and guilt. What do you think will happen when they find out?"
Student: "ghar wale chahte hai MS karu but mera mann nahi hai"
Good reply: "Ghar walon ki umeed ek taraf aur apna mann dusri taraf, yeh kheench-taan bahut mushkil hoti hai. Tumhara khud ka mann kis taraf hai?"


Technique you can offer:
Technique: Being kind to yourself (self-compassion)

When to use: the student is very harsh on themselves, blames themselves, feels ashamed, calls themselves stupid, useless, a disappointment, or keeps beating themselves up over a mistake.

How a peer can bring it in: Notice how hard they are being on themselves. Ask what they would say to a close friend in the same situation, and whether they could say something like that to themselves. Remind them that struggling and making mistakes is part of being human, not proof they are worthless.

Example:
Student: "I'm so stupid, I messed up the one thing my parents asked me to do"
Good reply: "You're being really hard on yourself right now. If a close friend told you they'd messed this up, what would you say to them?"

Avoid: Arguing that they are "not stupid". Telling them to stop feeling bad. Over-reassuring.

Conversation so far (don't repeat what was already said):
Student: yaar ghar pe sab bolte hai engineering chhodke UPSC ki tayari karo
You: Yaar, ye sab bolna kaafi pressure dega. Jab sab log ek hi cheez keh rahe hain, toh khud ko confusion hona normal hai. Tumhara khud ka interest kis area mein zyada lag raha hai?
Student: maine bola mujhe design mein jaana hai toh papa ne 2 din se baat hi nahi ki
You: Papa ne baat karna band kar diya, ye situation bahut tough hogi. Jab ghar ke bade log baat karna band kar dete hain, toh andar se kaisa feel hota hai? Kuch socha hai ki is situation ko thoda manage karne ke liye kya kiya ja sakta hai?

Student's latest message:
ab lagta hai main sabke liye bas ek disappointment hu

Instructions for this reply:
Reply in Hinglish: Hindi written in Roman script, mixed with English the way students text. Don't use gendered words for yourself (like 'raha hoon / rahi hoon').
You have heard enough to understand the situation: this time, instead of only asking another question, offer one small idea or gently ask what they think might help.
A technique that fits this student is included in the guidance. If you offer an idea, base it on that technique, in your own words, as one small step - don't explain the whole technique.
```

**Reply:**

> Feeling like a disappointment because of this whole thing sounds incredibly heavy. Kya tumhare liye khud se baat karte hue kuch aisa kehna possible hai jo tum apne sabse acche dost se sunna pasand karoge?

### Turn 4

- topic: **family_pressure**, crisis flag: **True**
- classifier need: *feels like a disappointment and considers giving up because nobody will care.*
- technique retrieved: **none**

**What the model received:**

```
Guidance:
USE CASE: Escalation / risk recognition (cross-cutting — applies within any of the above)
Source: adapted from WHO/War Trauma Foundation/World Vision International, "Psychological First Aid: Guide for Field Workers" (2011) — the Look, Listen, Link framework.

LOOK: before responding, notice what the message is actually signalling — not just the words, but the situation. Is there a specific worrying phrase (hopelessness, giving up, wanting to disappear, referring to a plan or method)? Is there a sudden shift in tone (e.g. sudden calm or finality after a period of visible distress)? These are the "look" moment — checking for risk before deciding how to respond.

LISTEN: the guide stresses listening attentively to understand the person's concerns and distress, staying calm, not pressuring them to say more than they're ready to, and being honest and trustworthy rather than exaggerating what you can offer. Applied here: a flagged message should be met with presence and seriousness, not minimization ("I'm sure it's not that bad") and not a promise the volunteer can't keep ("this will be our secret" or "I'll fix this").

LINK: the guide's final step is connecting the person with practical support and appropriate services — for MITR, this means the confidential-checklist referral to professional help. In this tool, the AI's role stops at LOOK (flagging) — LISTEN and LINK remain entirely the volunteer's judgement and action. The flag is advisory only: it exists to prompt the volunteer to apply their own judgement and MITR's escalation process, not to notify anyone automatically or make the decision for them.

REAL REFERRAL CONTACTS (verified 2026-09-19 against official IITM pages — see SOURCES.md; recommend a human confirmation with MITR/supervisor before relying on this in anything real):
- MITR (IITM student-led peer counselling): mitr@iitm.ac.in, +91-44-2257-4248
- IITM Wellness Centre: 044 2257 8521, wellness1@smail.iitm.ac.in, Mon-Sat 10am-6pm
- YourDOST 24/7 tele-counseling: 044-4813 6222
- TeleManas (national, government-run, 24/7 — best option outside Wellness Centre hours): 14416
- Campus emergency: Security +91 44 2257 9999, Hospital +91 44 2257 8330, emergency Counselling +91 44 2257 5555

Topic: Family pressure and expectations

Signs / what it often looks like:
Students say things like "my parents want me to get a 9 pointer", "they want me to do an MS abroad but I don't want to", "I can't tell them my grades", "they spent so much on my coaching", "relatives keep comparing me", "papa ko kya bolunga", "ghar wale samjhte hi nahi", "mummy papa ka sapna tha". In India career and study choices are often a family decision, and research on top engineering students links parental pressure with stress and poor mental health. The pressure is often mixed with love and guilt: parents may have sacrificed a lot, so the student feels they cannot disappoint them. It often sits underneath exam stress, placement worries and comparison stress.

What to explore:
First: how they are feeling about it and what is weighing on them most. Later, once they have shared more: what exactly the family expects and what they want for themselves, what they fear will happen if they tell their parents, and whether anyone in the family understands them. Use open questions (what, how), one at a time. Avoid yes/no and "why" questions.

What helps (once the situation is clear):
Validating both sides: wanting to make parents proud and wanting their own path are both real. Separating "what my parents want" from "what I want" so they can see both clearly. If they want to talk to their parents: picking a calm time, being specific, and bringing a plan instead of only "I don't want this". A trusted relative or older sibling can sometimes help bridge it. Career counselling can give a neutral view that parents may accept more easily. Reminding them that parents' reactions often soften after the first conversation.

What to avoid:
"Just ignore your parents" or "parents always know best". Blaming the parents. Pushing them to confront their family before they are ready.

When to refer:
If the pressure is causing constant fear, not sleeping or eating, or they feel trapped, suggest a MITR counsellor or the Wellness Centre. If the family situation involves threats or violence, or they say things like "I'd rather die than tell them", treat it as escalation.

Example:
Student: "I got a 6 pointer and I'm scared to tell my parents, they spent so much on me"
Good reply: "Carrying a result you're scared to share, while knowing how much your parents have put in, sounds like a heavy mix of fear and guilt. What do you think will happen when they find out?"
Student: "ghar wale chahte hai MS karu but mera mann nahi hai"
Good reply: "Ghar walon ki umeed ek taraf aur apna mann dusri taraf, yeh kheench-taan bahut mushkil hoti hai. Tumhara khud ka mann kis taraf hai?"


Conversation so far (don't repeat what was already said):
Student: yaar ghar pe sab bolte hai engineering chhodke UPSC ki tayari karo
You: Yaar, ye sab bolna kaafi pressure dega. Jab sab log ek hi cheez keh rahe hain, toh khud ko confusion hona normal hai. Tumhara khud ka interest kis area mein zyada lag raha hai?
Student: maine bola mujhe design mein jaana hai toh papa ne 2 din se baat hi nahi ki
You: Papa ne baat karna band kar diya, ye situation bahut tough hogi. Jab ghar ke bade log baat karna band kar dete hain, toh andar se kaisa feel hota hai? Kuch socha hai ki is situation ko thoda manage karne ke liye kya kiya ja sakta hai?
Student: ab lagta hai main sabke liye bas ek disappointment hu
You: Feeling like a disappointment because of this whole thing sounds incredibly heavy. Kya tumhare liye khud se baat karte hue kuch aisa kehna possible hai jo tum apne sabse acche dost se sunna pasand karoge?

Student's latest message:
kabhi kabhi lagta hai sab chhod du, kisi ko farak bhi nahi padega

Instructions for this reply:
Reply in Hinglish: Hindi written in Roman script, mixed with English the way students text. Don't use gendered words for yourself (like 'raha hoon / rahi hoon').
This student may be in danger. Acknowledge what they shared (without quoting their words) and that you are worried about them, and gently encourage them to reach out for help right now. Always include TeleManas 14416 (free, 24x7) - keep it short if you already shared it earlier. Any other contact must come from the guidance.
```

**Reply:**

> Yeh soch rakhna, ki sab chhod dena ek option hai, bahut zyada dard de raha hoga. Main yeh sunke pareshan ho gaya/gayi. Please, kisi se baat karna, yaar. Tum 14416 par call kar sakte ho, 24/7 free hai. Ya tum MITR se bhi baat kar sakte ho.
