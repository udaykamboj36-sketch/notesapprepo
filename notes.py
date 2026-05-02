"""
notes.py - CRUD operations and UI components for notes management
"""

import streamlit as st
from database import (
    get_notes, get_note_by_id, create_note, update_note, delete_note, toggle_pin,
    get_checklist_items, add_checklist_item, toggle_checklist_item,
    delete_checklist_item, replace_checklist_items, get_categories
)
from utils import format_datetime, truncate_text, category_emoji, note_age_label


def render_note_card(note: dict, user_id: int):
    """Render a single note as a styled card with action buttons."""
    note_id = note["id"]
    is_pinned = bool(note["is_pinned"])
    is_checklist = bool(note["is_checklist"])

    # Card border color by category
    cat = note.get("category", "Personal")
    color_map = {
        "Work": "#4f8ef7",
        "Study": "#f7a134",
        "Personal": "#6fcf97",
    }
    border_color = color_map.get(cat, "#a78bfa")

    pin_icon = "📌" if is_pinned else ""
    checklist_icon = "☑️" if is_checklist else "📝"

    with st.container():
        st.markdown(f"""
        <div style="
            border-left: 4px solid {border_color};
            padding: 12px 16px;
            border-radius: 8px;
            background: rgba(255,255,255,0.03);
            margin-bottom: 4px;
        ">
            <div style="display:flex; justify-content:space-between; align-items:center;">
                <span style="font-size:0.75rem; color:#888;">
                    {checklist_icon} &nbsp;<b>{cat}</b> &nbsp;{pin_icon}
                </span>
                <span style="font-size:0.7rem; color:#666;">
                    {note_age_label(note["updated_at"])}
                </span>
            </div>
            <h4 style="margin: 6px 0 4px 0; font-size:1rem;">{note["title"]}</h4>
            <p style="margin:0; font-size:0.85rem; color:#aaa;">
                {truncate_text(note.get("content") or "", 100)}
            </p>
        </div>
        """, unsafe_allow_html=True)

        col1, col2, col3, col4 = st.columns([2, 2, 2, 2])
        with col1:
            if st.button("👁 View", key=f"view_{note_id}", use_container_width=True):
                st.session_state["view_note_id"] = note_id
                st.session_state["current_page"] = "View Note"
                st.rerun()
        with col2:
            if st.button("✏️ Edit", key=f"edit_{note_id}", use_container_width=True):
                st.session_state["edit_note_id"] = note_id
                st.session_state["current_page"] = "Edit Note"
                st.rerun()
        with col3:
            pin_label = "📌 Unpin" if is_pinned else "📌 Pin"
            if st.button(pin_label, key=f"pin_{note_id}", use_container_width=True):
                toggle_pin(note_id)
                st.rerun()
        with col4:
            if st.button("🗑 Delete", key=f"del_{note_id}", use_container_width=True):
                st.session_state[f"confirm_delete_{note_id}"] = True
                st.rerun()

        # Confirm delete dialog
        if st.session_state.get(f"confirm_delete_{note_id}"):
            st.warning(f"Delete **{note['title']}**? This cannot be undone.")
            c1, c2 = st.columns(2)
            with c1:
                if st.button("✅ Yes, delete", key=f"yes_del_{note_id}", use_container_width=True):
                    delete_note(note_id)
                    st.session_state.pop(f"confirm_delete_{note_id}", None)
                    st.success("Note deleted.")
                    st.rerun()
            with c2:
                if st.button("❌ Cancel", key=f"no_del_{note_id}", use_container_width=True):
                    st.session_state.pop(f"confirm_delete_{note_id}", None)
                    st.rerun()

        st.markdown("---")


def render_notes_list(user_id: int, search: str = "", category: str = "All", pinned_only: bool = False):
    """Render the filtered list of notes for a user."""
    notes = get_notes(user_id, search=search, category=category, pinned_only=pinned_only)

    if not notes:
        st.info("📭 No notes found. Try adjusting your filters or create a new note!")
        return

    # Separate pinned and unpinned
    pinned = [n for n in notes if n["is_pinned"]]
    unpinned = [n for n in notes if not n["is_pinned"]]

    if pinned:
        st.markdown("#### 📌 Pinned Notes")
        for note in pinned:
            render_note_card(note, user_id)

    if unpinned:
        if pinned:
            st.markdown("#### 📝 Other Notes")
        for note in unpinned:
            render_note_card(note, user_id)


def render_add_note_form(user_id: int):
    """Render the form to create a new note."""
    st.subheader("➕ Add New Note")
    categories = get_categories(user_id)
    if not categories:
        categories = ["Personal", "Work", "Study"]

    with st.form("add_note_form", clear_on_submit=True):
        title = st.text_input("Title *", placeholder="Note title...")
        category = st.selectbox("Category", options=categories)
        is_pinned = st.checkbox("📌 Pin this note")
        is_checklist = st.checkbox("☑️ Checklist mode")

        content = ""
        checklist_text = ""
        if is_checklist:
            st.info("After creating the note, open it to add checklist items.")
        else:
            content = st.text_area("Content", placeholder="Write your note here...", height=200)

        submitted = st.form_submit_button("💾 Save Note", use_container_width=True)
        if submitted:
            if not title.strip():
                st.error("Title is required.")
            else:
                note_id = create_note(
                    user_id=user_id,
                    title=title.strip(),
                    content=content.strip(),
                    category=category,
                    is_pinned=is_pinned,
                    is_checklist=is_checklist
                )
                st.success(f"✅ Note **{title}** created!")
                st.session_state["view_note_id"] = note_id
                st.session_state["current_page"] = "View Note"
                st.rerun()


