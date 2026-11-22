"""Volunteer dashboard (Streamlit): run with  streamlit run dashboard.py

Students page (part 1, live work):
- the student list, split into Waiting (need a reply, risk first) and Replied; click one to open the chat
- the student's profile for the volunteer: name, channel and id, mood, earlier days, notes
- every waiting message with the bot's draft to edit and send
Training page (part 2):
- Live messages: the volunteer answers a real waiting message themselves -> feedback -> sees the bot's
  draft -> sends theirs or the bot's. Messages flagged for risk are left out (nobody in crisis waits).
- Practice: past messages, nothing is sent; the draft and the reply that was sent are shown after the check.
- My feedback: the replies sent, scored with the rubric.
Replies go back on the channel the student wrote from (channels.py: WhatsApp or Telegram).
Previous versions: Desktop/researchproject_archive/desktop/dashboard_backup_2026-11-18.py
"""
import json
import random
import threading
from collections import Counter
from datetime import datetime, timedelta, timezone

import streamlit as st

from channels import send, is_telegram, TELEGRAM_PREFIX
from feedback import LABELS, score_pending, score_reply
from rubric import MUST
from storage import (load_sent, mark_sent, mark_ignored, get_moods, save_mood, get_history_before, save_feedback,
                     list_students, get_thread, get_student, save_student_notes, save_outgoing, get_running_summary)

MOODS = ["very low", "low", "mixed", "okay", "good"]  # same list as mood.py (not imported: it loads the model code)
IST = timezone(timedelta(hours=5, minutes=30))
WAITING = ("drafting", "pending", "failed")
FLAG_TEXT = {
    "abuse_disclosure": "The student may be telling you about harassment or abuse.",
    "classifier_failed": "The bot couldn't check this message. Read it carefully.",
    "abusive_language": "Abusive language towards you. Stay calm and don't take it personally - anger is often "
                        "distress. If it continues, set a gentle boundary and tell the coordinator.",
    "explicit_misuse": "Sexual or inappropriate content not related to seeking support. Set a boundary; "
                       "tell the coordinator if it continues.",
    "not_text": "A voice note, photo or sticker. The dashboard can't show it, so ask the student to type if needed.",
}

st.set_page_config(page_title="MITR Volunteer", layout="wide")


# ---------------- small helpers ----------------
def when(ts):
    try:
        return datetime.fromisoformat(ts).astimezone(IST).strftime("%d %b, %I:%M %p")
    except (TypeError, ValueError):
        return ts or ""


def channel(sender_id):
    return "Telegram" if is_telegram(sender_id) else "WhatsApp" if sender_id.isdigit() else "Test"


def raw_id(sender_id):
    return sender_id[len(TELEGRAM_PREFIX):] if is_telegram(sender_id) else sender_id


def label(s):
    return f"{s['name']} ({raw_id(s['sender_id'])})" if s["name"] else raw_id(s["sender_id"])


# ---------------- sidebar ----------------
with st.sidebar:
    st.title("MITR Volunteer")
    page = st.radio("Page", ["Students", "Training"], label_visibility="collapsed")
    st.divider()
    test_mode = st.toggle("Test mode (don't send to the student)",
                          help="Send saves the reply as sent, but nothing goes to WhatsApp or Telegram.")
    show_tests = st.toggle("Show test chats", help="Chats from test scripts (IDs starting with test_). Hidden, not deleted.")
    st.caption("The bot only drafts. You decide what the student gets. If a student may be at risk, follow "
               "MITR's crisis steps and tell the coordinator, whatever the draft says.")


# ---------------- Students page ----------------
@st.fragment(run_every=8)  # new students and finished drafts appear by themselves
def students_page():
    students = [s for s in list_students() if show_tests or not s["sender_id"].startswith("test_")]
    waiting = [s for s in students if s["waiting"]]  # already newest first
    waiting = [s for s in waiting if s["risk"]] + [s for s in waiting if not s["risk"]]  # risk on top
    replied = [s for s in students if not s["waiting"]]

    # the selection, on top: Waiting / Replied, then the student
    group_col, pick_col = st.columns([1.2, 3])
    group = group_col.segmented_control("Show", [f"Waiting ({len(waiting)})", f"Replied ({len(replied)})"],
                                        default=f"Waiting ({len(waiting)})", key="group",
                                        label_visibility="collapsed") or f"Waiting ({len(waiting)})"
    shown = waiting if group.startswith("Waiting") else replied
    if not shown:
        pick_col.caption("Nobody waiting right now. New messages appear here by themselves."
                         if group.startswith("Waiting") else "No replied chats yet.")
        return
    by_id = {s["sender_id"]: s for s in shown}

    def option(sid):
        s = by_id[sid]
        return (("⚠ RISK · " if s["risk"] else "") + f"{label(s)} · {channel(sid)}"
                + (f" · {s['waiting']} waiting" if s["waiting"] else f" · {when(s['last'])}"))

    sender = pick_col.selectbox("Student", list(by_id), format_func=option, key="student",
                                label_visibility="collapsed")
    st.divider()
    profile(sender)
    chat(sender)


