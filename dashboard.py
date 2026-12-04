"""Volunteer dashboard (Streamlit): run with  streamlit run dashboard.py

Looks like a messenger app, in MITR's own blue-violet colours. One screen per job, chosen in the blue bar at the top:
- Inbox: three panels. Left: the chat list (risk first, then students who need a reply) with picture, last
  message, time and an unread count. Middle: the chat as bubbles with a picture and the time on both sides, and
  under it the reply box with the bot's draft (Send / No reply needed). Right: the student's mood, notes and
  earlier days, always visible. After a reply the next waiting student opens by itself. When there is no risk
  the volunteer can switch on "Practise first": they write their own reply, get feedback, then see the draft.
- Practice: past messages, nothing is sent. The draft and the reply that was sent are shown after the check.
- My feedback: the replies sent, scored with the rubric.
Notes and mood corrections save by themselves. Look: CSS below; logo from assets/mitr_logo.png if present.
Replies go back on the channel the student wrote from (channels.py: WhatsApp or Telegram).
Previous versions: Desktop/researchproject_archive/desktop/dashboard_backup_2026-11-26.py
"""
import base64
import hashlib
import html
import json
import random
import threading
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

import streamlit as st

from channels import send, is_telegram, TELEGRAM_PREFIX
from feedback import LABELS, score_pending, score_reply
from local_score import approx_score
from rubric import MUST
from storage import (load_sent, mark_sent, mark_ignored, get_moods, save_mood, get_history_before, save_feedback,
                     list_students, get_thread, get_student, save_student_notes, save_outgoing, get_running_summary)

MOODS = ["very low", "low", "mixed", "okay", "good"]  # same list as mood.py (not imported: it loads the model code)
MOOD_COLOR = {"very low": "#F97316", "low": "#FB923C", "mixed": "#A3A3A3", "okay": "#34D399", "good": "#10B981"}
IST = timezone(timedelta(hours=5, minutes=30))
WAITING = ("drafting", "pending", "failed")
LOGO = Path(__file__).parent / "assets" / "mitr_logo.png"
AVATAR_COLORS = [("#F59E7A", "#E8618C"), ("#FBC46B", "#F28C4B"), ("#8FB4FF", "#5B6CF0"), ("#7FD8A6", "#2FAE85"),
                 ("#6FD3E3", "#2A93C9"), ("#C4A2F7", "#8B5CF6"), ("#F7A6C9", "#D9468C")]
FLAG_TEXT = {
    "abuse_disclosure": "The student may be telling you about harassment or abuse.",
    "classifier_failed": "The bot couldn't check this message. Read it carefully.",
    "abusive_language": "Abusive language towards you. Stay calm and don't take it personally - anger is often "
                        "distress. If it continues, set a gentle boundary and tell the coordinator.",
    "explicit_misuse": "Sexual or inappropriate content not related to seeking support. Set a boundary; "
                       "tell the coordinator if it continues.",
    "not_text": "A voice note, photo or sticker. The dashboard can't show it, so ask the student to type if needed.",
}
HELP = """**Inbox.** Students who need a reply are at the top of the chat list, risk first. The bot's draft is
already in the reply box: change anything, then press **Send**. The next waiting student opens by itself.
Press **No reply needed** for messages like "ok" or "thanks".

**Practise first.** Switch it on above a reply to write your own. You get feedback in about 30 seconds,
then see the bot's draft and send yours or the bot's.

**Practice.** Try past messages. Nothing is sent to anyone.

**My feedback.** How your sent replies did against MITR's reply guidelines.

The bot only drafts. You decide what the student gets. If a student may be at risk, follow MITR's crisis
steps and tell the coordinator, whatever the draft says."""

