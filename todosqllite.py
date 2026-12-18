import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import json
from pathlib import Path
from datetime import date

BASE = Path(__file__).resolve().parent
DB_FILE = BASE / "tasks.db"
JSON_FILE = BASE / "tasks.json"

PRIORITY_ORDER = {"High": 1, "Medium": 2, "Low": 3}


class TodoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Smart To-Do List - SQLite")
        self.root.geometry("900x600")
        self.root.minsize(650, 450)

        first_run = not DB_FILE.exists()

        self.conn = sqlite3.connect(DB_FILE)
        self.conn.row_factory = sqlite3.Row

        self.create_database()

        if first_run:
            self.import_json()

        self.title_var = tk.StringVar()
        self.deadline_var = tk.StringVar()
        self.priority_var = tk.StringVar(value="Medium")
        self.search_var = tk.StringVar()

        self.create_widgets()
        self.display_tasks()

        self.root.protocol("WM_DELETE_WINDOW", self.close_app)

    # Create database table
    def create_database(self):
        with self.conn:
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    deadline TEXT,
                    priority TEXT NOT NULL DEFAULT 'Medium',
                    completed INTEGER NOT NULL DEFAULT 0
                )
            """)

    # Import previous JSON tasks
    def import_json(self):
        if not JSON_FILE.exists():
            return

        try:
            with open(JSON_FILE, "r", encoding="utf-8") as f:
                old_tasks = json.load(f)

            if not isinstance(old_tasks, list):
                raise ValueError("Expected a list of tasks")

            with self.conn:
                for task in old_tasks:
                    if not isinstance(task, dict):
                        continue

                    title = task.get("title", "")

                    if not isinstance(title, str) or not title.strip():
                        continue

                    priority = task.get("priority", "Medium")

                    if priority not in PRIORITY_ORDER:
                        priority = "Medium"

                    self.conn.execute("""
                        INSERT INTO tasks
                        (title, deadline, priority, completed)
                        VALUES (?, ?, ?, ?)
                    """, (
                        title.strip(),
                        task.get("deadline") or "",
                        priority,
                        int(bool(task.get("completed", False)))
                    ))

        except (OSError, ValueError, TypeError, sqlite3.Error) as error:
            messagebox.showwarning(
                "Import Warning",
                f"Could not import previous tasks:\n{error}"
            )

    # Build GUI
    def create_widgets(self):
        ttk.Label(
            self.root,
            text="SMART TO-DO LIST",
            font=("Arial", 20, "bold")
        ).pack(pady=15)

        form = ttk.LabelFrame(
            self.root, text="Task Details", padding=12
        )
        form.pack(fill="x", padx=15, pady=5)

        ttk.Label(form, text="Task Name").grid(
            row=0, column=0, padx=5, pady=5
        )

        ttk.Entry(
            form, textvariable=self.title_var, width=30
        ).grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(form, text="Deadline (YYYY-MM-DD)").grid(
            row=0, column=2, padx=5, pady=5
        )

        ttk.Entry(
            form, textvariable=self.deadline_var, width=17
        ).grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(form, text="Priority").grid(
            row=1, column=0, padx=5, pady=5
        )

        ttk.Combobox(
            form,
            textvariable=self.priority_var,
            values=["High", "Medium", "Low"],
            state="readonly",
            width=27
        ).grid(row=1, column=1, padx=5, pady=5)

        ttk.Button(
            form, text="Add Task", command=self.add_task
        ).grid(row=2, column=1, pady=10)

        ttk.Button(
            form, text="Update Selected",
            command=self.update_task
        ).grid(row=2, column=2, pady=10)

        # Search
        search_frame = ttk.Frame(self.root)
        search_frame.pack(fill="x", padx=15, pady=10)

        ttk.Label(
            search_frame, text="Search:"
        ).pack(side="left")

        ttk.Entry(
            search_frame,
            textvariable=self.search_var,
            width=35
        ).pack(side="left", padx=10)

        ttk.Button(
            search_frame,
            text="Clear",
            command=lambda: self.search_var.set("")
        ).pack(side="left")

        self.search_var.trace_add(
            "write", lambda *args: self.display_tasks()
        )

        # Task table
        table_frame = ttk.Frame(self.root)
        table_frame.pack(
            fill="both", expand=True, padx=15, pady=5
        )

        columns = ("Title", "Deadline", "Priority", "Status")

        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            selectmode="browse"
        )

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, anchor="center", width=150)

        self.tree.column("Title", width=280)

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.tree.yview
        )

        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.tree.tag_configure("overdue", foreground="red")
        self.tree.tag_configure("completed", foreground="green")

        self.tree.bind(
            "<<TreeviewSelect>>", self.load_selected_task
        )

        # Buttons
        buttons = ttk.Frame(self.root)
        buttons.pack(pady=12)

        ttk.Button(
            buttons,
            text="Complete Task",
            command=self.complete_task
        ).pack(side="left", padx=8)

        ttk.Button(
            buttons,
            text="Delete Task",
            command=self.delete_task
        ).pack(side="left", padx=8)

        ttk.Button(
            buttons,
            text="Clear Form",
            command=self.clear_form
        ).pack(side="left", padx=8)

        ttk.Button(
            buttons,
            text="Refresh",
            command=self.display_tasks
        ).pack(side="left", padx=8)

    # Check input
    def validate_input(self):
        title = self.title_var.get().strip()
        deadline = self.deadline_var.get().strip()
        priority = self.priority_var.get()

        if not title:
            messagebox.showwarning(
                "Warning", "Enter a task name!"
            )
            return None

        if deadline:
            try:
                parsed = date.fromisoformat(deadline)

                if parsed.isoformat() != deadline:
                    raise ValueError

            except ValueError:
                messagebox.showerror(
                    "Invalid Date",
                    "Use YYYY-MM-DD format."
                )
                return None

        return title, deadline, priority

    # Add task
    def add_task(self):
        data = self.validate_input()

        if data is None:
            return

        with self.conn:
            self.conn.execute("""
                INSERT INTO tasks
                (title, deadline, priority, completed)
                VALUES (?, ?, ?, 0)
            """, data)

        self.clear_form()
        self.display_tasks()

        messagebox.showinfo("Success", "Task added!")

    # Get task status
    def get_status(self, task):
        if task["completed"]:
            return "Completed"

        deadline = task["deadline"]

        if not deadline:
            return "Pending"

        try:
            due = date.fromisoformat(deadline)

            if due < date.today():
                return "OVERDUE"

            if due == date.today():
                return "DUE TODAY"

        except ValueError:
            return "Invalid Date"

        return "Pending"

    # Display tasks
    def display_tasks(self):
        self.tree.delete(*self.tree.get_children())

        keyword = self.search_var.get().strip()

        rows = self.conn.execute("""
            SELECT * FROM tasks
            WHERE title LIKE ? COLLATE NOCASE
            ORDER BY
                CASE priority
                    WHEN 'High' THEN 1
                    WHEN 'Medium' THEN 2
                    WHEN 'Low' THEN 3
                    ELSE 4
                END,
                id
        """, (f"%{keyword}%",)).fetchall()

        for task in rows:
            status = self.get_status(task)

            tag = ""

            if status == "OVERDUE":
                tag = "overdue"
            elif status == "Completed":
                tag = "completed"

            self.tree.insert(
                "",
                "end",
                iid=str(task["id"]),
                values=(
                    task["title"],
                    task["deadline"] or "Not set",
                    task["priority"],
                    status
                ),
                tags=(tag,)
            )

    # Get selected ID
    def selected_id(self):
        selected = self.tree.selection()

        if not selected:
            messagebox.showwarning(
                "Warning", "Select a task first!"
            )
            return None

        return int(selected[0])

    # Load selected task into form
    def load_selected_task(self, event=None):
        selected = self.tree.selection()

        if not selected:
            return

        task = self.conn.execute(
            "SELECT * FROM tasks WHERE id = ?",
            (int(selected[0]),)
        ).fetchone()

        if task:
            self.title_var.set(task["title"])
            self.deadline_var.set(task["deadline"] or "")
            self.priority_var.set(task["priority"])

    # Update task
    def update_task(self):
        task_id = self.selected_id()

        if task_id is None:
            return

        data = self.validate_input()

        if data is None:
            return

        with self.conn:
            self.conn.execute("""
                UPDATE tasks
                SET title = ?, deadline = ?, priority = ?
                WHERE id = ?
            """, (*data, task_id))

        self.clear_form()
        self.display_tasks()

        messagebox.showinfo("Success", "Task updated!")

    # Complete task
    def complete_task(self):
        task_id = self.selected_id()

        if task_id is None:
            return

        with self.conn:
            self.conn.execute("""
                UPDATE tasks
                SET completed = 1
                WHERE id = ?
            """, (task_id,))

        self.display_tasks()
        messagebox.showinfo("Success", "Task completed!")

    # Delete task
    def delete_task(self):
        task_id = self.selected_id()

        if task_id is None:
            return

        if not messagebox.askyesno(
            "Confirm Delete", "Delete selected task?"
        ):
            return

        with self.conn:
            self.conn.execute(
                "DELETE FROM tasks WHERE id = ?",
                (task_id,)
            )

        self.clear_form()
        self.display_tasks()

        messagebox.showinfo("Deleted", "Task deleted!")

    # Clear form
    def clear_form(self):
        self.tree.selection_remove(self.tree.selection())
        self.title_var.set("")
        self.deadline_var.set("")
        self.priority_var.set("Medium")

    # Close database
    def close_app(self):
        self.conn.close()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = TodoApp(root)
    root.mainloop()