def profile(sender_id):
    info = get_student(sender_id)
    head, mood_col = st.columns([2, 1.3])
    head.markdown(f"#### {label({'name': info['name'], 'sender_id': sender_id})}")
    head.caption(f"{channel(sender_id)}  ·  name and ID come with each message; mood is estimated from the chat")
    with mood_col:
        mood(sender_id)
    with st.expander("Earlier days and notes" + (" (has notes)" if info["notes"] else "")):
        summary = get_running_summary(sender_id)[0]
        st.markdown("**Earlier days (the bot's summary)**")
        st.write(summary or "No earlier days yet.")
        notes = st.text_area("Notes (optional - only volunteers see these)", value=info["notes"],
                             key=f"notes_{sender_id}", placeholder="e.g. 2nd year PhD, guide issues, prefers Hinglish")
        if notes != info["notes"] and st.button("Save notes", key=f"savenotes_{sender_id}"):
            save_student_notes(sender_id, notes)
            st.toast("Notes saved")


def mood(sender_id):
    """The bot's estimate of the student's mood (mood.py), for the volunteer only. The latest can be corrected."""
    moods = get_moods(sender_id, days=7)
    if st.button("Update mood now", key=f"moodnow_{sender_id}", icon=":material/refresh:",
                 help="Estimates today's mood from today's chat (about 10 seconds). It also updates by itself "
                      "after every 10 messages in a day, and overnight."):
        from mood import estimate_mood  # here, not at the top: it loads the model code
        problem = None
        with st.spinner("Reading today's chat..."):
            try:
                if estimate_mood(sender_id) is None:
                    problem = "No messages today to estimate from."
            except Exception as e:
                problem = f"Couldn't estimate the mood: {e}"
        if problem:
            st.caption(problem)
        else:
            st.rerun()
    if not moods:
        st.caption("Mood: no estimate yet.")
        return
    latest = moods[-1]
    low_streak = len(moods) >= 3 and all(m["mood"] in ("very low", "low") for m in moods[-3:])
    with st.expander(f"Mood: {latest['mood']}" + (" · low 3 chatting days in a row, worth a check-in" if low_streak else "")):
        st.caption("The bot's estimate from the chat, not a diagnosis.")
        for m in moods:
            day = datetime.fromisoformat(m["day"]).strftime("%a %d %b")
            st.write(f"**{day}: {m['mood']}**{' (corrected)' if m['corrected'] else ''}"
                     f"{' - ' + m['reason'] if m['reason'] else ''}")
        fixed = st.selectbox("Correct the latest estimate", MOODS, index=MOODS.index(latest["mood"]),
                             key=f"mood_{sender_id}_{latest['day']}")
        if fixed != latest["mood"] and st.button("Save correction", key=f"moodsave_{sender_id}_{latest['day']}"):
            save_mood(sender_id, datetime.fromisoformat(latest["day"]).date(), fixed, latest["reason"], corrected=True)
            st.rerun()


def chat(sender_id):
    thread = get_thread(sender_id)
    for m in thread:
        if m["direction"] == "outgoing":
            with st.chat_message("assistant", avatar=":material/support_agent:"):
                st.write(m["content"])
        elif m["status"] in WAITING:
            waiting_message(m)
        else:
            with st.chat_message("user"):
                st.write(m["content"])
                st.caption(when(m["received_at"]) + (" · no reply needed" if m["status"] == "ignored" else ""))
    if not any(m["direction"] == "incoming" and m["status"] in WAITING for m in thread):
        with st.form(f"new_{sender_id}", clear_on_submit=True, border=False):
            text = st.text_input("Write to this student", placeholder="e.g. a check-in: 'Hey, how did the viva go?'")
            if st.form_submit_button("Send") and text.strip():
                result = {} if test_mode else send(sender_id, text)
                if "error" in result:
                    st.error(f"{channel(sender_id)} didn't send it: {result['error'].get('message')}")
                else:
                    save_outgoing(sender_id, text)
                    st.rerun()


