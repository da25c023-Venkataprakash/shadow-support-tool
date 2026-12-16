"""
Everything that is saved: messages, drafts, summaries, moods and student notes.

It is one SQLite file on this laptop (data/conversations.db).
"""
import sqlite3
import hashlib
from datetime import datetime, timedelta, timezone
from pathlib import Path

# India time
IST = timezone(timedelta(hours=5, minutes=30))

DB_FILE = Path("data/conversations.db")


def get_connection():
    """
    Opens the database and creates any missing tables.

    Every function opens and closes its own connection, so the server and the
    dashboard can use the file at the same time.
    """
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
    # columns added later: sent_reply is what the volunteer sent, knowledge is what the draft was given
    for column in ("content_flag", "topic", "technique", "move", "sent_reply", "feedback", "knowledge"):
        try:
            conn.execute(f"ALTER TABLE messages ADD COLUMN {column} TEXT")
            conn.commit()
        except sqlite3.OperationalError:
            pass  # the column already exists
    # one summary per student. covered_until is the time of the newest message in it.
    conn.execute("""
        CREATE TABLE IF NOT EXISTS running_summaries (
            student_key TEXT PRIMARY KEY,
            summary TEXT NOT NULL,
            covered_until TEXT NOT NULL
        )
    """)
    # one mood per student per day. corrected is 1 when a volunteer changed it.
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
    # the student's name and the volunteer's notes. The bot doesn't see these.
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
    """Turns a phone number or chat id into a key, used to group a student's messages."""
    return hashlib.md5(sender_id.encode("utf-8")).hexdigest()


# One incoming message is one row, filled in step by step:
#   save_incoming: when it arrives (status 'drafting')
#   save_classification: when the classifier is done
#   save_draft: when the draft is ready (status 'pending')
# Then the volunteer sends it ('sent') or ignores it ('ignored').
def save_incoming(sender_id, message_text, message_id=None, received_at=None):
    """Saves a new message without a draft and returns its row id."""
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
    """True if this message is already saved, because the app can deliver it twice."""
    conn = get_connection()
    row = conn.execute("SELECT 1 FROM messages WHERE message_id=? LIMIT 1", (message_id,)).fetchone()
    conn.close()
    return row is not None


def save_classification(row_id, flagged, content_flag="none", topic="none"):
    """Saves the classifier's results for a message."""
    conn = get_connection()
    conn.execute(
        "UPDATE messages SET flagged=?, content_flag=?, topic=? WHERE id=?",
        (int(flagged), content_flag, topic, row_id),
    )
    conn.commit()
    conn.close()


def save_draft(row_id, draft, technique=None, move=None, knowledge=None):
    """Saves the draft. A message the volunteer already ignored stays ignored."""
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
    """Marks the draft as failed. No text is saved, so an error can never be sent to a student."""
    conn = get_connection()
    conn.execute(
        "UPDATE messages SET status = CASE WHEN status='drafting' THEN 'failed' ELSE status END WHERE id=?",
        (row_id,),
    )
    conn.commit()
    conn.close()


def has_unanswered_flag(sender_id):
    """
    True if any message since the last sent reply was flagged as a risk.

    So a later "never mind" can't hide an earlier crisis message.
    """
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
    """Returns all messages still waiting for the volunteer."""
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
            "flagged": None if r[4] is None else bool(r[4]),  # None means not classified yet
            "received_at": r[5],
            "content_flag": r[6] or "none",
            "status": r[7],
            "topic": r[8] or "none",
            "knowledge": r[9],
        }
        for r in rows
    ]


def mark_sent(row_id, sender_id, final_text):
    """Saves the reply that was sent next to the draft, and adds it to the conversation."""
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
    """Saves the feedback for a sent reply."""
    conn = get_connection()
    conn.execute("UPDATE messages SET feedback=? WHERE id=?", (feedback_json, row_id))
    conn.commit()
    conn.close()


