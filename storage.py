import sqlite3
import hashlib
from datetime import datetime, timedelta, timezone
from pathlib import Path

IST = timezone(timedelta(hours=5, minutes=30))

DB_FILE = Path("data/conversations.db")


def get_connection():
    """Every call opens and closes its own connection - simplest way to avoid
    sqlite3's not-thread-safe-by-default connections causing issues between
    FastAPI's background tasks and Streamlit's separate process."""
    DB_FILE.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_FILE)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_key TEXT NOT NULL,
            sender_id TEXT,
            direction TEXT NOT NULL,
            content TEXT NOT NULL,
            draft_reply TEXT,
            flagged INTEGER,
            status TEXT,
            message_id TEXT,
            created_at TEXT NOT NULL,
            content_flag TEXT
        )
    """)
    # sent_reply: what the volunteer actually sent (draft_reply stays the AI draft)
    # feedback: rubric scores for the sent reply, as JSON (feedback.py)
    # knowledge: what RAG gave the draft (card, CBT, campus...), shown on the dashboard (8 Dec 2026)
    for column in ("content_flag", "topic", "technique", "move", "sent_reply", "feedback", "knowledge"):
        try:
            conn.execute(f"ALTER TABLE messages ADD COLUMN {column} TEXT")
            conn.commit()
        except sqlite3.OperationalError:
            pass  # column already exists - fine, this is just for tables created before this field existed
    # one summary per student of their last few chatting days (see generate.py),
    # rewritten every night. covered_until = created_at of the newest message in it.
    conn.execute("""
        CREATE TABLE IF NOT EXISTS running_summaries (
            student_key TEXT PRIMARY KEY,
            summary TEXT NOT NULL,
            covered_until TEXT NOT NULL
        )
    """)
    # the bot's estimate of a student's mood on a day they chatted (mood.py), for the volunteer.
    # corrected = 1 when a volunteer changed it on the dashboard - then it is not estimated again.
    conn.execute("""
        CREATE TABLE IF NOT EXISTS moods (
            student_key TEXT NOT NULL,
            day TEXT NOT NULL,
            mood TEXT NOT NULL,
            reason TEXT,
            corrected INTEGER DEFAULT 0,
            updated_at TEXT NOT NULL,
            PRIMARY KEY (student_key, day)
        )
    """)
    # a small profile per student, for the volunteer only (not given to the bot): the name the student
    # set in Telegram / WhatsApp, and notes a volunteer writes (2026-11-19)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS students (
            student_key TEXT PRIMARY KEY,
            sender_id TEXT NOT NULL,
            name TEXT,
            notes TEXT,
            updated_at TEXT NOT NULL
        )
    """)
    return conn


def hash_sender(sender_id):
    """Turns the raw WhatsApp number into a stable, one-way key. Used for
    grouping a student's conversation history and for anything displayed -
    the raw number is kept separately, only where actually needed to send."""
    return hashlib.md5(sender_id.encode("utf-8")).hexdigest()


# One incoming message = one row, written in 3 steps:
#   save_incoming       -> as soon as it arrives, status 'drafting'
#   save_classification -> once escalation check is done (flag shows early)
#   save_draft          -> once the draft is ready, status 'pending'
# Then the volunteer sends it ('sent') or ignores it ('ignored').

def save_incoming(sender_id, message_text, message_id=None, received_at=None):
    """Saves the message right away (no draft yet) and returns the row id,
    so the later steps can update this same row."""
    conn = get_connection()
    cursor = conn.execute(
        "INSERT INTO messages (student_key, sender_id, direction, content, status, message_id, created_at) "
        "VALUES (?, ?, 'incoming', ?, 'drafting', ?, ?)",
        (
            hash_sender(sender_id),
            sender_id,
            message_text,
            message_id,
            received_at or datetime.now(timezone.utc).isoformat(),
        ),
    )
    row_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return row_id