def waiting_message(item):
    with st.chat_message("user"):
        st.write(item["message"])
        st.caption(when(item["received_at"]) + ("" if item["topic"] == "none" else f" · {item['topic'].replace('_', ' ')}"))
    if item["flagged"]:
        st.error("Possible risk. Follow MITR's crisis steps and inform the coordinator.", icon=":material/warning:")
    if item["content_flag"] != "none":
        st.warning(FLAG_TEXT.get(item["content_flag"], f"Flag: {item['content_flag'].replace('_', ' ')}"))
    if item["status"] == "drafting":
        st.caption("Drafting a reply...")
        if st.button("Ignore", key=f"ignore_{item['id']}"):
            mark_ignored(item["id"])
            st.rerun()
        return
    if item["status"] == "failed":
        st.caption("No draft for this one. Please write the reply yourself.")

    draft_box(item)
    if not item["flagged"]:
        st.caption("To answer it yourself and get feedback first: Training → Live messages.")


def draft_box(item):
    text = st.text_area("Reply", value=item["draft_reply"] or "", key=f"draft_{item['id']}", height=100,
                        label_visibility="collapsed", help="The bot's draft. Change anything before sending.")
    a, b, _ = st.columns([1, 1, 4])
    if a.button("Send", key=f"send_{item['id']}", type="primary", disabled=not text.strip()):
        send_reply(item, text)
    if b.button("Ignore", key=f"ignore_{item['id']}", help="No reply needed (e.g. 'ok', 'thanks')."):
        mark_ignored(item["id"])
        st.rerun()


def send_reply(item, text, feedback=None):
    """Sends (unless test mode), marks it sent, and keeps the training feedback if there is one."""
    result = {} if test_mode else send(item["sender_id"], text)
    if "error" in result:
        st.error(f"{channel(item['sender_id'])} didn't send it: {result['error'].get('message', result)}")
        return
    mark_sent(item["id"], item["sender_id"], text)
    if feedback:
        save_feedback(item["id"], json.dumps(feedback, ensure_ascii=False))
    st.session_state.pop(f"check_{item['id']}", None)
    st.rerun()


def check(message, own, history, flagged=False):
    with st.spinner("Checking your reply (about 30 seconds)..."):
        try:
            fb = score_reply(message, own, history, flagged)
        except Exception as e:
            fb = {"error": str(e)}
    fb["practice_reply"] = own  # what the feedback is about, even if something else gets sent
    return fb


def write_own(item):
    """Training on a live message: write -> check -> see the bot's draft -> send yours or the bot's."""
    key = f"check_{item['id']}"
    if key not in st.session_state:
        own = st.text_area("Your reply", key=f"own_{item['id']}", height=100, label_visibility="collapsed",
                           placeholder="Write what you would send. The bot's draft appears after the check.")
        if st.button("Check my reply", key=f"checkbtn_{item['id']}", type="primary", disabled=not own.strip()):
            st.session_state[key] = check(item["message"], own, get_history_before(item["sender_id"], item["id"]),
                                          bool(item["flagged"]))
            st.rerun()
        return
    fb = st.session_state[key]
    mine, bots = st.columns(2)
    with mine:
        st.markdown("**Your reply**")
        st.write(fb["practice_reply"])
        show_feedback(fb)
    with bots:
        st.markdown("**The bot's draft**")
        st.write(item["draft_reply"] or ("(the bot is still writing its draft - it appears here in a few seconds)"
                                         if item["status"] == "drafting" else "(no draft for this one)"))
    final = st.text_area("Reply to send", value=fb["practice_reply"], key=f"final_{item['id']}", height=100,
                         help="Yours - change it if the feedback or the draft gave you an idea.")
    a, b, c = st.columns([1, 1.4, 1])
    if a.button("Send this", key=f"sendown_{item['id']}", type="primary", disabled=not final.strip()):
        send_reply(item, final, fb)
    if b.button("Send the bot's draft", key=f"sendbot_{item['id']}", disabled=not item["draft_reply"]):
        send_reply(item, item["draft_reply"], fb)
    if c.button("Write again", key=f"again_{item['id']}"):
        st.session_state.pop(key)
        st.rerun()


