# Shadow Support Tool

A local language-model assistant that drafts replies for university peer-support volunteers, in English, Hindi and Hinglish.

**Author:** Venkata Prakash Nallamothula
**Programme:** Joint MSc in Data Science and Artificial Intelligence, IIT Madras and the University of Birmingham
**Supervisors:** Dr. Sudarsun Santhiappan and Dr. Jian Lu
**Period:** July to December 2026, done simultaneously with course work

## What it does

A student writes to a peer-support service on Telegram. The system reads the message, checks it for suicide risk, harassment and misuse, finds guidance from a small knowledge base, and writes a draft reply. A volunteer sees the whole chat, the draft and any risk warning on a dashboard, and decides what is sent. **Nothing is ever sent to a student automatically.**

The language model, Gemma 4 12B, runs on the laptop through Ollama, so no conversation is sent to an online AI service. IIT Madras and its student support group MITR are used as a case study. MITR has not reviewed or used the system, and no real students took part in testing.

## Screenshots

The volunteer Inbox. The left column lists the chats, the middle shows the conversation with a risk warning and the draft reply, and the right column shows notes, mood and a summary of earlier days. Names are hidden.

![Inbox](docs/screenshots/inbox.png)

The Practice page. A volunteer writes their own reply to a past or training message, then sees the checklist feedback, the bot's draft and the reply that was sent.

![Practice](docs/screenshots/practice.png)

## How a message is handled

1. **Classifier** (`escalation.py`). Gemma reads the new message and up to 20 earlier messages. In one call it decides crisis, content flag (misuse or harassment disclosure), topic, the student's need, language, a short reason and the reply type.
2. **Smaller checks** (`escalation.py`, `generate.py`). A language check (English or Hinglish), a warning-signs check for hinted suicide risk (only when the classifier found no crisis), and a second harassment check.
3. **Path.** Misuse, harassment disclosure, crisis or an ordinary reply, in that order.
4. **Knowledge search** (`knowledge.py`). 51 situation cards, 18 CBT techniques and 18 campus services, searched with `mxbai-embed-large` and Chroma. Gemma picks the best entry from the closest few.
5. **Record lookup** (`generate.py`). When a reply needs a fact from an earlier day, Gemma can call three tools that read only this student's stored chats.
6. **Writer** (`generate.py`). Gemma writes the reply from the guidance, the chat, the reply type's definition and two real example replies from ESConv. Crisis replies follow steps based on the WHO mhGAP guide.
7. **Checks** (`generate.py`). Contacts not on the verified list, a Hinglish reply that came out in English, replies that blame the student, and replies that claim to be human. Crisis replies always end with the helplines.
8. **Dashboard** (`dashboard.py`). The volunteer sends, edits or ignores the draft.

## Requirements

- Windows, macOS or Linux with Python 3.13 (3.11 or newer should work)
- [Ollama](https://ollama.com), and a graphics card with about 8 GB of memory for Gemma 4 12B (it was built on an RTX 3070 Ti laptop)
- A Telegram bot token from [@BotFather](https://t.me/BotFather), only if you want to chat through Telegram

## How to install

```bash
git clone https://github.com/da25c023-Venkataprakash/shadow-support-tool.git
cd shadow-support-tool
python -m venv venv
venv\Scripts\activate          # on macOS or Linux: source venv/bin/activate
pip install -r requirements.txt

ollama pull gemma4:12b
ollama pull mxbai-embed-large
```

Create a file called `.env` in the project folder. It is never committed.

```text
TELEGRAM_BOT_TOKEN=your-telegram-bot-token
# only for WhatsApp, which is built but not in use:
WHATSAPP_VERIFY_TOKEN=
WHATSAPP_ACCESS_TOKEN=
WHATSAPP_PHONE_NUMBER_ID=
```

Build the search indexes from the knowledge files. Run this again after changing any knowledge file.

```bash
python knowledge.py
```

The models, limits and file paths can be changed in `config.py`.

## How to run

Start Ollama, then open two terminals in the project folder.

```bash
# terminal 1: receives Telegram messages and writes the drafts
python telegram_bot.py

# terminal 2: the volunteer dashboard, opens at http://localhost:8501
streamlit run dashboard.py
```

Now write to your bot on Telegram. The message appears on the dashboard, and the draft follows when the model has finished.

**Without Telegram.** You can play the student from a test page instead:

```bash
uvicorn main:app --port 8000       # the server
streamlit run test_chat.py --server.port 8502   # the student's side, with ready-made demo messages
streamlit run dashboard.py         # the volunteer's side
```

Test students have ids starting with `test_`.

**Volunteer feedback.** `python feedback.py` scores every sent reply against the 18-check checklist in `rubric.py`, and the result appears on the dashboard's My feedback page.

## Folders

```text
├── main.py               the server (test route and WhatsApp webhook) and the work done for each message
├── telegram_bot.py       receives Telegram messages
├── channels.py           sends a reply back on Telegram or WhatsApp
├── escalation.py         the classifier and the smaller checks
├── generate.py           knowledge search, record lookup, the writer and the reply checks
├── knowledge.py          loads the knowledge files and builds the search indexes
├── mood.py               the daily mood shown on the dashboard
├── summarize_day.py      the summary of earlier days given to the writer
├── rubric.py, feedback.py the 18-check checklist and the volunteer feedback
├── local_score.py        an experimental 1 to 5 score from a small local grading model (English only, not reliable; see Section 5.4 of the report)
├── dashboard.py          the volunteer dashboard (Streamlit)
├── test_chat.py          a test page that plays the student
├── config.py             all settings
├── knowledge_cards/      51 situation cards, one file per topic
├── knowledge_base/       CBT techniques, crisis steps, reply types and their sources
├── campus/               18 IIT Madras services
├── datasets/             the test sets used in the report (see datasets/README.md)
├── evaluation/           test scripts, the gold set, judge files and every run's results
└── docs/                 screenshots and project notes
```

## Results

From the report. Full details and where each number comes from are in the report's Appendix B.

| What was tested | Result |
|---|---|
| Replies as good as a checked example, 70 unseen cases, baseline (23 November) against improved version (3 December) | 27 to 43 (judge A), 23 to 41 (judge B) |
| Risk messages flagged (gold set and warning-signs set) | 50 of 51, with 9 false alarms among 109 safe messages |
| Re-check on the final version | 19 of 20 risk messages, the same as before |
| Role-play pilot, 10 chats | no crisis missed, 7 ended with an agreed step, 8 of 60 replies broke a design rule |
| CBT technique picked correctly | 29 of 36 |
| Right campus service among the 3 closest search results | 9 of 9 |

## Data and privacy

- Real conversations are stored only in `data/conversations.db` on the laptop. Databases, tokens and search indexes are excluded by `.gitignore`.
- The test sets contain no real student messages. They were taken from ESConv or generated with a language model, and checked by hand.
- [ESConv](https://github.com/thu-coai/Emotional-Support-Conversation) (Liu et al., 2021) is used for academic research only, under its CC BY-NC 4.0 licence. It is not included in this repository.
- Messages sent through Telegram pass through Telegram's servers.

## Limitations

This is a research prototype, not a service for real students. The replies were judged by AI models and checked by hand in part, but not rated by a counsellor. The test sets are small. See Chapter 6 of the report.

## Use of AI tools

The core pipeline (classifier, checks, knowledge search and writer) was designed and written by me, and an AI assistant (Claude) helped to improve and restructure the code and add improvements. The dashboard and the evaluation scripts were built mostly with AI help, over several rounds in which I reviewed and changed them.