CSS = """
<style>
:root { --tg: #3B82F6; --grad: linear-gradient(120deg, #22A6E8 0%, #3B82F6 50%, #7C5CE6 100%);
        --ink: #0F1419; --muted: #707579; --line: #E4E8EC; --risk: #E53935; --soft: #EEF1F5; }
.stApp { background: var(--soft); }
[data-testid="stHeader"] { background: transparent; }
[data-testid="stToolbar"] { display: none; }
[data-testid="stMainBlockContainer"] { padding-top: 1.2rem; padding-bottom: 1rem; max-width: 1560px; }

/* top bar */
.st-key-topbar { background: var(--grad); border-radius: 18px; padding: 12px 20px;
                 box-shadow: 0 10px 28px rgba(59, 130, 246, .28); }
.st-key-topbar p, .st-key-topbar span, .st-key-topbar div { color: #fff; }
.brand { display: flex; align-items: center; gap: 12px; }
.brand .t1 { font-size: 20px; font-weight: 750; color: #fff; line-height: 1.15; }
.chip { display: inline-block; padding: 2px 10px; border-radius: 999px; font-size: 12px; font-weight: 600;
        background: rgba(255,255,255,.22); color: #fff; margin-right: 6px; }
.chip.risk { background: #FFEBEE; color: #C62828; }
.st-key-topbar [data-testid="stPageLink"] a { border-radius: 999px; padding: 7px 16px; justify-content: center;
                                               background: rgba(255,255,255,.14); border: 1px solid rgba(255,255,255,.3); }
.st-key-topbar [data-testid="stPageLink"] a:hover { background: rgba(255,255,255,.26); }
[class*="st-key-nav_on"] [data-testid="stPageLink"] a { background: #fff !important; }
[class*="st-key-nav_on"] [data-testid="stPageLink"] a * { color: #3B5BDB !important; font-weight: 700; }
.st-key-topbar button { background: rgba(255,255,255,.14) !important; border: 1px solid rgba(255,255,255,.35) !important;
                        border-radius: 999px !important; color: #fff !important; }
.testbar { background: #FEF3C7; color: #92400E; border-radius: 12px; padding: 8px 14px; font-size: 14px; margin-top: 8px; }

/* panels */
.st-key-panel_list, .st-key-panel_chat, .st-key-panel_info, .st-key-panel_page {
  background: #fff; border: 1px solid var(--line); border-radius: 18px; padding: 12px 14px;
  box-shadow: 0 2px 12px rgba(17, 24, 39, .05); }
.sec { font-size: 11.5px; letter-spacing: .07em; text-transform: uppercase; color: var(--muted); font-weight: 700;
       margin: 10px 2px 2px; }
.empty { color: var(--muted); font-size: 14px; padding: 6px 2px; }

/* profile pictures */
.dp { width: 34px; height: 34px; border-radius: 50%; flex: none; display: flex; align-items: center; justify-content: center;
      color: #fff; font-weight: 600; font-size: 14px; overflow: hidden; }
.dp.big { width: 50px; height: 50px; font-size: 19px; }
.dp.ghost { visibility: hidden; }
.dp img { width: 100%; height: 100%; object-fit: cover; background: #fff; }
.dp.mitr { background: var(--grad); }

/* chat list (messenger style); an invisible button lies over each row to open it */
[class*="st-key-row_"] { position: relative; gap: 0; }
[class*="st-key-pick_"] { position: absolute; inset: 0; z-index: 3; }
[class*="st-key-pick_"] div, [class*="st-key-pick_"] button { width: 100%; height: 100%; }
[class*="st-key-pick_"] button { opacity: 0; cursor: pointer; }
/* the row's text must not catch the click (clicking a name or the last message did nothing: user, 2026-12-04) */
[class*="st-key-row_"] [data-testid="stHtml"], .chatrow, .chatrow * { pointer-events: none; user-select: none; }
.chatrow { display: flex; gap: 12px; align-items: center; padding: 8px 10px; border-radius: 12px; }
[class*="st-key-row_"]:hover .chatrow { background: #F4F4F5; }
.chatrow .mid { flex: 1; min-width: 0; }
.chatrow .top, .chatrow .bot { display: flex; justify-content: space-between; gap: 8px; align-items: center; }
.chatrow .name { font-weight: 600; font-size: 15px; color: var(--ink); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.chatrow .time { font-size: 12px; color: #8E9BA7; flex: none; }
.chatrow .prev { font-size: 14px; color: var(--muted); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.chatrow .risktxt { color: var(--risk); font-weight: 600; }
.chatrow .badge { background: var(--tg); color: #fff; border-radius: 999px; min-width: 22px; height: 22px; font-size: 12.5px;
                  font-weight: 600; display: flex; align-items: center; justify-content: center; padding: 0 6px; flex: none; }
.chatrow.risk .badge { background: var(--risk); }
.chatrow.active, [class*="st-key-row_"]:hover .chatrow.active { background: var(--grad); }
.chatrow.active .name, .chatrow.active .time, .chatrow.active .prev, .chatrow.active .risktxt { color: #fff; }
.chatrow.active .badge { background: #fff; color: var(--tg); }

/* buttons */
[data-testid="stBaseButton-primary"] { background: var(--grad) !important; border: none !important; color: #fff !important;
                                       border-radius: 12px !important; font-weight: 650; }
[data-testid="stBaseButton-primary"]:hover { filter: brightness(1.07); }
[data-testid="stBaseButton-secondary"] { border-radius: 12px; }

/* chat */
.who { display: flex; align-items: center; gap: 12px; padding: 2px 2px 10px; }
.who .n { font-weight: 700; font-size: 17px; color: var(--ink); }
.who .c { font-size: 13px; color: var(--muted); }
.chatbox { height: 420px; overflow-y: auto; display: flex; flex-direction: column-reverse; gap: 3px; padding: 12px 14px;
           border-radius: 14px; background-color: #E6ECF8;
           background-image: radial-gradient(circle at 25% 25%, rgba(124, 92, 230, .10) 2px, transparent 2.5px),
                             radial-gradient(circle at 75% 75%, rgba(34, 166, 232, .10) 2px, transparent 2.5px),
                             linear-gradient(165deg, #EAF3FC 0%, #E7E9FA 55%, #EEE8FA 100%);
           background-size: 28px 28px, 28px 28px, 100% 100%; }
.chatbox.short { height: auto; max-height: 360px; }
.row { display: flex; align-items: flex-end; gap: 8px; }
.row.out { justify-content: flex-end; }
.row.last { margin-bottom: 6px; }
.b { max-width: 72%; padding: 6px 10px 7px 11px; border-radius: 15px; font-size: 15px; line-height: 1.4; color: #000;
     background: #fff; box-shadow: 0 1px 1px rgba(16, 35, 47, .15); }
.b::after { content: ""; display: block; clear: both; }
.b .x { white-space: pre-wrap; word-wrap: break-word; }
.b.out { background: linear-gradient(135deg, #DCEEFF 0%, #E6E1FF 100%); }
.row.in.last .b { border-bottom-left-radius: 4px; }
.row.out.last .b { border-bottom-right-radius: 4px; }
.b.new { box-shadow: 0 0 0 2px var(--tg); }
.b.risk { box-shadow: 0 0 0 2px var(--risk); }
.t { float: right; margin: 7px -3px -4px 12px; font-size: 11.5px; color: #8E9BA7; white-space: nowrap; }
.b.out .t { color: #5B6CF0; }
.tick { margin-left: 3px; letter-spacing: -2px; padding-right: 2px; font-style: normal; }
.tag { font-size: 11.5px; font-weight: 600; color: var(--tg); margin-bottom: 2px; }
.b.risk .tag { color: var(--risk); }
.day { display: flex; justify-content: center; margin: 8px 0 6px; }
.day span { background: rgba(91, 108, 240, .55); color: #fff; border-radius: 999px; font-size: 12.5px; font-weight: 500;
            padding: 3px 11px; }
.st-key-emergency button { background: var(--risk); border-color: var(--risk); color: #fff; }
.riskbar { background: var(--risk); color: #fff; border-radius: 12px; padding: 10px 14px; font-weight: 600; margin: 8px 0 2px; }
.flagbar { background: #FFF7ED; color: #9A3412; border: 1px solid #FDBA74; border-radius: 12px; padding: 9px 14px;
           margin: 8px 0 2px; font-size: 14px; }
.replyto { font-size: 13px; color: var(--muted); margin: 8px 0 2px; }
.replyto b { color: var(--ink); }
[data-testid="stTextArea"] textarea { border-radius: 14px; font-size: 15px; }

/* info panel */
.moodpill { display: inline-block; padding: 5px 14px; border-radius: 999px; color: #fff; font-weight: 700; font-size: 15px; }
.dots { display: flex; gap: 6px; margin: 8px 0 2px; }
.dot { width: 22px; height: 22px; border-radius: 6px; }
.dotlbl { display: flex; gap: 6px; font-size: 10px; color: var(--muted); }
.dotlbl span { width: 22px; text-align: center; }
.note { font-size: 13px; color: #9A3412; background: #FFF7ED; border-radius: 10px; padding: 6px 10px; margin-top: 6px; }
.summary { font-size: 14px; color: var(--ink); line-height: 1.45; }
[data-testid="stMetricValue"] { font-size: 26px; font-weight: 700; color: #3B5BDB; }
</style>
"""