def message_seen(message_id):
    """True if this WhatsApp message id is already saved. Meta sometimes delivers
    the same message twice, which would show the student twice and draft twice."""
    conn = get_connection()
    row = conn.execute("SELECT 1 FROM messages WHERE message_id=? LIMIT 1", (message_id,)).fetchone()
    conn.close()
    return row is not None


def save_classification(row_id, flagged, content_flag="none", topic="none"):
    conn = get_connection()
    conn.execute(
        "UPDATE messages SET flagged=?, content_flag=?, topic=? WHERE id=?",
        (int(flagged), content_flag, topic, row_id),
    )
    conn.commit()
    conn.close()


def save_draft(row_id, draft, technique=None, move=None, knowledge=None):
    """Only moves 'drafting' -> 'pending'. If the volunteer already ignored
    this message while it was drafting, it stays ignored. technique = the
    technique file the draft was given (so it isn't offered again the same day).
    move = what the draft was asked to do (reflect, suggest, ...), so the
    classifier can see the last few strategies and vary them."""
    conn = get_connection()
    conn.execute(
        "UPDATE messages SET draft_reply=?, technique=?, move=?, knowledge=?, "
        "status = CASE WHEN status='drafting' THEN 'pending' ELSE status END "
        "WHERE id=?",
        (draft, technique, move, knowledge, row_id),
    )
    conn.commit()
    conn.close()


def save_draft_failed(row_id):
    """No draft text is saved, so an error message can never be sent to a
    student by accident - the volunteer writes the reply themselves."""
    conn = get_connection()
    conn.execute(
        "UPDATE messages SET status = CASE WHEN status='drafting' THEN 'failed' ELSE status END WHERE id=?",
        (row_id,),
    )
    conn.commit()
    conn.close()


def has_unanswered_flag(sender_id):
    """True if any message from this student since the last sent reply was
    flagged for escalation - so a later 'nvm' message can't hide an earlier
    crisis message from the draft."""
    key = hash_sender(sender_id)
    conn = get_connection()
    row = conn.execute(
        "SELECT 1 FROM messages WHERE student_key=? AND direction='incoming' AND flagged=1 "
        "AND id > COALESCE((SELECT MAX(id) FROM messages WHERE student_key=? AND direction='outgoing'), 0) "
        "LIMIT 1",
        (key, key),
    ).fetchone()
    conn.close()
    return row is not None


def load_pending():
    """All incoming messages still awaiting a volunteer's decision, including
    ones whose draft is still being made."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT id, sender_id, content, draft_reply, flagged, created_at, content_flag, status, topic, knowledge "
        "FROM messages WHERE direction='incoming' AND status IN ('drafting', 'pending', 'failed') ORDER BY created_at"
    ).fetchall()
    conn.close()
    return [
        {
            "id": r[0],
            "sender_id": r[1],
            "message": r[2],
            "draft_reply": r[3],
            "flagged": None if r[4] is None else bool(r[4]),  # None = not classified yet
            "received_at": r[5],
            "content_flag": r[6] or "none",
            "status": r[7],
            "topic": r[8] or "none",
            "knowledge": r[9],
        }
        for r in rows
    ]


def mark_sent(row_id, sender_id, final_text):
    """Records what was actually sent next to the AI draft (both are kept, so
    draft vs sent can be compared), and adds it to the conversation history as
    an outgoing message."""
    conn = get_connection()
    conn.execute(
        "UPDATE messages SET status='sent', sent_reply=? WHERE id=?",
        (final_text, row_id),
    )
    conn.execute(
        "INSERT INTO messages (student_key, sender_id, direction, content, created_at) "
        "VALUES (?, ?, 'outgoing', ?, ?)",
        (hash_sender(sender_id), sender_id, final_text, datetime.now(timezone.utc).isoformat()),
    )
    conn.commit()
    conn.close()


def save_feedback(row_id, feedback_json):
    conn = get_connection()
    conn.execute("UPDATE messages SET feedback=? WHERE id=?", (feedback_json, row_id))
    conn.commit()
    conn.close()


def load_sent(limit=20, unscored_only=False):
    """Most recent sent replies, newest first: the student's message, the AI
    draft, what was sent, and the feedback JSON (None until scored)."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT id, sender_id, content, draft_reply, sent_reply, feedback, flagged, created_at FROM messages "
        "WHERE direction='incoming' AND status='sent' AND sent_reply IS NOT NULL "
        + ("AND feedback IS NULL " if unscored_only else "") + "ORDER BY id DESC LIMIT ?",
        (limit,),
    ).fetchall()
    conn.close()
    keys = ["id", "sender_id", "message", "draft_reply", "sent_reply", "feedback", "flagged", "received_at"]
    return [dict(zip(keys, r)) for r in rows]


