import sqlite3
import tkinter as tk
from dataclasses import dataclass
from datetime import datetime
from functools import partial
from tkinter import ttk
from pathlib import Path

FONT_MAIN = ("Ubuntu", 19, "bold")
FONT_NOTES_PREVIEW = ("Ubuntu", 12)
SAVE_DELETE_FONT = ("Ubuntu", 12, "bold")
COLORS = [
    "#e6b905",
    "#6fd262",
    "#ea86c2",
    "#c78eff",
    "#5ac0e7",
    "#aaaaaa",
]
DB_PATH = Path("db/simplepynotes.db")
ICO_PATH = Path("assets/32x32.png")


@dataclass
class NoteDBModel:
    _id: int
    color: str
    text: str
    updated_at: datetime


class ScrollableFrame(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent)

        self.canvas = tk.Canvas(self)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=1, pady=2)

        self.scrollbar = tk.Scrollbar(
            self, orient=tk.VERTICAL, command=self.canvas.yview
        )
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y, pady=2)

        self.scrolling_frame = tk.Frame(self.canvas)

        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        # add scrolling
        self.canvas_window = self.canvas.create_window(
            (0, 0), window=self.scrolling_frame, anchor=tk.NW
        )

        self.scrolling_frame.bind("<Configure>", self.update_scrollregion)
        self.canvas.bind("<Configure>", self.resize_frame)

    def update_scrollregion(self, _event=None):
        self.canvas.config(scrollregion=self.canvas.bbox("all"))

    def resize_frame(self, event: None | tk.Event = None):
        if event:
            canvas_width = event.width
            self.canvas.itemconfig(self.canvas_window, width=canvas_width)

    def clear_notes(self):
        for widget in self.scrolling_frame.winfo_children():
            widget.destroy()
        self.update_scrollregion()


class MainApp(tk.Tk):

    def __init__(self, conn: sqlite3.Connection):
        super().__init__()
        self.conn = conn
        self.geometry("400x800")
        self.title("")
        self.icon = tk.PhotoImage(file=ICO_PATH)
        self.iconphoto(False, self.icon)
        self.new_note_button = tk.Button(
            master=self,
            text="+",
            font=FONT_MAIN,
            command=self.create_new_note,
        )
        self.new_note_button.pack(anchor=tk.NW)
        self.app_label = tk.Label(
            master=self,
            text="SimplePyNotes",
            font=FONT_MAIN,
            image=self.icon,
            compound=tk.LEFT,
        )
        self.app_label.pack(anchor=tk.NW)
        self.searchbox = tk.Entry(
            master=self,
            width=30,
        )
        self.searchbox.insert(0, "Search...")
        self.searchbox.pack(padx=5, pady=2, anchor=tk.W, fill=tk.X)
        self.searchbox.bind(
            "<Return>", lambda event: self.on_search_note(event, self.searchbox)
        )
        self.searchbox.bind("<FocusIn>", lambda event: self.on_search_focus(event))
        self.separator = ttk.Separator(master=self, orient=tk.HORIZONTAL)
        self.separator.pack(padx=5, pady=2, anchor=tk.W, fill=tk.X)
        self.scrollable_frame = ScrollableFrame(self)
        self.scrollable_frame.pack(fill=tk.BOTH, expand=1, pady=0)
        self.scrollable_frame.clear_notes()
        notes = select_all_notes_from_db(self.conn)
        self.display_notes_previews(notes)
        self.opened_notes_ids = []

    def display_notes_previews(self, notes: list[NoteDBModel]):
        for note in notes:
            if note.updated_at.day == datetime.today().day:
                updated_at = note.updated_at.strftime("%H:%M:%S")
            else:
                updated_at = note.updated_at.strftime("%m/%d/%y")
            note_content = f"{note.text}\n\n\n\nupdated at {updated_at}"
            note_preview = tk.Button(
                self.scrollable_frame.scrolling_frame,
                text=note_content,
                justify=tk.LEFT,
                anchor=tk.W,
                font=FONT_NOTES_PREVIEW,
                bg=note.color,
                activebackground=note.color,
                command=partial(self.open_note, note._id),
            )
            note_preview.bind(
                "<Configure>",
                lambda e: e.widget.config(wraplength=e.widget.winfo_width() - 12),
            )
            note_preview.pack(fill=tk.BOTH, expand=1, pady=5)
            note_preview.configure(justify=tk.LEFT)

    def open_note(self, note_id: int):
        if note_id not in self.opened_notes_ids:
            EditableNote(self, note_id=note_id)

    def create_new_note(self):
        note_id = create_blank_note(self.conn)
        if note_id:
            self.open_note(note_id)
            self.scrollable_frame.clear_notes()
            notes = select_all_notes_from_db(self.conn)
            self.display_notes_previews(notes)

    def on_search_note(self, _event: tk.Event, entry: tk.Entry):
        entered_text = entry.get()
        if entered_text:
            notes = select_search_notes_from_db(self.conn, entered_text)
        else:
            notes = select_all_notes_from_db(self.conn)
        self.scrollable_frame.clear_notes()
        self.display_notes_previews(notes)

    def on_search_focus(self, _event: tk.Event):
        self.searchbox.delete(0, tk.END)