st.set_page_config(page_title="MITR Volunteer", page_icon=":material/forum:", layout="wide")


# ---------------- small helpers ----------------
def local(ts):
    try:
        return datetime.fromisoformat(ts).astimezone(IST)
    except (TypeError, ValueError):
        return None


def when(ts):
    t = local(ts)
    return t.strftime("%d %b, %I:%M %p") if t else (ts or "")


def clock(ts):
    t = local(ts)
    return t.strftime("%I:%M %p").lstrip("0") if t else ""


def day_label(ts):
    t = local(ts)
    if not t:
        return ""
    today = datetime.now(IST).date()
    if t.date() == today:
        return "Today"
    if t.date() == today - timedelta(days=1):
        return "Yesterday"
    return t.strftime("%d %B").lstrip("0") + ("" if t.year == today.year else f" {t.year}")


def list_time(ts):
    t = local(ts)
    if not t:
        return ""
    return clock(ts) if t.date() == datetime.now(IST).date() else t.strftime("%d %b").lstrip("0")


def channel(sender_id):
    return "Telegram" if is_telegram(sender_id) else "WhatsApp" if sender_id.isdigit() else "Test"


def raw_id(sender_id):
    return sender_id[len(TELEGRAM_PREFIX):] if is_telegram(sender_id) else sender_id


def label(s):
    return f"{s['name']} ({raw_id(s['sender_id'])})" if s["name"] else raw_id(s["sender_id"])


def test_mode():
    return st.session_state.get("test_mode", False)


def esc(text):
    return html.escape(text or "")