def load_sent(limit=20, unscored_only=False):
    """Returns the most recent sent replies, newest first, with the draft and any feedback."""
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
    """Returns recent drafts with what the volunteer sent, to show how often drafts are used or edited."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT draft_reply, sent_reply, status FROM messages WHERE direction='incoming' AND draft_reply IS NOT NULL "
        "AND status IN ('sent', 'ignored') ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    conn.close()
    return [{"draft": r[0], "sent": r[1], "status": r[2]} for r in rows]


def get_history_before(sender_id, row_id, limit=10):
    """Returns the conversation as it was when a message arrived, oldest first."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT direction, content FROM messages WHERE student_key=? AND id < ? ORDER BY id DESC LIMIT ?",
        (hash_sender(sender_id), row_id, limit),
    ).fetchall()
    conn.close()
    return [{"direction": r[0], "content": r[1]} for r in reversed(rows)]


def mark_ignored(row_id):
    """Marks a message as ignored by the volunteer."""
    conn = get_connection()
    conn.execute("UPDATE messages SET status='ignored' WHERE id=?", (row_id,))
    conn.commit()
    conn.close()


def get_conversation(sender_id, limit=15, exclude_id=None):
    """
    Returns a student's last messages, oldest first: what they wrote and what was sent.

    exclude_id: the message being drafted. It and anything after it are left out.
    """
    conn = get_connection()
    rows = conn.execute(
        "SELECT direction, content, created_at, technique, move FROM messages WHERE student_key=? AND id < ? "
        "ORDER BY id DESC LIMIT ?",
        (hash_sender(sender_id), exclude_id if exclude_id is not None else 2 ** 62, limit),
    ).fetchall()
    conn.close()
    rows.reverse()  # oldest first
    return [{"direction": r[0], "content": r[1], "created_at": r[2], "technique": r[3], "move": r[4]} for r in rows]


def today_start():
    """Returns midnight today in India time, in the format the times are stored in."""
    midnight = datetime.now(IST).replace(hour=0, minute=0, second=0, microsecond=0)
    return midnight.astimezone(timezone.utc).isoformat()


def get_today_conversation(sender_id, limit=10, exclude_id=None):
    """Returns a student's messages from today, oldest first."""
    return [m for m in get_conversation(sender_id, limit=limit, exclude_id=exclude_id)
            if m["created_at"] >= today_start()]


def ist_day(created_at):
    """Returns the India date of a stored time."""
    return datetime.fromisoformat(created_at).astimezone(IST).date()


def get_last_chatting_days(sender_id, days=5, max_messages=80):
    """
    Returns the messages from the student's last few chatting days before today, oldest first.

    Chatting days are the days they wrote on, so they can be weeks apart.
    """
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
    """Returns the ids of everyone who sent or got a message on that day."""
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
    """Returns the saved summary and the time it covers, or (None, "") if there is none."""
    conn = get_connection()
    row = conn.execute("SELECT summary, covered_until FROM running_summaries WHERE student_key=?",
                       (hash_sender(sender_id),)).fetchone()
    conn.close()
    return (row[0], row[1]) if row else (None, "")


def save_running_summary(sender_id, summary, covered_until):
    """Saves the summary, replacing the old one."""
    conn = get_connection()
    conn.execute("INSERT OR REPLACE INTO running_summaries (student_key, summary, covered_until) VALUES (?, ?, ?)",
                 (hash_sender(sender_id), summary, covered_until))
    conn.commit()
    conn.close()


# Moods
def get_day_messages(sender_id, day):
    """Returns the student's own messages from one day, oldest first."""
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
    """Saves the mood of a day. An estimate never replaces a volunteer's correction."""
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
    """Returns the student's most recent saved moods, oldest first."""
    conn = get_connection()
    rows = conn.execute("SELECT day, mood, reason, corrected FROM moods WHERE student_key=? ORDER BY day DESC LIMIT ?",
                        (hash_sender(sender_id), days)).fetchall()
    conn.close()
    return [{"day": r[0], "mood": r[1], "reason": r[2] or "", "corrected": bool(r[3])} for r in reversed(rows)]