def load_draft_use(limit=200):
    """The live measure of the drafts (2026-12-06): for the most recent messages that had a draft and were
    answered or closed, the draft, what the volunteer sent (None if closed without sending) and the status.
    Same idea as the "edit rate" of agent-assist tools (Google Agent Assist, Zendesk, Front) and Koko's
    send / edit / discard of GPT-3 drafts."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT draft_reply, sent_reply, status FROM messages WHERE direction='incoming' AND draft_reply IS NOT NULL "
        "AND status IN ('sent', 'ignored') ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    conn.close()
    return [{"draft": r[0], "sent": r[1], "status": r[2]} for r in rows]


def get_history_before(sender_id, row_id, limit=10):
    """The conversation as it was when message row_id arrived (oldest first)."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT direction, content FROM messages WHERE student_key=? AND id < ? ORDER BY id DESC LIMIT ?",
        (hash_sender(sender_id), row_id, limit),
    ).fetchall()
    conn.close()
    return [{"direction": r[0], "content": r[1]} for r in reversed(rows)]


def mark_ignored(row_id):
    conn = get_connection()
    conn.execute("UPDATE messages SET status='ignored' WHERE id=?", (row_id,))
    conn.commit()
    conn.close()


def get_conversation(sender_id, limit=15, exclude_id=None):
    """Most recent `limit` messages for one student, in chronological order -
    both what they said and what was actually sent to them. exclude_id leaves
    out the message currently being drafted, since it's already saved now and
    would otherwise show up twice in the prompt. Messages that came AFTER it are left out too: a student
    who sends two quick messages has both saved before the first is drafted (2026-11-20 test: the first
    message's draft saw the second as earlier chat)."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT direction, content, created_at, technique, move FROM messages WHERE student_key=? AND id < ? "
        "ORDER BY id DESC LIMIT ?",
        (hash_sender(sender_id), exclude_id if exclude_id is not None else 2 ** 62, limit),
    ).fetchall()
    conn.close()
    rows.reverse()  # DESC got us the most recent ones; flip back to chronological order
    return [{"direction": r[0], "content": r[1], "created_at": r[2], "technique": r[3], "move": r[4]} for r in rows]


def today_start():
    """Midnight today in India time, as a UTC timestamp string like the ones stored."""
    midnight = datetime.now(IST).replace(hour=0, minute=0, second=0, microsecond=0)
    return midnight.astimezone(timezone.utc).isoformat()


def get_today_conversation(sender_id, limit=10, exclude_id=None):
    """Today's last `limit` messages for one student (fewer if there aren't that many)."""
    return [m for m in get_conversation(sender_id, limit=limit, exclude_id=exclude_id)
            if m["created_at"] >= today_start()]


def ist_day(created_at):
    return datetime.fromisoformat(created_at).astimezone(IST).date()


def get_last_chatting_days(sender_id, days=5, max_messages=80):
    """Messages from the student's last `days` chatting days before today (the
    dates they actually messaged, which can be spread over weeks), oldest first.
    At most `max_messages`, keeping the newest, so the summary prompt stays small."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT direction, content, created_at FROM messages WHERE student_key=? AND created_at < ? "
        "ORDER BY created_at DESC LIMIT 1000",
        (hash_sender(sender_id), today_start()),
    ).fetchall()
    conn.close()
    picked, dates = [], []
    for direction, content, created_at in rows:  # newest first
        day = ist_day(created_at)
        if day not in dates:
            if len(dates) == days:
                break
            dates.append(day)
        picked.append({"direction": direction, "content": content, "created_at": created_at})
    picked = picked[:max_messages]
    picked.reverse()
    return picked


