# db.py
import sqlite3
from datetime import datetime
from analytics import compute_likes_per_hour

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_conn()
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS posts (
            id INTEGER PRIMARY KEY,
            text TEXT,
            created_at TEXT,
            posted_at TEXT,
            likes INTEGER DEFAULT 0,
            engagement INTEGER DEFAULT 0,
            views INTEGER DEFAULT 0,
            checked_at TEXT,
            likes_per_hour REAL,
            accepted INTEGER DEFAULT 0,
            notes TEXT
        )
    """)
    conn.commit()
    conn.close()
    return conn


DB_PATH = "postmind.db"


def add_candidate(text):
    conn = get_conn()
    c = conn.cursor()
    now = datetime.utcnow().isoformat()
    c.execute("INSERT INTO posts (text, created_at) VALUES (?,?)", (text, now))
    conn.commit()
    return c.lastrowid

def mark_posted(id_, posted_at=None):
    conn = get_conn()
    c = conn.cursor()
    posted_at = posted_at or datetime.utcnow().isoformat()
    c.execute("UPDATE posts SET posted_at = ? WHERE id = ?", (posted_at, id_))
    conn.commit()
    conn.close()

def update_engagement(post_id, likes=0, engagement=0, views=0):
    conn = get_conn()
    c = conn.cursor()
    
    # Fetch the posted_at time for the post
    c.execute("SELECT posted_at FROM posts WHERE id = ?", (post_id,))
    row = c.fetchone()
    if row and row['posted_at']:
        posted_at_iso = row['posted_at']
        lph = compute_likes_per_hour(likes, posted_at_iso)
    else:
        lph = None # Cannot compute if not posted or posted_at is missing

    c.execute("""
        UPDATE posts
        SET likes = ?, engagement = ?, views = ?, checked_at = ?, likes_per_hour = ?
        WHERE id = ?
    """, (likes, engagement, views, datetime.utcnow().isoformat(), lph, post_id))
    conn.commit()
    conn.close()

def get_recent_posts(limit=20, post_id=None):
    conn = get_conn()
    c = conn.cursor()
    if post_id:
        rows = c.execute("SELECT * FROM posts WHERE id = ? LIMIT 1", (post_id,)).fetchall()
    else:
        rows = c.execute("SELECT * FROM posts ORDER BY created_at DESC LIMIT ?", (limit,)).fetchall()
    conn.close()
    return rows

def get_top_by_rate(limit=10):
    conn = get_conn()
    c = conn.cursor()
    rows = c.execute("SELECT * FROM posts WHERE likes_per_hour IS NOT NULL ORDER BY likes_per_hour DESC LIMIT ?", (limit,)).fetchall()
    conn.close()
    return rows

def get_last_posted_without_engagement():
    """Return the most recent post that has been posted but has no likes/engagement/views recorded"""
    conn = get_conn()
    c = conn.cursor()
    row = c.execute("""
        SELECT * FROM posts
        WHERE posted_at IS NOT NULL AND (likes = 0 AND engagement = 0 AND views = 0)
        ORDER BY posted_at DESC
        LIMIT 1
    """).fetchone()
    conn.close()
    return row
