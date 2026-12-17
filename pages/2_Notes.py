import sqlite3
from contextlib import closing
from pathlib import Path

import streamlit as st

from auth import check_password

st.set_page_config(page_title="Заметки", page_icon="📝", layout="wide")
check_password()

# путь считаем от файла, а не от папки запуска:
# так база найдётся, откуда бы ни запускали приложение
DB_PATH = Path(__file__).parent.parent / "data" / "notes.db"
DB_PATH.parent.mkdir(exist_ok=True)


def get_conn():
    return sqlite3.connect(DB_PATH)


def init_db():
    with closing(get_conn()) as conn, conn:
        conn.execute(
            """CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                body TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP)"""
        )


# все значения передаются через «?» — это защищает от SQL-инъекций
def add_note(title, body):
    with closing(get_conn()) as conn, conn:
        conn.execute("INSERT INTO notes (title, body) VALUES (?, ?)", (title, body))


def load_notes():
    with closing(get_conn()) as conn:
        return conn.execute(
            "SELECT id, title, body, created_at FROM notes ORDER BY id DESC"
        ).fetchall()


def delete_note(note_id):
    with closing(get_conn()) as conn, conn:
        conn.execute("DELETE FROM notes WHERE id = ?", (note_id,))


init_db()

st.title("📝 Заметки")

with st.form("note_form", clear_on_submit=True):
    title = st.text_input("Заголовок")
    body = st.text_area("Текст")
    submitted = st.form_submit_button("Сохранить")

if submitted:
    if title.strip():
        add_note(title.strip(), body)
        st.success("Заметка сохранена")
    else:
        st.error("Заголовок не может быть пустым")

notes = load_notes()
st.subheader(f"Сохранённые заметки ({len(notes)})")

if not notes:
    st.info("Заметок пока нет.")

for note_id, note_title, note_body, created in notes:
    with st.expander(f"{note_title} — {created}"):
        st.write(note_body or "_(без текста)_")
        st.button(
            "Удалить", key=f"del_{note_id}", on_click=delete_note, args=(note_id,)
        )