def dp(name, key, size=""):
    """A round profile picture with the student's initials, in a colour that stays the same for each student."""
    top, bottom = AVATAR_COLORS[int(hashlib.md5(key.encode()).hexdigest(), 16) % len(AVATAR_COLORS)]
    words = (name or "?").split()
    initials = (words[0][0] + (words[1][0] if len(words) > 1 else "")).upper()
    return f'<div class="dp {size}" style="background:linear-gradient(180deg,{top},{bottom})">{esc(initials)}</div>'


def mitr_dp(size=""):
    inner = (f'<img src="data:image/png;base64,{base64.b64encode(LOGO.read_bytes()).decode()}">'
             if LOGO.exists() else "M")
    return f'<div class="dp mitr {size}">{inner}</div>'


def chat_html(messages, name, key, short=False):
    """The chat as messenger bubbles: picture beside the last bubble of each run, time in every bubble, ticks on
    sent replies, a date line when the day changes. Newest at the bottom (column-reverse keeps it scrolled down)."""
    items, prev_day = [], None
    student_dp, volunteer_dp = dp(name, key), mitr_dp()
    for i, m in enumerate(messages):
        ts = m.get("received_at")
        d = day_label(ts)
        if d and d != prev_day:
            items.append(f'<div class="day"><span>{d}</span></div>')
            prev_day = d
        out = m["direction"] == "outgoing"
        nxt = messages[i + 1] if i + 1 < len(messages) else None
        last = nxt is None or nxt["direction"] != m["direction"] or day_label(nxt.get("received_at")) != d
        waiting = not out and m.get("status") in WAITING
        cls = "out" if out else "risk" if waiting and m.get("flagged") else "new" if waiting else "in"
        tags = [t for t in ["no reply needed" if m.get("status") == "ignored" else "",
                            m.get("note") or ("waiting for a reply" if waiting else "")] if t]
        tag = f'<div class="tag">{" · ".join(tags)}</div>' if tags else ""
        tick = '<span class="tick">✓✓</span>' if out else ""
        time = f'<span class="t">{clock(ts)}{tick}</span>' if ts or out else ""
        bubble = f'<div class="b {cls}">{tag}<span class="x">{esc(m["content"])}</span>{time}</div>'
        pic = (volunteer_dp if out else student_dp) if last else '<div class="dp ghost"></div>'
        items.append(f'<div class="row {"out" if out else "in"}{" last" if last else ""}">'
                     + (bubble + pic if out else pic + bubble) + "</div>")
    return f'<div class="chatbox{" short" if short else ""}">{"".join(reversed(items))}</div>'


def section(title):
    st.html(f'<div class="sec">{esc(title)}</div>')


# ---------------- emergency contacts, one click from every page ----------------
# Human check (2026-12-03): a volunteer with a student at risk should not have to search for numbers.
# Read from campus/iitm_resources.txt, the same verified list the bot uses, so the numbers are never typed twice.
EMERGENCY_IDS = ["SECURITY", "HOSPITAL_EMERGENCY", "HOSPITAL_COUNSELLING", "TELEMANAS", "MITR"]


@st.cache_data
def emergency_contacts():
    services = {}
    for block in Path(__file__).with_name("campus").joinpath("iitm_resources.txt").read_text(encoding="utf-8").split("---"):
        fields = dict(line.split(": ", 1) for line in block.strip().splitlines() if ": " in line and not line.startswith("#"))
        if fields.get("ID") in EMERGENCY_IDS:
            services[fields["ID"]] = fields
    return [services[i] for i in EMERGENCY_IDS if i in services]


def emergency_panel():
    st.markdown("**Student in danger right now?** Call, stay with them in the chat, and tell the coordinator.")
    for s in emergency_contacts():
        hours = f" · {s['Hours']}" if s.get("Hours") else ""
        st.markdown(f"**{s['Name']}**{hours}  \n{s['Contact']}  \n<small>{s.get('For', '')}</small>",
                    unsafe_allow_html=True)
    mitr = next((s for s in emergency_contacts() if s["ID"] == "MITR"), None)
    email = next((p.strip() for p in mitr["Contact"].split(",") if "@" in p), None) if mitr else None
    if email:
        st.link_button("Email the MITR coordinator", f"mailto:{email}?subject=Urgent%3A%20student%20at%20risk",
                       icon=":material/mail:", type="primary", width="stretch")


