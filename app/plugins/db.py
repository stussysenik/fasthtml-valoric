"""
Database plugin — SQLite persistence via Python's built-in sqlite3.

Stories survive restarts. Users own stories.
No external dependencies.
"""

import sqlite3, os
from datetime import datetime

_db = None
_db_path = "data/storyframes.db"

def get_db(db_path=None):
    """Get or create the database connection."""
    global _db, _db_path
    if db_path is None:
        db_path = _db_path
    if _db is None:
        if db_path != ":memory:":
            os.makedirs(os.path.dirname(db_path), exist_ok=True)
        _db = sqlite3.connect(db_path, check_same_thread=False)
        _db.row_factory = sqlite3.Row
        _db.execute("PRAGMA journal_mode=WAL")
        _db.execute("PRAGMA foreign_keys=ON")
    return _db

def init_db(db_path=None):
    """Create tables if they don't exist."""
    db = get_db(db_path)
    db.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            plan TEXT DEFAULT 'free',
            created TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS stories (
            id TEXT PRIMARY KEY,
            user_id TEXT,
            title TEXT NOT NULL,
            author TEXT DEFAULT 'anonymous',
            created TEXT NOT NULL,
            public INTEGER DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS scenes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            story_id TEXT NOT NULL,
            idx INTEGER NOT NULL,
            algorithm TEXT NOT NULL,
            seed INTEGER NOT NULL,
            palette TEXT NOT NULL,
            caption TEXT DEFAULT '',
            FOREIGN KEY (story_id) REFERENCES stories(id)
        );
        CREATE TABLE IF NOT EXISTS blocks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            story_id TEXT NOT NULL,
            scene_idx INTEGER NOT NULL,
            idx INTEGER NOT NULL,
            type TEXT NOT NULL,
            text TEXT DEFAULT '',
            FOREIGN KEY (story_id) REFERENCES stories(id)
        );
        CREATE INDEX IF NOT EXISTS idx_scenes_story ON scenes(story_id);
        CREATE INDEX IF NOT EXISTS idx_blocks_story ON blocks(story_id);
    """)
    db.commit()
    return db

def _row_to_dict(row):
    """Convert a sqlite3.Row to a plain dict."""
    if row is None:
        return None
    return dict(row)

def get_stories():
    """Get all stories with their scenes and blocks."""
    db = init_db()
    rows = db.execute("SELECT * FROM stories ORDER BY created DESC").fetchall()
    stories = {}
    for r in rows:
        d = _row_to_dict(r)
        stories[d['id']] = {
            'id': d['id'],
            'title': d['title'],
            'author': d['author'],
            'user_id': d.get('user_id'),
            'public': bool(d.get('public', 0)),
            'scenes': get_scenes(d['id']),
        }
    return stories

def get_story(sid):
    """Get a single story by ID."""
    db = init_db()
    row = db.execute("SELECT * FROM stories WHERE id=?", (sid,)).fetchone()
    if not row:
        return None
    d = _row_to_dict(row)
    return {
        'id': d['id'],
        'title': d['title'],
        'author': d['author'],
        'user_id': d.get('user_id'),
        'public': bool(d.get('public', 0)),
        'scenes': get_scenes(sid),
    }

def get_scenes(story_id):
    """Get all scenes for a story, ordered by idx."""
    db = init_db()
    scenes = []
    scene_rows = db.execute(
        "SELECT * FROM scenes WHERE story_id=? ORDER BY idx", (story_id,)
    ).fetchall()
    for s in scene_rows:
        sdict = _row_to_dict(s)
        blocks = []
        block_rows = db.execute(
            "SELECT * FROM blocks WHERE story_id=? AND scene_idx=? ORDER BY idx",
            (story_id, sdict['idx'])
        ).fetchall()
        for b in block_rows:
            bdict = _row_to_dict(b)
            blocks.append({'type': bdict['type'], 'text': bdict['text']})
        scenes.append({
            'algorithm': sdict['algorithm'],
            'seed': sdict['seed'],
            'palette': sdict['palette'],
            'caption': sdict.get('caption', ''),
            'blocks': blocks,
        })
    return scenes

def create_story(sid, title, author="anonymous", user_id=None):
    """Create a new story."""
    db = init_db()
    db.execute(
        "INSERT INTO stories (id, user_id, title, author, created, public) VALUES (?,?,?,?,?,?)",
        (sid, user_id, title, author, datetime.now().isoformat(), 0)
    )
    db.commit()

def add_scene(story_id, scene):
    """Add a scene to a story."""
    db = init_db()
    idx = db.execute(
        "SELECT COUNT(*) FROM scenes WHERE story_id=?", (story_id,)
    ).fetchone()[0]
    db.execute(
        "INSERT INTO scenes (story_id, idx, algorithm, seed, palette, caption) VALUES (?,?,?,?,?,?)",
        (story_id, idx, scene['algorithm'], scene['seed'], scene['palette'], scene.get('caption', ''))
    )
    for i, block in enumerate(scene.get('blocks', [])):
        db.execute(
            "INSERT INTO blocks (story_id, scene_idx, idx, type, text) VALUES (?,?,?,?,?)",
            (story_id, idx, i, block['type'], block['text'])
        )
    db.commit()

def set_public(sid, flag):
    """Toggle a story's public visibility."""
    db = init_db()
    db.execute("UPDATE stories SET public=? WHERE id=?", (1 if flag else 0, sid))
    db.commit()

def delete_story(sid):
    """Delete a story and all its scenes/blocks."""
    db = init_db()
    db.execute("DELETE FROM blocks WHERE story_id=?", (sid,))
    db.execute("DELETE FROM scenes WHERE story_id=?", (sid,))
    db.execute("DELETE FROM stories WHERE id=?", (sid,))
    db.commit()

def story_count(user_id):
    """Count stories for a user."""
    db = init_db()
    row = db.execute("SELECT COUNT(*) FROM stories WHERE user_id=?", (user_id,)).fetchone()
    return row[0] if row else 0