# Student profiles and the dashboard's student list
def save_student_name(sender_id, name):
    """Saves the name the student uses on Telegram or WhatsApp."""
    if not name:
        return
    conn = get_connection()
    conn.execute("INSERT INTO students (student_key, sender_id, name, updated_at) VALUES (?, ?, ?, ?) "
                 "ON CONFLICT(student_key) DO UPDATE SET name=excluded.name, updated_at=excluded.updated_at",
                 (hash_sender(sender_id), sender_id, name.strip()[:60], datetime.now(timezone.utc).isoformat()))
    conn.commit()
    conn.close()


def save_student_notes(sender_id, notes):
    """Saves the volunteer's notes about a student."""
    conn = get_connection()
    conn.execute("INSERT INTO students (student_key, sender_id, notes, updated_at) VALUES (?, ?, ?, ?) "
                 "ON CONFLICT(student_key) DO UPDATE SET notes=excluded.notes, updated_at=excluded.updated_at",
                 (hash_sender(sender_id), sender_id, notes, datetime.now(timezone.utc).isoformat()))
    conn.commit()
    conn.close()


def get_student(sender_id):
    """Returns a student's name and notes."""
    conn = get_connection()
    row = conn.execute("SELECT name, notes FROM students WHERE student_key=?", (hash_sender(sender_id),)).fetchone()
    conn.close()
    return {"name": row[0] if row else None, "notes": (row[1] or "") if row else ""}


def list_students(limit=100):
    """
    Returns every student, newest activity first.

    waiting: how many messages still need a reply
    risk: True if one of those is flagged
    """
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
    """Returns a student's last messages, oldest first, with everything the dashboard shows."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT id, direction, content, status, draft_reply, flagged, content_flag, topic, created_at, sent_reply, "
        "knowledge FROM messages WHERE student_key=? ORDER BY id DESC LIMIT ?", (hash_sender(sender_id), limit)).fetchall()
    conn.close()
    keys = ["id", "direction", "content", "status", "draft_reply", "flagged", "content_flag", "topic", "received_at",
            "sent_reply", "knowledge"]
    out = [dict(zip(keys, r)) for r in reversed(rows)]
    for m in out:
        m["message"], m["sender_id"] = m["content"], sender_id
        m["flagged"] = None if m["flagged"] is None else bool(int(m["flagged"]))
        m["content_flag"], m["topic"] = m["content_flag"] or "none", m["topic"] or "none"
    return out


def save_outgoing(sender_id, text):
    """Saves a message the volunteer sent on their own, like a check-in."""
    conn = get_connection()
    conn.execute("INSERT INTO messages (student_key, sender_id, direction, content, created_at) "
                 "VALUES (?, ?, 'outgoing', ?, ?)",
                 (hash_sender(sender_id), sender_id, text, datetime.now(timezone.utc).isoformat()))
    conn.commit()
    conn.close()


def get_chatting_days(sender_id):
    """Returns the days the student wrote on, oldest first."""
    conn = get_connection()
    rows = conn.execute("SELECT created_at FROM messages WHERE student_key=? AND direction='incoming'",
                        (hash_sender(sender_id),)).fetchall()
    conn.close()
    return sorted({ist_day(r[0]) for r in rows if r[0]})


def student_stats(sender_id):
    """Returns the number of messages, the number of chatting days and the last day they wrote."""
    conn = get_connection()
    rows = conn.execute("SELECT direction, created_at FROM messages WHERE student_key=?",
                        (hash_sender(sender_id),)).fetchall()
    conn.close()
    days = sorted({ist_day(r[1]) for r in rows if r[0] == "incoming" and r[1]})
    return len(rows), len(days), (days[-1] if days else None)
