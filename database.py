"""
database.py - SQLite database setup and all query functions for NoteFlow Lite
"""

import sqlite3
import os
from datetime import datetime

DB_PATH = "noteflow.db"


def get_connection():
    """Create and return a database connection."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Enables dict-like row access
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Initialize the database and create all tables if they don't exist."""
    conn = get_connection()
    cur = conn.cursor()

    # Users table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    # Categories table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)

    # Notes table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            content TEXT,
            category TEXT DEFAULT 'Personal',
            is_pinned INTEGER DEFAULT 0,
            is_checklist INTEGER DEFAULT 0,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)

    # Checklist items table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS checklist_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            note_id INTEGER NOT NULL,
            text TEXT NOT NULL,
            is_completed INTEGER DEFAULT 0,
            FOREIGN KEY (note_id) REFERENCES notes(id) ON DELETE CASCADE
        )
    """)

    conn.commit()
    conn.close()


def seed_sample_data(user_id: int):
    """Insert sample notes and categories for a new user."""
    conn = get_connection()
    cur = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Default categories
    default_cats = ["Work", "Study", "Personal"]
    for cat in default_cats:
        cur.execute(
            "INSERT OR IGNORE INTO categories (user_id, name) VALUES (?, ?)",
            (user_id, cat)
        )

    # Sample regular note
    cur.execute("""
        INSERT INTO notes (user_id, title, content, category, is_pinned, is_checklist, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (user_id, "Welcome to NoteFlow Lite! 🎉",
          "This is your first note. You can create, edit, pin, and organize your notes by category. "
          "Try creating a checklist note too!",
          "Personal", 1, 0, now, now))

    sample_note_id = cur.lastrowid

    # Sample checklist note
    cur.execute("""
        INSERT INTO notes (user_id, title, content, category, is_pinned, is_checklist, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (user_id, "Getting Started Checklist", "", "Work", 0, 1, now, now))

    checklist_note_id = cur.lastrowid

    # Checklist items
    items = [
        ("Explore the sidebar navigation", 1),
        ("Create your first note", 0),
        ("Add a custom category", 0),
        ("Try the search feature", 0),
        ("Pin an important note", 0),
    ]
    for text, done in items:
        cur.execute(
            "INSERT INTO checklist_items (note_id, text, is_completed) VALUES (?, ?, ?)",
            (checklist_note_id, text, done)
        )

    # Sample study note
    cur.execute("""
        INSERT INTO notes (user_id, title, content, category, is_pinned, is_checklist, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (user_id, "Study Notes - Python Tips",
          "Key Python concepts to remember:\n\n"
          "• List comprehensions are faster than for-loops\n"
          "• Use f-strings for string formatting\n"
          "• Context managers (with) for resource handling\n"
          "• Generators save memory for large datasets",
          "Study", 0, 0, now, now))

    conn.commit()
    conn.close()


# ---------- User Queries ----------

def user_exists(username: str) -> bool:
    """Check if a username already exists."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id FROM users WHERE username = ?", (username,))
    result = cur.fetchone()
    conn.close()
    return result is not None


def create_user(username: str, hashed_password: str) -> int:
    """Create a new user and return their ID."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO users (username, password) VALUES (?, ?)",
        (username, hashed_password)
    )
    user_id = cur.lastrowid
    conn.commit()
    conn.close()
    return user_id


def get_user(username: str):
    """Fetch user record by username."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE username = ?", (username,))
    user = cur.fetchone()
    conn.close()
    return user


# ---------- Category Queries ----------

def get_categories(user_id: int) -> list:
    """Get all categories for a user."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT name FROM categories WHERE user_id = ? ORDER BY name", (user_id,))
    cats = [row["name"] for row in cur.fetchall()]
    conn.close()
    return cats


def add_category(user_id: int, name: str) -> bool:
    """Add a new category for a user. Returns False if duplicate."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT id FROM categories WHERE user_id = ? AND name = ?", (user_id, name)
    )
    if cur.fetchone():
        conn.close()
        return False
    cur.execute(
        "INSERT INTO categories (user_id, name) VALUES (?, ?)", (user_id, name)
    )
    conn.commit()
    conn.close()
    return True


def delete_category(user_id: int, name: str):
    """Delete a category for a user."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "DELETE FROM categories WHERE user_id = ? AND name = ?", (user_id, name)
    )
    conn.commit()
    conn.close()