def students_who_chatted_on(day):
    """sender_ids of everyone who sent or got a message on that date (India time)."""
    start = datetime(day.year, day.month, day.day, tzinfo=IST)
    end = start + timedelta(days=1)
    conn = get_connection()
    rows = conn.execute(
        "SELECT DISTINCT sender_id FROM messages WHERE created_at >= ? AND created_at < ?",
        (start.astimezone(timezone.utc).isoformat(), end.astimezone(timezone.utc).isoformat()),
    ).fetchall()
    conn.close()
    return [r[0] for r in rows if r[0]]


def get_running_summary(sender_id):
    """(summary, covered_until) or (None, "") if the student has no summary yet."""
    conn = get_connection()
    row = conn.execute("SELECT summary, covered_until FROM running_summaries WHERE student_key=?",
                       (hash_sender(sender_id),)).fetchone()
    conn.close()
    return (row[0], row[1]) if row else (None, "")


def save_running_summary(sender_id, summary, covered_until):
    conn = get_connection()
    conn.execute("INSERT OR REPLACE INTO running_summaries (student_key, summary, covered_until) VALUES (?, ?, ?)",
                 (hash_sender(sender_id), summary, covered_until))
    conn.commit()
    conn.close()


# --- mood per day (mood.py) ---
def get_day_messages(sender_id, day):
    """The student's own messages on that date (India time), oldest first."""
    start = datetime(day.year, day.month, day.day, tzinfo=IST)
    end = start + timedelta(days=1)
    conn = get_connection()
    rows = conn.execute(
        "SELECT content FROM messages WHERE student_key=? AND direction='incoming' AND created_at >= ? "
        "AND created_at < ? ORDER BY id",
        (hash_sender(sender_id), start.astimezone(timezone.utc).isoformat(), end.astimezone(timezone.utc).isoformat()),
    ).fetchall()
    conn.close()
    return [r[0] for r in rows]


def save_mood(sender_id, day, mood, reason, corrected=False):
    """One mood per student per day. An estimate never replaces a volunteer's correction."""
    conn = get_connection()
    key = hash_sender(sender_id)
    row = conn.execute("SELECT corrected FROM moods WHERE student_key=? AND day=?", (key, day.isoformat())).fetchone()
    if corrected or not (row and row[0]):
        conn.execute("INSERT OR REPLACE INTO moods (student_key, day, mood, reason, corrected, updated_at) "
                     "VALUES (?, ?, ?, ?, ?, ?)",
                     (key, day.isoformat(), mood, reason, int(corrected), datetime.now(timezone.utc).isoformat()))
        conn.commit()
    conn.close()


def get_moods(sender_id, days=7):
    """The student's last `days` recorded moods, oldest first: [{"day", "mood", "reason", "corrected"}]."""
    conn = get_connection()
    rows = conn.execute("SELECT day, mood, reason, corrected FROM moods WHERE student_key=? ORDER BY day DESC LIMIT ?",
                        (hash_sender(sender_id), days)).fetchall()
    conn.close()
    return [{"day": r[0], "mood": r[1], "reason": r[2] or "", "corrected": bool(r[3])} for r in reversed(rows)]


# --- student profile and the dashboard's student list (2026-11-19) ---
def save_student_name(sender_id, name):
    """The name the student set in Telegram / WhatsApp, kept up to date (notes are left alone)."""
    if not name:
        return
    conn = get_connection()
    conn.execute("INSERT INTO students (student_key, sender_id, name, updated_at) VALUES (?, ?, ?, ?) "
                 "ON CONFLICT(student_key) DO UPDATE SET name=excluded.name, updated_at=excluded.updated_at",
                 (hash_sender(sender_id), sender_id, name.strip()[:60], datetime.now(timezone.utc).isoformat()))
    conn.commit()
    conn.close()


