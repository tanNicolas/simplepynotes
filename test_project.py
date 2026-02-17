import sqlite3

from project import NoteDBModel, create_blank_note, init_db, select_note_by_id


def test_init_db():
    with sqlite3.connect("file::memory:?cache=shared") as conn:
        init_db(conn)
        cursor = conn.cursor()
        stmt = "PRAGMA table_info('notes')"
        cursor.execute(stmt)
        columns = {row[1]: row[2] for row in cursor.fetchall()}
        expected_columns = {
            "id": "INTEGER",
            "color": "TEXT",
            "text": "TEXT",
            "updated_at": "DATETIME",
        }
        assert columns == expected_columns


def test_create_blank_note():
    with sqlite3.connect("file::memory:?cache=shared") as conn:
        init_db(conn)
        note_id = create_blank_note(conn)
        assert note_id == 1


def test_select_note_by_id():
    with sqlite3.connect("file::memory:?cache=shared") as conn:
        init_db(conn)
        note_id = create_blank_note(conn)
        note = select_note_by_id(conn, note_id)
        assert type(note) == NoteDBModel