# ---------- Note Queries ----------

def get_notes(user_id: int, search: str = "", category: str = "All", pinned_only: bool = False) -> list:
    """Fetch all notes for a user with optional search, category, and pin filters."""
    conn = get_connection()
    cur = conn.cursor()

    query = """
        SELECT * FROM notes
        WHERE user_id = ?
    """
    params = [user_id]

    if search:
        query += " AND (title LIKE ? OR content LIKE ?)"
        params += [f"%{search}%", f"%{search}%"]

    if category != "All":
        query += " AND category = ?"
        params.append(category)

    if pinned_only:
        query += " AND is_pinned = 1"

    # Pinned notes first, then by updated_at descending
    query += " ORDER BY is_pinned DESC, updated_at DESC"

    cur.execute(query, params)
    notes = [dict(row) for row in cur.fetchall()]
    conn.close()
    return notes


def get_note_by_id(note_id: int) -> dict:
    """Fetch a single note by ID."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM notes WHERE id = ?", (note_id,))
    note = cur.fetchone()
    conn.close()
    return dict(note) if note else None


def create_note(user_id: int, title: str, content: str, category: str,
                is_pinned: bool, is_checklist: bool) -> int:
    """Create a new note and return its ID."""
    conn = get_connection()
    cur = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cur.execute("""
        INSERT INTO notes (user_id, title, content, category, is_pinned, is_checklist, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (user_id, title, content, category, int(is_pinned), int(is_checklist), now, now))
    note_id = cur.lastrowid
    conn.commit()
    conn.close()
    return note_id


def update_note(note_id: int, title: str, content: str, category: str,
                is_pinned: bool, is_checklist: bool):
    """Update an existing note's fields."""
    conn = get_connection()
    cur = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cur.execute("""
        UPDATE notes
        SET title=?, content=?, category=?, is_pinned=?, is_checklist=?, updated_at=?
        WHERE id=?
    """, (title, content, category, int(is_pinned), int(is_checklist), now, note_id))
    conn.commit()
    conn.close()


def delete_note(note_id: int):
    """Delete a note (cascades to checklist_items)."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM notes WHERE id = ?", (note_id,))
    conn.commit()
    conn.close()


def toggle_pin(note_id: int):
    """Toggle the pinned state of a note."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE notes SET is_pinned = 1 - is_pinned WHERE id = ?", (note_id,))
    conn.commit()
    conn.close()


# ---------- Checklist Queries ----------

def get_checklist_items(note_id: int) -> list:
    """Fetch all checklist items for a note."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM checklist_items WHERE note_id = ? ORDER BY id", (note_id,))
    items = [dict(row) for row in cur.fetchall()]
    conn.close()
    return items


def add_checklist_item(note_id: int, text: str) -> int:
    """Add a new checklist item to a note."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO checklist_items (note_id, text, is_completed) VALUES (?, ?, 0)",
        (note_id, text)
    )
    item_id = cur.lastrowid
    conn.commit()
    conn.close()
    # Update note's updated_at
    _touch_note(note_id)
    return item_id


def toggle_checklist_item(item_id: int, note_id: int):
    """Toggle completion state of a checklist item."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "UPDATE checklist_items SET is_completed = 1 - is_completed WHERE id = ?",
        (item_id,)
    )
    conn.commit()
    conn.close()
    _touch_note(note_id)


def delete_checklist_item(item_id: int, note_id: int):
    """Delete a checklist item."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM checklist_items WHERE id = ?", (item_id,))
    conn.commit()
    conn.close()
    _touch_note(note_id)


def replace_checklist_items(note_id: int, items: list):
    """Replace all checklist items for a note with a new list."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM checklist_items WHERE note_id = ?", (note_id,))
    for item in items:
        cur.execute(
            "INSERT INTO checklist_items (note_id, text, is_completed) VALUES (?, ?, ?)",
            (note_id, item["text"], int(item["is_completed"]))
        )
    conn.commit()
    conn.close()
    _touch_note(note_id)


def _touch_note(note_id: int):
    """Update the updated_at timestamp of a note."""
    conn = get_connection()
    cur = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cur.execute("UPDATE notes SET updated_at = ? WHERE id = ?", (now, note_id))
    conn.commit()
    conn.close()