def save_student_notes(sender_id, notes):
    conn = get_connection()
    conn.execute("INSERT INTO students (student_key, sender_id, notes, updated_at) VALUES (?, ?, ?, ?) "
                 "ON CONFLICT(student_key) DO UPDATE SET notes=excluded.notes, updated_at=excluded.updated_at",
                 (hash_sender(sender_id), sender_id, notes, datetime.now(timezone.utc).isoformat()))
    conn.commit()
    conn.close()


def get_student(sender_id):
    conn = get_connection()
    row = conn.execute("SELECT name, notes FROM students WHERE student_key=?", (hash_sender(sender_id),)).fetchone()
    conn.close()
    return {"name": row[0] if row else None, "notes": (row[1] or "") if row else ""}


def list_students(limit=100):
    """Every student who wrote, newest activity first: waiting = messages still needing a reply
    (drafting / pending / failed), risk = one of those is flagged."""
    conn = get_connection()
    rows = conn.execute("""
        SELECT m.sender_id, MAX(m.created_at),
               SUM(m.direction='incoming' AND m.status IN ('drafting','pending','failed')),
               MAX(CASE WHEN m.direction='incoming' AND m.status IN ('drafting','pending','failed') AND m.flagged=1
                        THEN 1 ELSE 0 END),
               s.name
        FROM messages m LEFT JOIN students s ON s.student_key = m.student_key
        WHERE m.sender_id IS NOT NULL
        GROUP BY m.student_key ORDER BY MAX(m.created_at) DESC LIMIT ?""", (limit,)).fetchall()
    conn.close()
    return [{"sender_id": r[0], "last": r[1], "waiting": r[2] or 0, "risk": bool(r[3]), "name": r[4]} for r in rows]


def get_thread(sender_id, limit=40):
    """The student's last `limit` messages, oldest first, with everything the dashboard shows."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT id, direction, content, status, draft_reply, flagged, content_flag, topic, created_at, sent_reply, "
        "knowledge FROM messages WHERE student_key=? ORDER BY id DESC LIMIT ?", (hash_sender(sender_id), limit)).fetchall()
    conn.close()
    # knowledge added 13 Dec: without it the dashboard's "Knowledge used" line never showed (the value was saved)
    keys = ["id", "direction", "content", "status", "draft_reply", "flagged", "content_flag", "topic", "received_at",
            "sent_reply", "knowledge"]
    out = [dict(zip(keys, r)) for r in reversed(rows)]
    for m in out:
        m["message"], m["sender_id"] = m["content"], sender_id
        m["flagged"] = None if m["flagged"] is None else bool(int(m["flagged"]))
        m["content_flag"], m["topic"] = m["content_flag"] or "none", m["topic"] or "none"
    return out


def save_outgoing(sender_id, text):
    """A message the volunteer sends without a waiting message to answer (e.g. a check-in)."""
    conn = get_connection()
    conn.execute("INSERT INTO messages (student_key, sender_id, direction, content, created_at) "
                 "VALUES (?, ?, 'outgoing', ?, ?)",
                 (hash_sender(sender_id), sender_id, text, datetime.now(timezone.utc).isoformat()))
    conn.commit()
    conn.close()


def get_chatting_days(sender_id):
    """The dates (India time) the student wrote on, oldest first - for the bot's records lookup (2026-12-07)."""
    conn = get_connection()
    rows = conn.execute("SELECT created_at FROM messages WHERE student_key=? AND direction='incoming'",
                        (hash_sender(sender_id),)).fetchall()
    conn.close()
    return sorted({ist_day(r[0]) for r in rows if r[0]})


def student_stats(sender_id):
    """For the chat header: (messages in all, days the student wrote, last day they wrote) - 2026-12-06."""
    conn = get_connection()
    rows = conn.execute("SELECT direction, created_at FROM messages WHERE student_key=?",
                        (hash_sender(sender_id),)).fetchall()
    conn.close()
    days = sorted({ist_day(r[1]) for r in rows if r[0] == "incoming" and r[1]})
    return len(rows), len(days), (days[-1] if days else None)