# ---------------- top bar, on every page ----------------
def topbar(pages, current):
    students = [s for s in list_students() if st.session_state.get("show_tests") or not s["sender_id"].startswith("test_")]
    waiting, risk = sum(1 for s in students if s["waiting"]), sum(1 for s in students if s["risk"])
    chips = (f'<span class="chip">{waiting} waiting</span>'
             + (f'<span class="chip risk">{risk} at risk</span>' if risk else ""))
    with st.container(key="topbar"):
        brand, nav, tools = st.columns([2.3, 3, 1.4], vertical_alignment="center")
        brand.html(f'<div class="brand">{mitr_dp("big")}<div><div class="t1">MITR Volunteer Desk</div>'
                   f'<div>{chips}</div></div></div>')
        with nav:
            for col, p in zip(st.columns(len(pages)), pages):
                with col, st.container(key=f"nav_{'on' if p.title == current.title else 'off'}_{p.url_path}"):
                    st.page_link(p, label=p.title, icon=p.icon, width="stretch")
        sos_col, help_col, set_col = tools.columns([1.3, 1, 1])
        with sos_col.popover("Emergency", icon=":material/emergency:", width="stretch", key="emergency"):
            emergency_panel()
        with help_col.popover("Help", icon=":material/help:", width="stretch"):
            st.markdown(HELP)
        with set_col.popover("Settings", icon=":material/settings:", width="stretch"):
            st.toggle("Test mode (don't send to the student)", key="test_mode",
                      help="Send saves the reply as sent, but nothing goes to WhatsApp or Telegram.")
            st.toggle("Show test chats", key="show_tests",
                      help="Chats from test scripts (IDs starting with test_). Hidden, not deleted.")
    if test_mode():
        st.html('<div class="testbar">Test mode is on: replies are saved but not sent to students.</div>')


# ---------------- Inbox ----------------
def pick(sender_id):
    st.session_state["student"] = sender_id


def chat_row(s):
    """One row of the chat list, messenger style: picture, name, time, last message, unread count."""
    sid = s["sender_id"]
    name = s["name"] or raw_id(sid)
    last = get_thread(sid, limit=1)
    preview = ""
    if last:
        preview = ("You: " if last[-1]["direction"] == "outgoing" else "") + (last[-1]["content"] or "")
    if s["risk"]:
        preview = f'<span class="risktxt">⚠ Possible risk</span> · {esc(preview)}'
    else:
        preview = esc(preview)
    badge = f'<span class="badge">{s["waiting"]}</span>' if s["waiting"] else ""
    cls = "chatrow" + (" risk" if s["risk"] else "") + (" active" if sid == st.session_state.get("student") else "")
    with st.container(key=f"row_{sid}"):
        st.html(f'<div class="{cls}">{dp(name, sid, "big")}<div class="mid"><div class="top"><span class="name">'
                f'{esc(name)}</span><span class="time">{list_time(s["last"])}</span></div><div class="bot">'
                f'<span class="prev">{preview}</span>{badge}</div></div></div>')
        st.button(f"Open {name}", key=f"pick_{sid}", on_click=pick, args=(sid,))


def student_list(waiting, replied):
    find = st.text_input("Find a student", key="find", placeholder="Search",
                         label_visibility="collapsed", icon=":material/search:").strip().lower()
    if find:
        waiting = [s for s in waiting if find in label(s).lower()]
        replied = [s for s in replied if find in label(s).lower()]
    section(f"Needs a reply · {len(waiting)}")
    if not waiting:
        st.html('<div class="empty">Nobody is waiting. New messages appear here by themselves.</div>')
    for s in waiting:
        chat_row(s)
    section(f"Replied · {len(replied)}")
    with st.container(height=360 if len(replied) > 6 else "content", border=False):
        for s in replied:
            chat_row(s)


@st.fragment(run_every=8)  # new students and finished drafts appear by themselves
def inbox():
    students = [s for s in list_students()
                if st.session_state.get("show_tests") or not s["sender_id"].startswith("test_")]
    if not students:
        with st.container(key="panel_page"):
            st.html('<div class="empty">No students yet. When someone messages the MITR bot, they appear here.</div>')
        return
    waiting = [s for s in students if s["waiting"]]  # already newest first
    waiting = [s for s in waiting if s["risk"]] + [s for s in waiting if not s["risk"]]  # risk on top
    replied = [s for s in students if not s["waiting"]]
    if st.session_state.get("student") not in {s["sender_id"] for s in students}:
        st.session_state["student"] = (waiting or replied)[0]["sender_id"]
    sid = st.session_state["student"]
    left, middle, right = st.columns([1.15, 2.5, 1.05], gap="medium")
    with left, st.container(key="panel_list"):
        student_list(waiting, replied)
    with middle, st.container(key="panel_chat"):
        chat(sid)
    with right, st.container(key="panel_info"):
        info_panel(sid)


def chat(sender_id):
    info = get_student(sender_id)
    name = info["name"] or raw_id(sender_id)
    st.html(f'<div class="who">{dp(name, sender_id, "big")}<div><div class="n">{esc(name)}</div>'
            f'<div class="c">{channel(sender_id)} · ID {esc(raw_id(sender_id))}</div></div></div>')
    thread = get_thread(sender_id)
    st.html(chat_html(thread, name, sender_id))
    new = [m for m in thread if m["direction"] == "incoming" and m["status"] in WAITING]
    for m in new:
        reply_box(m, name, several=len(new) > 1)
    if not new:
        with st.form(f"new_{sender_id}", clear_on_submit=True, border=False):
            text = st.text_input("Write to this student", placeholder="Write a message, e.g. a check-in: 'Hey, how did the viva go?'",
                                 label_visibility="collapsed")
            if st.form_submit_button("Send", icon=":material/send:", type="primary") and text.strip():
                result = {} if test_mode() else send(sender_id, text)
                if "error" in result:
                    st.error(f"{channel(sender_id)} didn't send it: {result['error'].get('message')}")
                else:
                    save_outgoing(sender_id, text)
                    st.rerun()