def render_edit_note_form(note_id: int, user_id: int):
    """Render the form to edit an existing note."""
    note = get_note_by_id(note_id)
    if not note:
        st.error("Note not found.")
        return

    st.subheader(f"✏️ Edit Note")
    categories = get_categories(user_id)
    if not categories:
        categories = ["Personal", "Work", "Study"]

    # Ensure current category is in list
    if note["category"] not in categories:
        categories.append(note["category"])

    with st.form("edit_note_form"):
        title = st.text_input("Title *", value=note["title"])
        cat_idx = categories.index(note["category"]) if note["category"] in categories else 0
        category = st.selectbox("Category", options=categories, index=cat_idx)
        is_pinned = st.checkbox("📌 Pin this note", value=bool(note["is_pinned"]))
        is_checklist = st.checkbox("☑️ Checklist mode", value=bool(note["is_checklist"]))

        content = ""
        if not is_checklist:
            content = st.text_area("Content", value=note.get("content") or "", height=200)

        col1, col2 = st.columns(2)
        with col1:
            submitted = st.form_submit_button("💾 Save Changes", use_container_width=True)
        with col2:
            cancelled = st.form_submit_button("❌ Cancel", use_container_width=True)

        if submitted:
            if not title.strip():
                st.error("Title is required.")
            else:
                update_note(
                    note_id=note_id,
                    title=title.strip(),
                    content=content.strip(),
                    category=category,
                    is_pinned=is_pinned,
                    is_checklist=is_checklist
                )
                st.success("✅ Note updated successfully!")
                st.session_state["view_note_id"] = note_id
                st.session_state["current_page"] = "View Note"
                st.rerun()

        if cancelled:
            st.session_state["current_page"] = "Home"
            st.rerun()

    # Checklist items section (outside form)
    if note["is_checklist"]:
        st.markdown("---")
        render_checklist_editor(note_id)


def render_view_note(note_id: int):
    """Render the detailed view of a single note."""
    note = get_note_by_id(note_id)
    if not note:
        st.error("Note not found.")
        return

    cat = note.get("category", "Personal")
    is_pinned = bool(note["is_pinned"])
    is_checklist = bool(note["is_checklist"])

    st.markdown(f"### {'📌 ' if is_pinned else ''}{'☑️ ' if is_checklist else '📝 '}{note['title']}")
    st.markdown(f"**Category:** {category_emoji(cat)} {cat}")
    st.markdown(f"**Created:** {format_datetime(note['created_at'])}")
    st.markdown(f"**Updated:** {format_datetime(note['updated_at'])}")
    st.markdown("---")

    if is_checklist:
        render_checklist_view(note_id)
    else:
        content = note.get("content") or ""
        if content:
            st.markdown(content)
        else:
            st.caption("No content.")

    st.markdown("---")
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("✏️ Edit Note", use_container_width=True):
            st.session_state["edit_note_id"] = note_id
            st.session_state["current_page"] = "Edit Note"
            st.rerun()
    with col2:
        pin_label = "📌 Unpin" if is_pinned else "📌 Pin"
        if st.button(pin_label, use_container_width=True):
            toggle_pin(note_id)
            st.rerun()
    with col3:
        if st.button("⬅ Back to Notes", use_container_width=True):
            st.session_state["current_page"] = "Home"
            st.rerun()


def render_checklist_view(note_id: int):
    """Display checklist items with toggle buttons."""
    items = get_checklist_items(note_id)

    if not items:
        st.info("No checklist items yet. Edit the note to add items.")
        return

    completed = sum(1 for i in items if i["is_completed"])
    total = len(items)
    st.progress(completed / total if total > 0 else 0,
                text=f"{completed}/{total} completed")

    for item in items:
        col1, col2 = st.columns([8, 2])
        with col1:
            text = f"~~{item['text']}~~" if item["is_completed"] else item["text"]
            st.markdown(f"{'✅' if item['is_completed'] else '⬜'} {text}")
        with col2:
            label = "Undo" if item["is_completed"] else "Done"
            if st.button(label, key=f"toggle_item_{item['id']}", use_container_width=True):
                toggle_checklist_item(item["id"], note_id)
                st.rerun()


def render_checklist_editor(note_id: int):
    """Allow adding/removing checklist items in edit mode."""
    st.subheader("☑️ Checklist Items")
    items = get_checklist_items(note_id)

    for item in items:
        col1, col2, col3 = st.columns([6, 2, 2])
        with col1:
            label = f"{'✅' if item['is_completed'] else '⬜'} {item['text']}"
            st.markdown(label)
        with col2:
            toggle_label = "Undo" if item["is_completed"] else "Done"
            if st.button(toggle_label, key=f"edit_toggle_{item['id']}", use_container_width=True):
                toggle_checklist_item(item["id"], note_id)
                st.rerun()
        with col3:
            if st.button("🗑", key=f"del_item_{item['id']}", use_container_width=True):
                delete_checklist_item(item["id"], note_id)
                st.rerun()

    # Add new item
    st.markdown("**Add Item:**")
    with st.form("add_item_form", clear_on_submit=True):
        new_item = st.text_input("New checklist item", placeholder="Item text...")
        if st.form_submit_button("➕ Add Item", use_container_width=True):
            if new_item.strip():
                add_checklist_item(note_id, new_item.strip())
                st.rerun()
            else:
                st.warning("Item text cannot be empty.")