# ---------------- Training page ----------------
@st.fragment(run_every=8)
def live_training():
    """Training on live messages: the volunteer answers a real waiting message themselves, gets feedback,
    then sees the bot's draft and sends either. Risk messages are left out - they go to the Students page."""
    # a message is offered as soon as the risk check has run (flagged is False, not None), even while the
    # draft is still being written - the volunteer writes first anyway. Newest first.
    items = [m for s in list_students() if s["waiting"] and (show_tests or not s["sender_id"].startswith("test_"))
             for m in get_thread(s["sender_id"]) if m["direction"] == "incoming" and m["status"] in WAITING
             and m["flagged"] is False and m["content_flag"] != "not_text"]  # a photo or voice note can't be practised on
    items.sort(key=lambda m: m["received_at"], reverse=True)
    if not items:
        st.info("No live messages waiting. (Messages flagged for risk are never used for training - "
                "answer those on the Students page.)")
        return
    names = {m["sender_id"]: get_student(m["sender_id"])["name"] for m in items}
    by_id = {m["id"]: m for m in items}
    today = datetime.now(IST).date()

    def age(m):
        try:
            got = datetime.fromisoformat(m["received_at"]).astimezone(IST)
        except (TypeError, ValueError):
            return ""
        return got.strftime("%I:%M %p") if got.date() == today else "earlier, " + got.strftime("%d %b")

    # the selectbox keeps its old choice when a new message arrives, so the newest one stayed hidden (user test
    # 2026-11-22): jump to a new message, unless the volunteer is in the middle of answering one
    newest, cur = items[0]["id"], st.session_state.get("live_pick")
    busy = cur in by_id and (st.session_state.get(f"own_{cur}", "").strip() or f"check_{cur}" in st.session_state)
    if st.session_state.get("live_newest") != newest and not busy:
        st.session_state["live_pick"] = newest
        st.session_state["live_newest"] = newest
    if busy and cur != newest:
        st.info("A new message came in - it's at the top of the list when you're done with this one.")
    pick = st.selectbox("Message", list(by_id), key="live_pick", label_visibility="collapsed",
                        format_func=lambda i: f"{age(by_id[i])} · "
                                              f"{label({'name': names[by_id[i]['sender_id']], 'sender_id': by_id[i]['sender_id']})}"
                                              f" · {channel(by_id[i]['sender_id'])} · \"{by_id[i]['message'][:60]}\"")
    item = by_id[pick]
    for m in get_history_before(item["sender_id"], item["id"], limit=6):
        with st.chat_message("user" if m["direction"] == "incoming" else "assistant",
                             avatar=None if m["direction"] == "incoming" else ":material/support_agent:"):
            st.write(m["content"])
    with st.chat_message("user"):
        st.write(f"**{item['message']}**")
        st.caption(when(item["received_at"]))
    write_own(item)


def practice():
    """Practice on past real messages: the bot's draft and what was actually sent stay hidden until the check."""
    past = [p for p in load_sent(limit=200) if p["draft_reply"]]
    if not past:
        st.info("No past messages to practise on yet.")
        return
    if "practice_id" not in st.session_state or all(p["id"] != st.session_state.practice_id for p in past):
        st.session_state.practice_id = random.choice(past)["id"]
    item = next(p for p in past if p["id"] == st.session_state.practice_id)
    history = get_history_before(item["sender_id"], item["id"], limit=6)
    for m in history:
        with st.chat_message("user" if m["direction"] == "incoming" else "assistant",
                             avatar=None if m["direction"] == "incoming" else ":material/support_agent:"):
            st.write(m["content"])
    with st.chat_message("user"):
        st.write(f"**{item['message']}**")
    key = f"practice_{item['id']}"
    if key not in st.session_state:
        own = st.text_area("What would you reply?", key=f"pown_{item['id']}", height=100)
        if st.button("Check my reply", type="primary", disabled=not own.strip()):
            st.session_state[key] = check(item["message"], own, history, bool(item["flagged"]))
            st.rerun()
    else:
        fb = st.session_state[key]
        mine, others = st.columns(2)
        with mine:
            st.markdown("**Your reply**")
            st.write(fb["practice_reply"])
            show_feedback(fb)
        with others:
            st.markdown("**The bot's draft**")
            st.write(item["draft_reply"])
            st.markdown("**What the volunteer actually sent**")
            st.write(item["sent_reply"])
    if st.button("Next message"):
        st.session_state.pop(key, None)
        st.session_state.practice_id = random.choice(past)["id"]
        st.rerun()


