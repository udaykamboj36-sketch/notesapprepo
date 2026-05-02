"""
utils.py - Utility / helper functions for NoteFlow Lite
"""

from datetime import datetime


def format_datetime(dt_str: str) -> str:
    """Format a datetime string for display."""
    try:
        dt = datetime.strptime(dt_str, "%Y-%m-%d %H:%M:%S")
        return dt.strftime("%b %d, %Y  %I:%M %p")
    except Exception:
        return dt_str or "—"


def note_age_label(dt_str: str) -> str:
    """Return a human-friendly relative time label (e.g. '2h ago')."""
    try:
        dt = datetime.strptime(dt_str, "%Y-%m-%d %H:%M:%S")
        diff = datetime.now() - dt
        seconds = int(diff.total_seconds())

        if seconds < 60:
            return "just now"
        elif seconds < 3600:
            m = seconds // 60
            return f"{m}m ago"
        elif seconds < 86400:
            h = seconds // 3600
            return f"{h}h ago"
        elif seconds < 604800:
            d = seconds // 86400
            return f"{d}d ago"
        else:
            return dt.strftime("%b %d")
    except Exception:
        return ""


def truncate_text(text: str, max_len: int = 100) -> str:
    """Truncate text to max_len characters, adding ellipsis if needed."""
    if not text:
        return ""
    text = text.strip().replace("\n", " ")
    if len(text) <= max_len:
        return text
    return text[:max_len] + "…"


def category_emoji(category: str) -> str:
    """Return an emoji for a given category name."""
    mapping = {
        "Work": "💼",
        "Study": "📚",
        "Personal": "🏠",
    }
    return mapping.get(category, "🏷️")


def get_default_categories() -> list[str]:
    """Return the default categories list."""
    return ["Work", "Study", "Personal"]


def validate_note_title(title: str) -> tuple[bool, str]:
    """Validate note title. Returns (is_valid, error_message)."""
    if not title or not title.strip():
        return False, "Title cannot be empty."
    if len(title.strip()) > 200:
        return False, "Title must be 200 characters or fewer."
    return True, ""


def validate_username(username: str) -> tuple[bool, str]:
    """Validate username format."""
    if not username or not username.strip():
        return False, "Username cannot be empty."
    if len(username) < 3:
        return False, "Username must be at least 3 characters."
    if len(username) > 30:
        return False, "Username must be 30 characters or fewer."
    allowed = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_")
    if not all(c in allowed for c in username):
        return False, "Only letters, numbers, and underscores allowed."
    return True, ""


def count_checklist_progress(items: list) -> str:
    """Return a progress string like '3/5 done'."""
    if not items:
        return "0/0 done"
    total = len(items)
    done = sum(1 for i in items if i.get("is_completed"))
    return f"{done}/{total} done"