def reply_box(item, name, several=False):
    if several:
        st.html(f'<div class="replyto">Reply to: <b>{esc(item["message"][:90])}</b></div>')
    if item["flagged"]:
        st.html('<div class="riskbar">⚠ Possible risk. Follow MITR\'s crisis steps and tell the coordinator now. All emergency numbers: red Emergency button at the top.</div>')
    if item["content_flag"] != "none":
        st.html(f'<div class="flagbar">{esc(FLAG_TEXT.get(item["content_flag"], item["content_flag"].replace("_", " ")))}</div>')
    # practising on a live message only when the risk check has run and found nothing (nobody in crisis waits)
    can_practise = item["flagged"] is False and item["content_flag"] != "not_text"
    if can_practise and st.toggle("Practise first: write my own reply and get feedback", key=f"practise_{item['id']}"):
        write_own(item)
        return
    if item["status"] == "drafting":
        st.html('<div class="replyto">The bot is writing a draft. It appears here in a few seconds.</div>')
        st.button("No reply needed", key=f"ignore_{item['id']}", on_click=done_ignore, args=(item,))
        return
    if item["status"] == "failed":
        st.html('<div class="replyto">No draft for this one. Please write the reply yourself.</div>')
    text = st.text_area("Reply", value=item["draft_reply"] or "", key=f"draft_{item['id']}", height=110,
                        label_visibility="collapsed", placeholder=f"Write your reply to {name}...",
                        help="The bot's draft. Change anything before sending.")
    a, b, c, _ = st.columns([1.1, 1.4, 1.6, 0.9])
    if a.button("Send", key=f"send_{item['id']}", type="primary", icon=":material/send:", width="stretch",
                disabled=not text.strip()):
        send_reply(item, text)
    b.button("No reply needed", key=f"ignore_{item['id']}", width="stretch", on_click=done_ignore, args=(item,),
             help="For messages like 'ok' or 'thanks'.")
    key = f"approx_{item['id']}"
    if c.button("Approximate score", key=f"approxbtn_{item['id']}", width="stretch", disabled=not text.strip(),
                help="Beta: a rough 1-5 score from a small local grading model. English only. It does not "
                     "reliably tell weak replies from good ones, so your own judgement comes first. About half a minute."):
        with st.spinner("Scoring the reply (about 30-40 seconds)..."):
            try:
                result = approx_score(item["message"], text, get_history_before(item["sender_id"], item["id"]))
            except Exception as e:
                result = {"error": str(e)}
        st.session_state[key] = {"text": text, **result}
    if key in st.session_state:
        show_approx(st.session_state[key], text)


def show_approx(result, text):
    """The local grader's 1-5 scores for the reply text they were made for (local_score.py)."""
    if result.get("error"):
        st.caption(f"Approximate score failed: {result['error']}")
        return
    if result.get("skipped"):
        st.caption(result["skipped"])
        return
    old = " (for an earlier version of the reply, press the button again)" if result["text"] != text else ""
    section("Score 1-5 (beta)")
    st.caption("Approximate score from a small local grader, English only. A rough hint, not a measure" + old)
    st.html(" · ".join(f"{esc(q)} <b>{s if s else '?'}</b>/5" for q, s in result["scores"].items()))
    with st.expander("Why these scores"):
        for q, why in result["reasons"].items():
            st.markdown(f"**{q}:** {why}")


def next_student(item):
    """After a reply: if this student has nothing else waiting, the inbox opens the next waiting student."""
    rest = [m for m in get_thread(item["sender_id"])
            if m["direction"] == "incoming" and m["status"] in WAITING and m["id"] != item["id"]]
    if not rest:
        st.session_state.pop("student", None)


def done_ignore(item):
    mark_ignored(item["id"])
    next_student(item)