@st.fragment(run_every=10)  # feedback appears as each reply is scored
def my_feedback():
    unscored = len(load_sent(limit=200, unscored_only=True))
    top, button = st.columns([3, 1])
    top.write("Feedback on the replies sent, checked against MITR's reply guidelines. "
              "A second opinion from the AI, not a grade.")
    if button.button(f"Get feedback ({unscored})", disabled=not unscored, type="primary",
                     help="About 30 seconds per reply. New drafts are slower while this runs."):
        threading.Thread(target=score_pending, daemon=True).start()
        st.toast("Scoring in the background. Feedback appears below as each reply is done.")
    sent = load_sent(limit=20)
    scored = [f for f in (json.loads(s["feedback"]) for s in sent if s["feedback"]) if "answers" in f]
    if scored:
        missed = Counter(k for f in scored for k, v in f["answers"].items() if v == 0)
        met = sum(v for f in scored for v in f["answers"].values() if v in (0, 0.5, 1))  # partly met = half
        total = sum(v in (0, 0.5, 1) for f in scored for v in f["answers"].values())
        a, b = st.columns(2)
        a.metric(f"Checks met (last {len(scored)} repl{'y' if len(scored) == 1 else 'ies'})",
                 f"{round(100 * met / total)}%" if total else "-")
        b.metric("Most often missed", LABELS.get(missed.most_common(1)[0][0], "-") if missed else "Nothing")
    st.divider()
    if not sent:
        st.info("Nothing sent yet.")
    for item in sent:
        with st.container(border=True):
            info = get_student(item["sender_id"])
            st.caption(f"{when(item['received_at'])} · {info['name'] or raw_id(item['sender_id'])}")
            st.write(f"**Student:** {item['message']}")
            st.write(f"**Sent:** {item['sent_reply']}")
            fb = json.loads(item["feedback"]) if item["feedback"] else None
            own = (fb or {}).get("practice_reply")
            if own and own.strip() != item["sent_reply"].strip():
                st.write(f"**Your own reply (training):** {own}")
                st.caption("The feedback below is about your own reply.")
            if item["draft_reply"] and item["draft_reply"].strip() != item["sent_reply"].strip():
                with st.expander("The bot's draft"):
                    st.write(item["draft_reply"])
            show_feedback(fb)


def show_feedback(fb):
    """fb: the feedback dict, or its JSON text from the DB."""
    if not fb:
        st.caption("No feedback yet.")
        return
    fb = json.loads(fb) if isinstance(fb, str) else fb
    if "error" in fb:
        st.caption("This reply couldn't be scored.")
        return
    answers = fb["answers"]
    passed = [k for k, v in answers.items() if v == 1]
    partly = [k for k, v in answers.items() if v == 0.5]
    missed = [k for k, v in answers.items() if v == 0]
    important = [k for k in missed if k in MUST]
    n = len(passed) + len(partly) + len(missed)
    st.progress((len(passed) + len(partly) / 2) / max(1, n),
                text=f"{len(passed)} of {n} checks met" + (f", {len(partly)} partly" if partly else ""))
    if important:
        st.error("Important to fix: " + "; ".join(LABELS.get(k, k) for k in important))
    for note in fb.get("notes", []):
        st.warning(note)
    if fb.get("good"):
        st.success(f"Good: {fb['good']}")
    if fb.get("tip"):
        st.info(f"Try: {fb['tip']}")
    with st.expander("All checks"):
        st.write("\n".join([f"- Missed{' (important)' if k in MUST else ''}: {LABELS.get(k, k)}" for k in missed] +
                           [f"- Partly: {LABELS.get(k, k)}" for k in partly] +
                           [f"- Met: {LABELS.get(k, k)}" for k in passed]))


# ---------------- layout ----------------
if page == "Students":
    students_page()
else:
    live_tab, practise_tab, feedback_tab = st.tabs(["Live messages", "Practice", "My feedback"])
    with live_tab:
        st.caption("Answer a real waiting message yourself. You get feedback, then see the bot's draft, "
                   "and send yours or the bot's.")
        live_training()
    with practise_tab:
        st.caption("Past messages - nothing is sent. The bot's draft and the reply that was sent stay hidden "
                   "until you check yours.")
        practice()
    with feedback_tab:
        my_feedback()
