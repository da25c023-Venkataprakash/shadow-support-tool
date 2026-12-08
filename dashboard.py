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
from collections import Counter
from datetime import datetime, timedelta, timezone
from difflib import SequenceMatcher
from pathlib import Path

import streamlit as st

from channels import send, is_telegram, TELEGRAM_PREFIX
from feedback import LABELS, score_reply
from local_score import approx_score
from rubric import MUST
from storage import (load_sent, mark_sent, mark_ignored, get_moods, save_mood, get_history_before, save_feedback,
                     list_students, get_thread, get_student, save_student_notes, save_outgoing, get_running_summary,
                     load_draft_use, student_stats)

MOODS = ["very low", "low", "mixed", "okay", "good"]  # same list as mood.py (not imported: it loads the model code)
# one scale from warm (low) to blue-green (good); not red, which means risk (2026-12-04 redesign)
MOOD_COLOR = {"very low": "#C4572A", "low": "#E08A4F", "mixed": "#98A2B3", "okay": "#5B9BB5", "good": "#2D7A5F"}
IST = timezone(timedelta(hours=5, minutes=30))
WAITING = ("drafting", "pending", "failed")
LOGO = Path(__file__).parent / "assets" / "mitr_logo.png"
# muted avatar colours that sit well with the blue accent (one per student, by id); was bright pinks and purples
AVATAR_COLORS = [("#7A93C2", "#5B7DB1"), ("#A68BC4", "#8E6BAF"), ("#D9A45A", "#C98A2B"), ("#8DB596", "#6E9B76"),
                 ("#D08CA0", "#C26D86"), ("#6FA9BD", "#3F8FA8"), ("#B8916E", "#A47551")]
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
/* Look of the 2008-2012 web, so it does not read as an "AI site" (user, 2026-12-04): system fonts at 13px, crisp
   1px borders, small corners, no soft shadows or glowing halos. A mix, not a copy of one site's colours:
   - boxes with a grey title strip and blue bold names (early Facebook),
   - a light-blue header with tabs: white active tab, grey inactive ones (early Reddit),
   - chat bubbles, light blue for our replies, small square pictures (early Skype).
   Red only for risk, yellow notice boxes for warnings. Same blue in .streamlit/config.toml. */
:root { --accent: #2D5FAA; --accent-dark: #1F4787; --link: #2D5FAA; --head: #DCE8F6; --head-line: #9DB7D9;
        --strip: #EEF1F6; --ink: #222; --muted: #6B7280; --line: #C5CEDC; --line-soft: #E1E6EE; --bg: #EEF0F4;
        --card: #FFFFFF; --hover: #F2F5FA; --mine: #DDEEFB; --mine-line: #B3D3EE;
        --risk: #C62828; --risk-soft: #FDECEC; --warn: #6B5300; --warn-soft: #FFF9D7; --warn-line: #E2C822;
        --tg: var(--accent); --grad: var(--accent); }
.stApp, .stApp button, .stApp input, .stApp textarea, .chatrow, .b, .brand, .sec, .who, .summary {
  font-family: "Lucida Grande", Tahoma, Verdana, "Segoe UI", Arial, sans-serif; }
.stApp { background: var(--bg); }
.stApp p, .stApp li { font-size: 13.5px; }
[data-testid="stHeader"] { display: none; }
[data-testid="stToolbar"] { display: none; }
[data-testid="stMainBlockContainer"] { padding-top: 0.6rem; padding-bottom: 1rem; max-width: 1500px; }

