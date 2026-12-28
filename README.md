# CS50P: SimplePyNotes

As the title suggests this is my [CS50P final project](https://cs50.harvard.edu/python/project/) and consists of a really simple (and maybe a bit too basic) **Desktop Note taking app** using Python's standard library, no third party libraries needed (just pytest for obvious purposes). Note taking apps are basically **CRUD** (Create, Read, Update, Delete) apps and considered to be foundational for devs.

Since I wanted to avoid using third party libraries the choice was really easy. On the GUI or frontend side I had to use **Tkinter**. It's pretty straightforward and there are tons of tutorials online. I'd say the most important concepts are widgets, how widgets are laid out in the screen, event driven programming and how to bind events to functions.

![simplepynotes](/assets/simplepynotes.png)

## Demo

A video is **required** by the course

[![FinalPython](https://img.youtube.com/vi/1WLsaksW27k/0.jpg)](https://www.youtube.com/watch?v=1WLsaksW27k)

## Overview

Every Tkinter app begins with a **Root window** (`tk.Tk()`). Every other element (buttons, labels, frames) is a child of that root or another widget.

In **SimplePyNotes** the root window (represented in code as the `MainApp` class) is composed from top to bottom as follows:

- A **New Note button widget** (Create)
- The **app name label Widget** with an icon at its left.
- A **search text entry widget** to search notes by words (Read).
- A **separator widget**.
- The **notes preview frame widget** where all saved notes are showed (Read).

As there can be multiple notes there's the need for a **scrollable frame**, without it we wouldn't know if more notes are out of sight in the screen. In Tkinter there isn't an out of the box scrollable frame class, so it needs to be created using the canvas and frame widgets, the scrollable frame is represented in code as the `ScrollableFrame` class.

Inside the scrollable frame each note preview is represented as a **colored button widget**. When clicking on them the respective **Toplevel view** or editable view is opened (represented in code as the `EditableNote` class).

In the same way, an `EditableNote` is composed from top to bottom, left to right as follows:

- A **color picker frame/bar** with 6 button widgets to change the color of the note (Update), a **save button widget** (Update) to save the changes.
- The **editable text widget** where the actual writing is done (Update).
- Finally, a **delete button widget** to delete that note (Delete).

---

### Backend and Architecture

As for the backend I could have used just a text file but preferred to leverage the knowledge in SQL so **sqlite3** was the choice.

The whole app is in just 1 file (`project.py`) as it's indeed really simple.

The first version I wrote was just functions although it was working, the readability was really poor. I then re-wrote it using **OOP** for clarity. The bad thing was that this choice went against this requirement _"Your 3 required custom functions other than main must also be in project.py and defined at the same indentation level as main (i.e., not nested under any classes or functions)."_ That's why I had to separate some database functions from the tkinter classes and those same where the ones that I made tests of using in-memory databases.

---

### Challenges and Bugs

GUIs are harder than I initially thought even considering how simple this app is, it's a mix between art and science.

1. **State Management:** A bug I had was that one could open the same note number of times, so to fix it I had to keep the state of opened notes, refreshing it when notes were closed or deleted and so on.
2. **Window Positioning:** Another bug that I haven't fixed yet is that `Toplevel` notes appear anywhere on the screen.
3. **Function Execution:** Finally, something I never used before was `partial` from the `functools` module when assigning a buttons command to a function that requires arguments, without calling the function or delaying its execution.

---

## Certificate

[![cs50p-certificate](./CS50P.png)](https://cs50.harvard.edu/certificates/adaab527-042b-49fe-b7d9-1e801c4f43e9)