def send_reply(item, text, feedback=None):
    """Sends (unless test mode), marks it sent, keeps the training feedback if there is one, opens the next student."""
    result = {} if test_mode() else send(item["sender_id"], text)
    if "error" in result:
        st.error(f"{channel(item['sender_id'])} didn't send it: {result['error'].get('message', result)}")
        return
    mark_sent(item["id"], item["sender_id"], text)
    if feedback:
        save_feedback(item["id"], json.dumps(feedback, ensure_ascii=False))
    st.session_state.pop(f"check_{item['id']}", None)
    next_student(item)
    st.toast("Reply sent" if not test_mode() else "Saved (test mode, not sent)", icon=":material/check_circle:")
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
        own = st.text_area("Your reply", key=f"own_{item['id']}", height=110, label_visibility="collapsed",
                           placeholder="Write what you would send. The bot's draft is shown after the feedback.")
        if st.button("Check my reply", key=f"checkbtn_{item['id']}", type="primary", disabled=not own.strip()):
            st.session_state[key] = check(item["message"], own, get_history_before(item["sender_id"], item["id"]),
                                          bool(item["flagged"]))
            st.rerun()
        return
    fb = st.session_state[key]
    mine, bots = st.columns(2)
    with mine:
        section("Your reply")
        st.write(fb["practice_reply"])
        show_feedback(fb)
    with bots:
        section("The bot's draft")
        st.write(item["draft_reply"] or ("(the bot is still writing its draft - it appears here in a few seconds)"
                                         if item["status"] == "drafting" else "(no draft for this one)"))
    final = st.text_area("Reply to send", value=fb["practice_reply"], key=f"final_{item['id']}", height=110,
                         help="Yours - change it if the feedback or the draft gave you an idea.")
    a, b, c = st.columns([1, 1.4, 1])
    if a.button("Send my reply", key=f"sendown_{item['id']}", type="primary", icon=":material/send:",
                disabled=not final.strip()):
        send_reply(item, final, fb)
    if b.button("Send the bot's draft", key=f"sendbot_{item['id']}", disabled=not item["draft_reply"]):
        send_reply(item, item["draft_reply"], fb)
    if c.button("Write again", key=f"again_{item['id']}"):
        st.session_state.pop(key)
        st.rerun()


# ---------------- right panel: about the student (always visible, saves by itself) ----------------
def save_notes(sender_id):
    save_student_notes(sender_id, st.session_state[f"notes_{sender_id}"])
    st.toast("Notes saved", icon=":material/check_circle:")


def correct_mood(sender_id, day, reason):
    save_mood(sender_id, datetime.fromisoformat(day).date(), st.session_state[f"mood_{sender_id}_{day}"], reason,
              corrected=True)
    st.toast("Mood corrected", icon=":material/check_circle:")


def info_panel(sender_id):
    info = get_student(sender_id)
    moods = get_moods(sender_id, days=7)
    section("Mood this week")
    if moods:
        latest = moods[-1]
        low = len(moods) >= 3 and all(m["mood"] in ("very low", "low") for m in moods[-3:])
        dots = "".join(f'<div class="dot" title="{esc(m["day"])}: {esc(m["mood"])}" '
                       f'style="background:{MOOD_COLOR.get(m["mood"], "#A3A3A3")}"></div>' for m in moods)
        days = "".join(f'<span>{datetime.fromisoformat(m["day"]).strftime("%a")[:2]}</span>' for m in moods)
        st.html(f'<span class="moodpill" style="background:{MOOD_COLOR.get(latest["mood"], "#A3A3A3")}">'
                f'{esc(latest["mood"].capitalize())}</span>'
                f'<div class="dots">{dots}</div><div class="dotlbl">{days}</div>'
                + (f'<div class="summary" style="margin-top:6px">{esc(latest["reason"])}</div>' if latest["reason"] else "")
                + ('<div class="note">Low 3 chatting days in a row. Worth a gentle check-in.</div>' if low else ""))
        st.selectbox("Not right? Correct today's mood", MOODS, index=MOODS.index(latest["mood"]),
                     key=f"mood_{sender_id}_{latest['day']}", on_change=correct_mood,
                     args=(sender_id, latest["day"], latest["reason"]))
    else:
        st.html('<div class="empty">No estimate yet. It updates by itself after every 10 messages in a day.</div>')
    if st.button("Update mood now", key=f"moodnow_{sender_id}", icon=":material/refresh:", width="stretch",
                 help="Estimates today's mood from today's chat (about 10 seconds). The bot's estimate, not a diagnosis."):
        from mood import estimate_mood  # here, not at the top: it loads the model code
        with st.spinner("Reading today's chat..."):
            try:
                if estimate_mood(sender_id) is None:
                    st.toast("No messages today to estimate from.")
                else:
                    st.rerun()
            except Exception as e:
                st.toast(f"Couldn't estimate the mood: {e}")
    section("Notes (only volunteers see these)")
    st.text_area("Notes", value=info["notes"], key=f"notes_{sender_id}", height=90, label_visibility="collapsed",
                 placeholder="e.g. 2nd year PhD, guide issues, prefers Hinglish", on_change=save_notes, args=(sender_id,))
    section("Earlier days")
    st.html(f'<div class="summary">{esc(get_running_summary(sender_id)[0] or "No earlier days yet.")}</div>')


# ---------------- Practice ----------------
def shown(m):
    """A past message for display only (no waiting / risk highlight)."""
    return {"direction": m["direction"], "content": m["content"], "received_at": m["received_at"]}