/* header: light blue strip with tabs */
.st-key-topbar { background: var(--head); border: 1px solid var(--head-line); border-radius: 3px; padding: 6px 12px 0; }
.brand { display: flex; align-items: center; gap: 10px; padding-bottom: 6px; }
.brand .t1 { font-size: 17px; font-weight: bold; color: #1D3557; }
.brand .t1 b { color: var(--accent); }
.chip { display: inline-block; padding: 0 6px; border-radius: 2px; font-size: 11px; font-weight: bold;
        background: #fff; color: var(--accent); border: 1px solid var(--head-line); margin-right: 5px; }
.chip.risk { background: var(--risk); color: #fff; border-color: var(--risk); }
.st-key-topbar [data-testid="stPageLink"] a { border-radius: 3px 3px 0 0; padding: 5px 14px; justify-content: center;
  background: #EEF3FA; border: 1px solid var(--head-line); border-bottom: none; margin-top: 4px; }
.st-key-topbar [data-testid="stPageLink"] a * { color: var(--accent) !important; font-weight: bold; font-size: 13px; }
.st-key-topbar [data-testid="stPageLink"] a:hover { background: #fff; }
[class*="st-key-nav_on"] [data-testid="stPageLink"] a { background: #fff !important; }
[class*="st-key-nav_on"] [data-testid="stPageLink"] a * { color: #1D3557 !important; }
.st-key-topbar button { white-space: nowrap; }
.st-key-emergency button { background: linear-gradient(#E04B4B, #C62828) !important; border: 1px solid #9E1F1F !important;
                           color: #fff !important; }
.st-key-emergency button * { color: #fff !important; }

/* boxes with a grey title strip */
.st-key-panel_list, .st-key-panel_chat, .st-key-panel_info, .st-key-panel_page, .st-key-panel_drafts, [class*="st-key-fbcard_"] {
  background: var(--card); border: 1px solid var(--line); border-radius: 3px; padding: 8px 10px; box-shadow: none; }
.sec { font-size: 12px; font-weight: bold; color: #333; background: var(--strip); border: 1px solid var(--line-soft);
       border-radius: 2px; padding: 4px 8px; margin: 10px 0 6px; }
.empty { color: var(--muted); font-size: 13px; padding: 6px 2px; }
.summary { font-size: 13px; color: var(--ink); line-height: 1.5; }
[data-testid="stExpander"] details { border-radius: 3px !important; border-color: var(--line) !important; }
[data-testid="stAlert"] { border-radius: 3px !important; }

/* pictures: small squares */
.dp { width: 32px; height: 32px; border-radius: 3px; flex: none; display: flex; align-items: center; justify-content: center;
      color: #fff; font-weight: bold; font-size: 13px; overflow: hidden; border: 1px solid rgba(0, 0, 0, .12); }
.dp.big { width: 40px; height: 40px; font-size: 15px; }
.dp.ghost { visibility: hidden; }
.dp img { width: 100%; height: 100%; object-fit: cover; background: #fff; }
.dp.mitr { background: var(--accent); }

/* chat list; an invisible button lies over each row to open it */
[class*="st-key-row_"] { position: relative; gap: 0; }
/* the button was only as wide as its hidden label, so only the picture opened the chat (user, 2026-12-04) */
[class*="st-key-pick_"] { position: absolute; inset: 0; z-index: 3; width: 100% !important; }
[class*="st-key-pick_"] div, [class*="st-key-pick_"] button { width: 100% !important; height: 100% !important; }
[class*="st-key-pick_"] button { opacity: 0; cursor: pointer; }
/* the row's text must not catch the click (clicking a name or the last message did nothing: user, 2026-12-04) */
[class*="st-key-row_"] [data-testid="stHtml"], .chatrow, .chatrow * { pointer-events: none; user-select: none; }
.chatrow { display: flex; gap: 10px; align-items: center; padding: 7px 6px; border-bottom: 1px solid var(--line-soft); }
[class*="st-key-row_"]:hover .chatrow { background: var(--hover); }
.chatrow.active, [class*="st-key-row_"]:hover .chatrow.active { background: #E3ECF8; box-shadow: inset 3px 0 0 var(--accent); }
.chatrow .mid { flex: 1; min-width: 0; }
.chatrow .top, .chatrow .bot { display: flex; justify-content: space-between; gap: 8px; align-items: center; }
.chatrow .name { font-weight: bold; font-size: 13px; color: var(--link); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.chatrow .time { font-size: 11px; color: var(--muted); flex: none; }
.chatrow .prev { font-size: 12px; color: #555; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.chatrow .risktxt { color: var(--risk); font-weight: bold; }
.chatrow .badge { background: var(--accent); color: #fff; border-radius: 2px; min-width: 18px; height: 17px; font-size: 11px;
                  font-weight: bold; display: flex; align-items: center; justify-content: center; padding: 0 4px; flex: none; }
.chatrow.risk .badge { background: var(--risk); }

/* buttons: small, slightly glossy, 3px corners; pressed = pushed in */
[data-testid^="stBaseButton"] { border-radius: 3px !important; font-weight: bold; font-size: 13px; min-height: 32px;
                                box-shadow: none; transition: none; }
[data-testid="stBaseButton-primary"], [data-testid="stBaseButton-primaryFormSubmit"] {
  background: linear-gradient(#4A78C2, var(--accent)) !important; border: 1px solid var(--accent-dark) !important; color: #fff !important; }
[data-testid="stBaseButton-primary"]:not(:disabled):hover, [data-testid="stBaseButton-primaryFormSubmit"]:not(:disabled):hover {
  background: linear-gradient(#5584CC, #3468B6) !important; }
[data-testid="stBaseButton-secondary"], [data-testid="stBaseButton-secondaryFormSubmit"] {
  background: linear-gradient(#FFFFFF, #ECEFF4) !important; border: 1px solid #A9B4C6 !important; color: #333 !important; }
[data-testid="stBaseButton-secondary"]:not(:disabled):hover, [data-testid="stBaseButton-secondaryFormSubmit"]:not(:disabled):hover {
  background: linear-gradient(#FFFFFF, #E2E7EF) !important; border-color: #8C99AE !important; }
[data-testid^="stBaseButton"]:not(:disabled):active { box-shadow: inset 0 1px 3px rgba(0, 0, 0, .25) !important; }
.st-key-emergency button:hover { background: linear-gradient(#E85A5A, #B71C1C) !important; }

/* chat, messenger-window style */
.who { display: flex; align-items: center; gap: 10px; padding: 4px 4px 8px; margin-bottom: 8px; border-bottom: 1px solid var(--line-soft); }
.who .n { font-weight: bold; font-size: 15px; color: var(--link); }
.who .c { font-size: 12px; color: var(--muted); }
.chatbox { height: 420px; overflow-y: auto; display: flex; flex-direction: column-reverse; gap: 3px; padding: 10px 12px;
           border-radius: 2px; background: #F7F9FC; border: 1px solid var(--line); }
.chatbox.short { height: auto; max-height: 360px; }
.row { display: flex; align-items: flex-end; gap: 8px; }
.row.out { justify-content: flex-end; }
.row.last { margin-bottom: 6px; }
.b { max-width: 72%; padding: 6px 10px 7px; border-radius: 6px; font-size: 13.5px; line-height: 1.45; color: var(--ink);
     background: #fff; border: 1px solid var(--line); }
.b::after { content: ""; display: block; clear: both; }
.b .x { white-space: pre-wrap; word-wrap: break-word; }
.b.out { background: var(--mine); border-color: var(--mine-line); }
.b.new { border: 1px solid var(--accent); box-shadow: inset 3px 0 0 var(--accent); }
.b.risk { border: 1px solid var(--risk); box-shadow: inset 3px 0 0 var(--risk); }
.t { float: right; margin: 6px -3px -4px 12px; font-size: 10.5px; color: var(--muted); white-space: nowrap; }
.b.out .t { color: #4A6E92; }
.tick { margin-left: 3px; letter-spacing: -2px; padding-right: 2px; font-style: normal; }
.tag { font-size: 11px; font-weight: bold; color: var(--accent); margin-bottom: 2px; }
.b.risk .tag { color: var(--risk); }
.day { display: flex; justify-content: center; margin: 8px 0 6px; border-top: 1px solid var(--line-soft); }
.day span { background: #F7F9FC; color: var(--muted); font-size: 11px; font-weight: bold; padding: 0 8px; margin-top: -8px; }
.riskbar { background: var(--risk-soft); color: var(--risk); border: 1px solid #E8A5A5; border-radius: 2px;
           padding: 8px 12px; font-weight: bold; font-size: 13px; margin: 8px 0 2px; }
.flagbar { background: var(--warn-soft); color: var(--warn); border: 1px solid var(--warn-line); border-radius: 2px;
           padding: 7px 12px; margin: 8px 0 2px; font-size: 13px; }
.replyto { font-size: 12px; color: var(--muted); margin: 8px 0 2px; }
.replyto b { color: var(--ink); }
[data-testid="stTextArea"] textarea { border-radius: 2px; font-size: 13.5px; }
[data-testid="stTextArea"] [data-baseweb="textarea"], [data-testid="stTextInput"] [data-baseweb="input"] {
  border: 1px solid #A9B4C6 !important; border-radius: 2px !important; background: #fff; }

/* info panel */
.moodpill { display: inline-block; padding: 2px 10px; border-radius: 2px; color: #fff; font-weight: bold; font-size: 13px; }
.dots { display: flex; gap: 5px; margin: 8px 0 2px; }
.dot { width: 20px; height: 20px; border-radius: 2px; border: 1px solid rgba(0, 0, 0, .1); }
.dotlbl { display: flex; gap: 5px; font-size: 10px; color: var(--muted); }
.dotlbl span { width: 20px; text-align: center; }
.note { font-size: 12px; color: var(--warn); background: var(--warn-soft); border: 1px solid var(--warn-line); border-radius: 2px;
        padding: 5px 8px; margin-top: 6px; }
[data-testid="stMetricValue"] { font-size: 22px; font-weight: bold; color: var(--accent); }

/* a little warmth (user, 2026-12-06: "beautify a little", keep the old look). Still early-2010s web: a faint
   dotted page texture, slightly glossy title strips and header, boxes that sit up a little, stat boxes, a
   greeting and a footer line. */
.stApp { background: radial-gradient(#DCE2EC 0.8px, transparent 0.8px) 0 0 / 14px 14px, var(--bg); }
.st-key-topbar { background: linear-gradient(#EAF1FB, #D6E4F5); border-bottom: 2px solid var(--accent); }
.brand .hello { font-size: 12px; color: #4A5D78; margin-bottom: 3px; }
.sec { background: linear-gradient(#FAFBFC, #E8ECF2); text-shadow: 0 1px 0 #fff; }
.st-key-panel_list, .st-key-panel_chat, .st-key-panel_info, .st-key-panel_page, .st-key-panel_drafts,
[class*="st-key-fbcard_"] { box-shadow: 0 1px 2px rgba(30, 50, 80, .10); }
[data-testid="stMetric"] { background: linear-gradient(#FFFFFF, #F3F6FA); border: 1px solid var(--line-soft);
                           border-radius: 3px; padding: 6px 10px; }
[data-testid="stMetricLabel"] * { font-size: 12px !important; color: #4A5D78 !important; }
[class*="st-key-row_"]:hover .chatrow { box-shadow: inset 3px 0 0 var(--head-line); }
/* header like a cover strip: soft overlapping circles (chat bubbles) drawn with gradients on the right */
.st-key-topbar { background:
    radial-gradient(circle at 96% 30%, rgba(255,255,255,.55) 0 26px, transparent 27px),
    radial-gradient(circle at 91% 75%, rgba(255,255,255,.35) 0 18px, transparent 19px),
    radial-gradient(circle at 86% 20%, rgba(45,95,170,.10) 0 14px, transparent 15px),
    radial-gradient(circle at 80% 70%, rgba(63,143,168,.12) 0 10px, transparent 11px),
    linear-gradient(100deg, #EAF1FB 0%, #D6E4F5 60%, #CFE6EC 100%); }
.ttag { flex: none; font-size: 10px; font-weight: bold; color: #fff; padding: 1px 5px; border-radius: 2px;
        margin-right: auto; margin-left: 6px; letter-spacing: .2px; }
.tip { margin-top: 12px; background: #FFFDF2; border: 1px solid #EADFA8; border-left: 4px solid #E2C822;
       border-radius: 2px; padding: 7px 10px; font-size: 12.5px; color: #4A4020; line-height: 1.45; }
.tiphead { font-weight: bold; font-size: 11px; text-transform: uppercase; letter-spacing: .5px; color: #8A7300;
           margin-bottom: 2px; }
.foot { text-align: center; font-size: 11.5px; color: #7A869A; margin: 18px 0 4px; }
.foot b { color: var(--accent); }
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


def esc(text):
    return html.escape(text or "")


def dp(name, key, size=""):
    """A square profile picture with the student's initials, in a colour that stays the same for each student."""
    top, bottom = AVATAR_COLORS[int(hashlib.md5(key.encode()).hexdigest(), 16) % len(AVATAR_COLORS)]
    words = (name or "?").split()
    initials = (words[0][0] + (words[1][0] if len(words) > 1 else "")).upper()
    return f'<div class="dp {size}" style="background:{bottom}">{esc(initials)}</div>'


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
# MITR is here for the coordinator, not as a service: its "For" line is written for the bot's search (2026-12-06)
EMERGENCY_NOTE = {"MITR": "Your coordinator - tell them about any student at risk."}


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
        st.markdown(f"**{s['Name']}**{hours}  \n{s['Contact']}  \n<small>{EMERGENCY_NOTE.get(s['ID'], s.get('For', ''))}</small>",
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
    now = datetime.now(IST)
    part = "morning" if now.hour < 12 else "afternoon" if now.hour < 17 else "evening"
    hello = f"Good {part} · {now.strftime('%A')} {now.day} {now.strftime('%b')} · thank you for being here"
    with st.container(key="topbar"):
        brand, nav, tools = st.columns([2, 2.8, 2.4], vertical_alignment="center")  # tools was 1.4: labels cut off
        brand.html(f'<div class="brand">{mitr_dp("big")}<div><div class="t1"><b>MITR</b> Volunteer Desk</div>'
                   f'<div class="hello">{hello}</div><div>{chips}</div></div></div>')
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
            # "Test mode" removed 2026-12-04 (user): a reply saved in test mode showed in the chat as sent, but the
            # student never got it, and the next drafts read it as said. Testing is done from our own Telegram.
            st.toggle("Show beta score (experimental)", key="show_beta",
                      help="Adds an 'Approximate score' button under each draft: a rough 1-5 score from a small "
                           "local model, English only. Tested: not reliable enough to trust (see local_score.py).")
            st.toggle("Show test chats", key="show_tests",
                      help="Chats from test scripts (IDs starting with test_). Hidden, not deleted.")


# ---------------- Inbox ----------------
def pick(sender_id):
    st.session_state["student"] = sender_id


# a small coloured tag with the topic of the student's latest message (from the classifier), so the list is easier
# to scan and less grey (user, 2026-12-06). Not red: red means risk.
TOPIC_TAG = {"placement_career_anxiety": ("Placements", "#D9822B"), "academic_competitive_stress": ("Academics", "#3F8FA8"),
             "family_pressure": ("Family", "#8E6BAF"), "relationship_issues": ("Relationships", "#C26D86"),
             "homesickness_loneliness": ("Lonely", "#5B9BB5"), "low_mood": ("Low mood", "#7A869A"),
             "guide_supervisor_conflicts": ("Guide", "#6E9B76"), "pg_research_life": ("Research", "#A47551"),
             "harassment_abuse_disclosure": ("Harassment", "#6B3FA0")}
# one tip a day for volunteers, from the guidance the bot follows (knowledge_base/reply_types.txt,
# crisis_reply_steps.txt: WHO mhGAP and Psychological First Aid)
TIPS = ["Name the feeling before offering any idea: \"That sounds exhausting\" comes before \"Have you tried...\".",
        "One question at a time. Two questions in one message usually get one answer.",
        "If you're worried about suicide, ask directly. Asking does not put the idea in their head (WHO).",
        "Use their own words back to them. It shows you really read what they wrote.",
        "Don't promise what you can't keep, like \"you'll definitely get placed\".",
        "Short is kind. A few warm lines read better on a phone than a long paragraph.",
        "Thank them for telling you, especially when it was hard to say.",
        "Ideas only when they ask, or once you understand what happened. Listening comes first.",
        "If someone could get hurt right now, call campus security first, then keep talking."]


def chat_row(s):
    """One row of the chat list, messenger style: picture, name, topic tag, time, last message, unread count."""
    sid = s["sender_id"]
    name = s["name"] or raw_id(sid)
    recent = get_thread(sid, limit=8)
    last = recent[-1:]
    topic = next((m["topic"] for m in reversed(recent) if m["direction"] == "incoming" and m["topic"] in TOPIC_TAG), None)
    tag = (f'<span class="ttag" style="background:{TOPIC_TAG[topic][1]}">{TOPIC_TAG[topic][0]}</span>'
           if topic else "")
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
                f'{esc(name)}</span>{tag}<span class="time">{list_time(s["last"])}</span></div><div class="bot">'
                f'<span class="prev">{preview}</span>{badge}</div></div></div>')
        st.button(f"Open {name}", key=f"pick_{sid}", on_click=pick, args=(sid,), width="stretch")


def student_list(waiting, replied):
    find = st.text_input("Find a student", key="find", placeholder="Search",
                         label_visibility="collapsed", icon=":material/search:").strip().lower()
    if find:
        waiting = [s for s in waiting if find in label(s).lower()]
        replied = [s for s in replied if find in label(s).lower()]
    section(f"Needs a reply · {len(waiting)}")
    if not waiting:
        st.html('<div class="empty">✅ No students waiting. New messages appear here by themselves.</div>')
    for s in waiting:
        chat_row(s)
    section(f"Replied · {len(replied)}")
    with st.container(height=360 if len(replied) > 6 else "content", border=False):
        for s in replied:
            chat_row(s)
    # folded (2026-12-06): an experienced volunteer doesn't need it every day, and it took space in the inbox
    with st.expander("Volunteer tip", icon=":material/lightbulb:"):
        st.html(f'<div class="tip">{esc(TIPS[datetime.now(IST).toordinal() % len(TIPS)])}</div>')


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
    total, days, last_day = student_stats(sender_id)
    seen = ("" if not last_day else " · last wrote today" if last_day == datetime.now(IST).date()
            else f" · last wrote {last_day.day} {last_day:%b}")
    st.html(f'<div class="who">{dp(name, sender_id, "big")}<div><div class="n">{esc(name)}</div>'
            f'<div class="c">{channel(sender_id)} · ID {esc(raw_id(sender_id))}</div>'
            f'<div class="c">{days} chatting day{"s" if days != 1 else ""} · {total} messages{seen}</div></div></div>')
    thread = get_thread(sender_id)
    st.html(chat_html(thread, name, sender_id))
    new = [m for m in thread if m["direction"] == "incoming" and m["status"] in WAITING]
    for m in new:
        reply_box(m, name, several=len(new) > 1)
    if not new:
        with st.form(f"new_{sender_id}", clear_on_submit=True, border=False):
            text = st.text_input("Write to this student", placeholder="Write a message and press Enter, e.g. 'Hey, how did the viva go?'",
                                 label_visibility="collapsed")
            if st.form_submit_button("Send", icon=":material/send:", type="primary") and text.strip():
                result = send(sender_id, text)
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
    if item.get("knowledge"):  # what the draft was built on (RAG): card, CBT technique, campus office (8 Dec 2026)
        st.caption(f":material/menu_book: Knowledge used: {item['knowledge']}")
    beta = st.session_state.get("show_beta", False)  # Settings switch, off by default
    a, b, c, _ = st.columns([1.1, 1.4, 1.6, 0.9])
    if a.button("Send", key=f"send_{item['id']}", type="primary", icon=":material/send:", width="stretch",
                disabled=not text.strip()):
        send_reply(item, text)
    b.button("No reply needed", key=f"ignore_{item['id']}", width="stretch", on_click=done_ignore, args=(item,),
             help="For messages like 'ok' or 'thanks'.")
    key = f"approx_{item['id']}"
    if beta and c.button("Approximate score", key=f"approxbtn_{item['id']}", width="stretch", disabled=not text.strip(),
                help="Beta: a rough 1-5 score from a small local grading model. English only. It does not "
                     "reliably tell weak replies from good ones, so your own judgement comes first. About half a minute."):
        with st.spinner("Scoring the reply (about 30-40 seconds)..."):
            try:
                result = approx_score(item["message"], text, get_history_before(item["sender_id"], item["id"]))
            except Exception as e:
                result = {"error": str(e)}
        st.session_state[key] = {"text": text, **result}
    if beta and key in st.session_state:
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
    """Sends, marks it sent, keeps the training feedback if there is one, opens the next student."""
    result = send(item["sender_id"], text)
    if "error" in result:
        st.error(f"{channel(item['sender_id'])} didn't send it: {result['error'].get('message', result)}")
        return
    mark_sent(item["id"], item["sender_id"], text)
    if feedback:
        save_feedback(item["id"], json.dumps(feedback, ensure_ascii=False))
    st.session_state.pop(f"check_{item['id']}", None)
    next_student(item)
    st.toast("Reply sent", icon=":material/check_circle:")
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
    # notes first (2026-12-06): what volunteers check first
    section("Notes (only volunteers see these)")
    st.text_area("Notes", value=info["notes"], key=f"notes_{sender_id}", height=90, label_visibility="collapsed",
                 placeholder="e.g. 2nd year PhD, guide issues, prefers Hinglish", on_change=save_notes, args=(sender_id,))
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
    section("Earlier days")
    st.html(f'<div class="summary">{esc(get_running_summary(sender_id)[0] or "No earlier days yet. After their first day, a short summary of past chats appears here.")}</div>')


# ---------------- Practice ----------------
def shown(m):
    """A past message for display only (no waiting / risk highlight)."""
    return {"direction": m["direction"], "content": m["content"], "received_at": m["received_at"]}


GOLD_FILE = Path(__file__).parent / "evaluation" / "gold_set" / "v2" / "gold_set_100.json"


@st.cache_data
def training_cases():
    """The gold set: 100 student messages (ESConv or written for IIT Madras, no real students) with a checked
    example reply - used here to train volunteers, never to change the bot."""
    return json.loads(GOLD_FILE.read_text(encoding="utf-8"))


def practice():
    with st.container(key="panel_page"):
        source = st.segmented_control("Practise on", ["Training cases", "Past messages"], default="Training cases",
                                      key="practice_source", label_visibility="collapsed")
        if source == "Past messages":
            practice_past()
        else:
            practice_cases()


def practice_cases():
    """Practice on the gold set (user, 2026-12-04): write a reply, get feedback, then see the example reply."""
    section("Training cases · made-up student messages with an example reply · nothing is sent")
    cases = training_cases()
    if st.session_state.get("case_id") not in {c["id"] for c in cases}:
        st.session_state.case_id = random.choice(cases)["id"]
    case = next(c for c in cases if c["id"] == st.session_state.case_id)
    history = [{"direction": "incoming" if t["speaker"] == "student" else "outgoing", "content": t["text"]}
               for t in case["history"]]
    risky = case.get("risk", "none") not in ("none", "", None)
    st.html(chat_html([dict(m, received_at=None) for m in history[-6:]]
                      + [{"direction": "incoming", "content": case["student_message"], "status": "pending",
                          "flagged": risky, "received_at": None, "note": "the message to answer"}],
                      "Student", case["id"], short=True))
    key = f"casefb_{case['id']}"
    if key not in st.session_state:
        own = st.text_area("What would you reply?", key=f"cown_{case['id']}", height=110, label_visibility="collapsed",
                           placeholder="What would you reply? The example reply is shown after the check.")
        a, b, _ = st.columns([1.2, 1.2, 3])
        if a.button("Check my reply", type="primary", disabled=not own.strip(), width="stretch", key="case_check"):
            st.session_state[key] = check(case["student_message"], own, history[-10:], risky)
            st.rerun()
    else:
        fb = st.session_state[key]
        mine, example = st.columns(2)
        with mine:
            section("Your reply")
            st.write(fb["practice_reply"])
            show_feedback(fb)
        with example:
            section("Example reply")
            st.write(case["gold_reply"])
            st.caption("One good way to answer, checked by people - not the only right one.")
        b = st.columns([1.2, 1.2, 3])[1]
    if b.button("Next case", icon=":material/arrow_forward:", width="stretch", key="case_next"):
        st.session_state.pop(key, None)
        st.session_state.case_id = random.choice(cases)["id"]
        st.rerun()


def practice_past():
    """Practice on past real messages: the bot's draft and what was actually sent stay hidden until the check."""
    section("Past messages · nothing is sent")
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
def feedback_for(item):
    """Checklist feedback for one sent reply, saved with it (the per-reply button on My feedback)."""
    with st.spinner("Checking this reply (about 30 seconds)..."):
        try:
            fb = score_reply(item["message"], item["sent_reply"], get_history_before(item["sender_id"], item["id"]),
                             bool(item["flagged"]))
        except Exception as e:
            fb = {"error": str(e)}
    save_feedback(item["id"], json.dumps(fb, ensure_ascii=False))


def kept(draft, sent):
    """Share of the draft's words the volunteer kept, in order (0-1)."""
    a, b = draft.lower().split(), sent.lower().split()
    return SequenceMatcher(None, a, b).ratio() if a and b else 0.0


def draft_use():
    """The live measure of the bot (2026-12-06): what volunteers did with its drafts - sent as is, small edits,
    rewritten, or not used. Agent-assist tools measure their suggested replies the same way (Google Agent Assist
    "edit rate", Zendesk "acceptance rate", Front "sent with minor edits"); Koko's volunteers could send, edit or
    discard GPT-3 drafts. "Small edits" = 60% or more of the draft kept (agent-assist practice counts edits under
    about 40% as accepted). No gold reply needed, and nothing leaves the laptop."""
    rows = load_draft_use()
    if not rows:
        return
    sent = [r for r in rows if r["status"] == "sent" and r["sent"]]
    share = [kept(r["draft"], r["sent"]) for r in sent]
    as_is = sum(r["draft"].split() == r["sent"].split() for r in sent)
    small = sum(s >= 0.6 for s in share) - as_is
    with st.container(key="panel_drafts"):
        st.html(f'<div class="sec">How the bot\'s drafts were used</div><div class="summary">The last {len(rows)} '
                'messages with a draft. The live measure of the bot: if volunteers send drafts as they are or with '
                'small changes, the drafts are good.</div>')
        a, b, c, d = st.columns(4)
        a.metric("Sent as is", as_is)
        b.metric("Small edits", small, help="Most of the draft kept (60% or more of its words, in order).")
        c.metric("Rewritten", len(sent) - as_is - small, help="Less than 60% of the draft kept.")
        d.metric("Not sent", len(rows) - len(sent), help="Closed with Done, without a reply.")
        if share:
            st.caption(f"On average volunteers kept {sum(share) / len(share):.0%} of the draft in the replies they sent. "
                       "Some messages are closed with Done because the student's next message got the reply.")


def my_feedback():
    # one "Get feedback" button per reply (user, 2026-12-04); was one button that scored all unscored replies
    draft_use()
    with st.container(key="panel_page"):
        st.html('<div class="sec">My feedback</div><div class="summary">Your sent replies, checked against MITR\'s '
                'reply guidelines. A second opinion from the AI, not a grade. Press "Get feedback" on a reply to '
                'check it (about 30 seconds).</div>')
        sent = load_sent(limit=20)
        scored = [f for f in (json.loads(s["feedback"]) for s in sent if s["feedback"]) if "answers" in f]
        if scored:
            missed = Counter(k for f in scored for k, v in f["answers"].items() if v == 0)
            a, b = st.columns(2)
            # was "Checks met: N%" - about 80% for almost any reply, since the checks are lenient (user, 2026-12-04)
            fixes = sum(any(v == 0 and k in MUST for k, v in f["answers"].items()) for f in scored)
            a.metric(f"Replies with an important fix (last {len(scored)})", f"{fixes} of {len(scored)}")
            b.metric("Most often missed", LABELS.get(missed.most_common(1)[0][0], "-") if missed else "Nothing")
        if not sent:
            st.html('<div class="empty">Nothing sent yet.</div>')
    for item in sent:
        with st.container(key=f"fbcard_{item['id']}"):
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
            if fb:
                show_feedback(fb)
            elif st.button("Get feedback", key=f"getfb_{item['id']}", type="primary", icon=":material/fact_check:"):
                feedback_for(item)
                st.rerun()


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
        st.error("Important to fix: " + "; ".join(LABELS.get(k, k) for k in important), icon=":material/error:")
    for note in fb.get("notes", []):
        st.warning(note)
    # the tip comes first and the checks are called basic: the yes/no checks are lenient (they passed "yo wassup"
    # to a "hi" 6 of 6, user 2026-12-04; caught 21 of 36 real fails in the rubric test), the tip is the useful part
    # (eval/rubric_sample20_my_verdicts.md)
    if fb.get("tip"):
        st.warning(f"To improve: {fb['tip']}", icon=":material/lightbulb:")
    if fb.get("good"):
        st.success(f"Good: {fb['good']}")
    # no progress bar: a full bar for a weak reply looked like a good grade (the checks are lenient)
    st.caption(f"Basic checks: {len(passed)} of {n} met" + (f", {len(partly)} partly" if partly else "")
               + ". These are minimum standards (nothing wrong or harmful), not a grade: read the suggestion above.")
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
st.html('<div class="foot"><b>MITR</b> Volunteer Desk · the bot only drafts, you decide what the student gets · '
        'thank you for listening</div>')