class EditableNote(tk.Toplevel):

    def __init__(self, master: MainApp, note_id: int):
        super().__init__(master)
        master.opened_notes_ids.append(note_id)
        self.title(f"Note {note_id}")
        self.geometry("400x530")
        icon = tk.PhotoImage(file=ICO_PATH)
        self.iconphoto(False, icon, icon)
        self.frame_color_picker = tk.Frame(self, height=1, width=50)
        self.frame_color_picker.pack(side=tk.TOP, fill=tk.X)
        self.frame_bottom = tk.Frame(self, height=50, width=50)
        self.frame_bottom.pack(side=tk.BOTTOM, fill=tk.X)
        self.frame_text = tk.Frame(self, height=50, width=50)
        self.frame_text.pack(expand=1, fill=tk.BOTH)
        note = select_note_by_id(master.conn, note_id)
        self.note_text = tk.Text(
            self.frame_text,
            font=FONT_NOTES_PREVIEW,
            tabstyle="wordprocessor",
            wrap="word",
            bg=note.color,
            padx=10,
            pady=5,
        )
        self.note_text.insert("1.0", note.text)
        self.note_text.pack(expand=1, fill=tk.BOTH, anchor=tk.SW)
        for color in COLORS:
            color_button = tk.Button(
                self.frame_color_picker,
                bg=color,
                height=1,
                width=1,
                activebackground=color,
                command=partial(self.update_note_color, master, note_id, color),
            )
            color_button.pack(side=tk.LEFT, anchor=tk.NW)
        self.protocol("WM_DELETE_WINDOW", partial(self.on_close_note, master, note_id))
        self.save_button = tk.Button(
            self.frame_color_picker,
            height=1,
            width=1,
            name="save",
            command=partial(self.save_note, master, note_id),
            text="✓",
            font=SAVE_DELETE_FONT,
            bg="#28A745",
            activebackground="#28A745",
        )
        self.save_button.pack(side=tk.RIGHT, anchor=tk.NE)
        self.delete_button = tk.Button(
            self.frame_bottom,
            height=1,
            width=1,
            name="delete",
            command=partial(self.delete_note, master, note_id),
            text=tk.X,
            font=SAVE_DELETE_FONT,
            bg="#DC3545",
            activebackground="#DC3545",
        )
        self.delete_button.pack(side=tk.RIGHT, anchor=tk.NE)

    def on_close_note(self, master: MainApp, note_id: int):
        master.opened_notes_ids.remove(note_id)
        self.destroy()

    def update_note_color(self, master: MainApp, note_id: int, color: str):
        self.note_text.config(bg=color)
        cursor = master.conn.cursor()
        stmt = """
        UPDATE notes
        SET
        color = ?,
        updated_at = ?
        WHERE id = ?
        """
        cursor.execute(
            stmt,
            (color, datetime.now().isoformat(), str(note_id)),
        )
        master.conn.commit()
        notes = select_all_notes_from_db(master.conn)
        master.scrollable_frame.clear_notes()
        master.display_notes_previews(notes)

    def save_note(self, master: MainApp, note_id: int):
        cursor = master.conn.cursor()
        stmt = """
        UPDATE notes
        SET
        text = ?,
        updated_at = ?
        WHERE id = ?
        """
        cursor.execute(
            stmt,
            (
                self.note_text.get("1.0", "end").strip(),
                datetime.now().isoformat(),
                note_id,
            ),
        )
        master.conn.commit()
        master.scrollable_frame.clear_notes()
        notes = select_all_notes_from_db(master.conn)
        master.display_notes_previews(notes)

    def delete_note(self, master: MainApp, note_id: int):
        cursor = master.conn.cursor()
        cursor.execute(f"DELETE FROM notes WHERE id = ?", str(note_id))
        master.conn.commit()
        self.on_close_note(master, note_id)
        master.scrollable_frame.clear_notes()
        notes = select_all_notes_from_db(master.conn)
        master.display_notes_previews(notes)


def select_all_notes_from_db(conn: sqlite3.Connection) -> list[NoteDBModel]:
    cursor = conn.cursor()
    notes = cursor.execute("SELECT * from notes ORDER BY updated_at DESC").fetchall()
    notes = [
        NoteDBModel(
            _id=note[0],
            color=note[1],
            text=note[2],
            updated_at=datetime.fromisoformat(note[3]),
        )
        for note in notes
    ]
    return notes


def select_note_by_id(conn: sqlite3.Connection, note_id: int):
    cursor = conn.cursor()
    note = cursor.execute(f"SELECT * from notes WHERE id = ?", str(note_id)).fetchone()
    return NoteDBModel(
        _id=note[0],
        color=note[1],
        text=note[2],
        updated_at=datetime.fromisoformat(note[3]),
    )


def create_blank_note(conn: sqlite3.Connection) -> int:
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO notes (color, text, updated_at) VALUES (?, ?, ?)",
        ("white", "", datetime.now().isoformat()),
    )
    conn.commit()
    assert cursor.lastrowid is not None
    # pyright warns Type "int | None" is not assignable to return type "int"
    # that's why I added that assertion
    return cursor.lastrowid


def select_search_notes_from_db(
    conn: sqlite3.Connection, text: str
) -> list[NoteDBModel]:
    cursor = conn.cursor()
    notes = cursor.execute(
        "SELECT * FROM notes WHERE LOWER(text) LIKE ? ORDER BY updated_at DESC",
        (f"%{text.lower()}%",),
    ).fetchall()
    notes = [
        NoteDBModel(
            _id=note[0],
            color=note[1],
            text=note[2],
            updated_at=datetime.fromisoformat(note[3]),
        )
        for note in notes
    ]
    return notes


def init_db(conn: sqlite3.Connection):
    cursor = conn.cursor()
    stmt = """
    CREATE TABLE IF NOT EXISTS
    notes (
        id INTEGER PRIMARY KEY,
        color TEXT,
        text TEXT,
        updated_at DATETIME
    )
    """
    cursor.execute(stmt)
    conn.commit()


def main():
    with sqlite3.connect(DB_PATH) as conn:
        init_db(conn)
        app = MainApp(conn)
        app.mainloop()


if __name__ == "__main__":
    main()