def practice():
    """Practice on past real messages: the bot's draft and what was actually sent stay hidden until the check."""
    with st.container(key="panel_page"):
        section("Practice on past messages · nothing is sent")
        past = [p for p in load_sent(limit=200) if p["draft_reply"]]
        if not past:
            st.html('<div class="empty">No past messages to practise on yet.</div>')
            return
        if "practice_id" not in st.session_state or all(p["id"] != st.session_state.practice_id for p in past):
            st.session_state.practice_id = random.choice(past)["id"]
        item = next(p for p in past if p["id"] == st.session_state.practice_id)
        history = get_history_before(item["sender_id"], item["id"], limit=6)  # what the feedback model gets
        earlier = [shown(m) for m in get_thread(item["sender_id"], limit=80) if m["id"] < item["id"]][-6:]
        name = get_student(item["sender_id"])["name"] or "Student"
        st.html(chat_html(earlier + [{"direction": "incoming", "content": item["message"], "status": "pending",
                                      "received_at": item["received_at"], "note": "the message to answer"}],
                          name, item["sender_id"], short=True))
        key = f"practice_{item['id']}"
        if key not in st.session_state:
            own = st.text_area("What would you reply?", key=f"pown_{item['id']}", height=110, label_visibility="collapsed",
                               placeholder="What would you reply? The bot's draft and the real reply are shown after the check.")
            a, b, _ = st.columns([1.2, 1.2, 3])
            if a.button("Check my reply", type="primary", disabled=not own.strip(), width="stretch"):
                st.session_state[key] = check(item["message"], own, history, bool(item["flagged"]))
                st.rerun()
        else:
            fb = st.session_state[key]
            mine, others = st.columns(2)
            with mine:
                section("Your reply")
                st.write(fb["practice_reply"])
                show_feedback(fb)
            with others:
                section("The bot's draft")
                st.write(item["draft_reply"])
                section("What the volunteer actually sent")
                st.write(item["sent_reply"])
            b = st.columns([1.2, 1.2, 3])[1]
        if b.button("Next message", icon=":material/arrow_forward:", width="stretch"):
            st.session_state.pop(key, None)
            st.session_state.practice_id = random.choice(past)["id"]
            st.rerun()


# ---------------- My feedback ----------------
@st.fragment(run_every=10)  # feedback appears as each reply is scored
def my_feedback():
    with st.container(key="panel_page"):
        unscored = len(load_sent(limit=200, unscored_only=True))
        top, button = st.columns([3, 1], vertical_alignment="center")
        top.html('<div class="sec">My feedback</div><div class="summary">Your sent replies, checked against MITR\'s '
                 'reply guidelines. A second opinion from the AI, not a grade.</div>')
        if button.button(f"Get feedback ({unscored})", disabled=not unscored, type="primary", width="stretch",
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
        if not sent:
            st.html('<div class="empty">Nothing sent yet.</div>')
    for item in sent:
        with st.container(border=True):
            name = get_student(item["sender_id"])["name"] or raw_id(item["sender_id"])
            thread = get_thread(item["sender_id"], limit=80)
            reply = next((m for m in thread if m["direction"] == "outgoing" and m["id"] > item["id"]), None)
            st.html(chat_html([{"direction": "incoming", "content": item["message"], "received_at": item["received_at"]},
                               {"direction": "outgoing", "content": item["sent_reply"],
                                "received_at": reply["received_at"] if reply else None}],
                              name, item["sender_id"], short=True))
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
    # named apart from the "Score 1-5 (beta)" box so the two are not mixed up (user, 2026-12-04)
    section("Checklist feedback (MITR guidelines)")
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
    if important:
        st.error("Important to fix: " + "; ".join(LABELS.get(k, k) for k in important))
    for note in fb.get("notes", []):
        st.warning(note)
    # the tip comes first and the checks are called basic: the yes/no checks are lenient (they passed "yo wassup"
    # to a "hi" 6 of 6, user 2026-12-04; caught 21 of 36 real fails in the rubric test), the tip is the useful part
    # (eval/rubric_sample20_my_verdicts.md)
    if fb.get("tip"):
        st.info(f"Main suggestion: {fb['tip']}")
    if fb.get("good"):
        st.success(f"Good: {fb['good']}")
    st.progress((len(passed) + len(partly) / 2) / max(1, n),
                text=f"Basic checks: {len(passed)} of {n} met" + (f", {len(partly)} partly" if partly else ""))
    st.caption("Basic checks are minimum standards (nothing wrong or harmful). Meeting all of them does not mean "
               "the reply is as good as it could be: read the suggestion above.")
    with st.expander("All checks"):
        st.write("\n".join([f"- Missed{' (important)' if k in MUST else ''}: {LABELS.get(k, k)}" for k in missed] +
                           [f"- Partly: {LABELS.get(k, k)}" for k in partly] +
                           [f"- Met: {LABELS.get(k, k)}" for k in passed]))


# ---------------- layout ----------------
st.html(CSS)
PAGES = [st.Page(inbox, title="Inbox", icon=":material/inbox:", url_path="inbox", default=True),
         st.Page(practice, title="Practice", icon=":material/school:", url_path="practice"),
         st.Page(my_feedback, title="My feedback", icon=":material/insights:", url_path="feedback")]
current = st.navigation(PAGES, position="hidden")
topbar(PAGES, current)
st.write("")
current.run()
