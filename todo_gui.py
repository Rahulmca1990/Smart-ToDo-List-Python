import tkinter as tk
from tkinter import ttk, messagebox
import json
from pathlib import Path
from datetime import date

FILE = Path(__file__).with_name("tasks.json")

PRIORITY_ORDER = {
    "High": 0,
    "Medium": 1,
    "Low": 2
}


class TodoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Smart To-Do List")
        self.root.geometry("850x550")
        self.root.minsize(620, 420)

        self.tasks = self.load_tasks()

        self.title_var = tk.StringVar()
        self.deadline_var = tk.StringVar()
        self.priority_var = tk.StringVar(value="Medium")
        self.search_var = tk.StringVar()

        self.create_widgets()
        self.display_tasks()

    # Load JSON data
    def load_tasks(self):
        if not FILE.exists():
            return []

        try:
            with open(FILE, "r", encoding="utf-8") as f:
                data = json.load(f)

            if not isinstance(data, list):
                raise ValueError("Invalid task file")

            return [
                task for task in data
                if isinstance(task, dict)
                and isinstance(task.get("title"), str)
            ]

        except (OSError, ValueError):
            messagebox.showerror(
                "Error",
                "Could not read tasks.json."
            )
            return []

    # Save JSON data
    def save_tasks(self):
        try:
            with open(FILE, "w", encoding="utf-8") as f:
                json.dump(self.tasks, f, indent=4)
            return True

        except OSError as error:
            messagebox.showerror("Save Error", str(error))
            return False

    # Create GUI
    def create_widgets(self):
        heading = ttk.Label(
            self.root,
            text="SMART TO-DO LIST",
            font=("Arial", 20, "bold")
        )
        heading.pack(pady=15)

        input_frame = ttk.LabelFrame(
            self.root,
            text="Add New Task",
            padding=10
        )
        input_frame.pack(fill="x", padx=15, pady=5)

        ttk.Label(
            input_frame, text="Task Name:"
        ).grid(row=0, column=0, padx=5, pady=5)

        ttk.Entry(
            input_frame,
            textvariable=self.title_var,
            width=26
        ).grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(
            input_frame, text="Deadline:"
        ).grid(row=0, column=2, padx=5, pady=5)

        ttk.Entry(
            input_frame,
            textvariable=self.deadline_var,
            width=16
        ).grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(
            input_frame,
            text="YYYY-MM-DD"
        ).grid(row=1, column=3)

        ttk.Label(
            input_frame, text="Priority:"
        ).grid(row=1, column=0, padx=5, pady=5)

        ttk.Combobox(
            input_frame,
            textvariable=self.priority_var,
            values=["High", "Medium", "Low"],
            state="readonly",
            width=23
        ).grid(row=1, column=1, padx=5, pady=5)

        ttk.Button(
            input_frame,
            text="Add Task",
            command=self.add_task
        ).grid(row=2, column=1, pady=10)

        # Search section
        search_frame = ttk.Frame(self.root)
        search_frame.pack(fill="x", padx=15, pady=10)

        ttk.Label(
            search_frame,
            text="Search Tasks:"
        ).pack(side="left", padx=5)

        ttk.Entry(
            search_frame,
            textvariable=self.search_var,
            width=30
        ).pack(side="left", padx=5)

        ttk.Button(
            search_frame,
            text="Clear Search",
            command=lambda: self.search_var.set("")
        ).pack(side="left", padx=5)

        self.search_var.trace_add(
            "write",
            lambda *args: self.display_tasks()
        )

        # Task table
        table_frame = ttk.Frame(self.root)
        table_frame.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=5
        )

        columns = (
            "Task",
            "Deadline",
            "Priority",
            "Status"
        )

        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            selectmode="browse"
        )

        for column in columns:
            self.tree.heading(column, text=column)
            self.tree.column(
                column, width=150, anchor="center"
            )

        self.tree.column("Task", width=250)

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.tree.yview
        )
        self.tree.configure(
            yscrollcommand=scrollbar.set
        )

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.tree.tag_configure(
            "overdue", foreground="red"
        )
        self.tree.tag_configure(
            "completed", foreground="green"
        )

        # Action buttons
        button_frame = ttk.Frame(self.root)
        button_frame.pack(pady=12)

        ttk.Button(
            button_frame,
            text="Complete Task",
            command=self.complete_task
        ).pack(side="left", padx=10)

        ttk.Button(
            button_frame,
            text="Delete Task",
            command=self.delete_task
        ).pack(side="left", padx=10)

        ttk.Button(
            button_frame,
            text="Refresh",
            command=self.display_tasks
        ).pack(side="left", padx=10)

        ttk.Button(
            button_frame,
            text="Exit",
            command=self.root.destroy
        ).pack(side="left", padx=10)

    # Add task
    def add_task(self):
        title = self.title_var.get().strip()
        deadline = self.deadline_var.get().strip()
        priority = self.priority_var.get()

        if not title:
            messagebox.showwarning(
                "Warning", "Enter a task name!"
            )
            return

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
                return

        task = {
            "title": title,
            "deadline": deadline,
            "priority": priority,
            "completed": False
        }

        self.tasks.append(task)

        if not self.save_tasks():
            self.tasks.pop()
            return

        self.title_var.set("")
        self.deadline_var.set("")
        self.priority_var.set("Medium")

        self.display_tasks()
        messagebox.showinfo(
            "Success", "Task added successfully!"
        )

    # Calculate task status
    def get_status(self, task):
        if task.get("completed", False):
            return "Completed"

        deadline = task.get("deadline")

        if not deadline:
            return "Pending"

        try:
            due = date.fromisoformat(deadline)

            if due < date.today():
                return "OVERDUE"
            elif due == date.today():
                return "DUE TODAY"

        except (ValueError, TypeError):
            return "Invalid Date"

        return "Pending"

    # Display and search tasks
    def display_tasks(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        keyword = self.search_var.get().casefold()

        indexed_tasks = list(enumerate(self.tasks))

        indexed_tasks.sort(
            key=lambda pair: PRIORITY_ORDER.get(
                pair[1].get("priority", "Medium"), 1
            )
        )

        for index, task in indexed_tasks:
            title = task["title"]

            if keyword not in title.casefold():
                continue

            status = self.get_status(task)

            tag = ""

            if status == "OVERDUE":
                tag = "overdue"
            elif status == "Completed":
                tag = "completed"

            self.tree.insert(
                "",
                "end",
                iid=str(index),
                values=(
                    title,
                    task.get("deadline") or "Not set",
                    task.get("priority", "Medium"),
                    status
                ),
                tags=(tag,)
            )

    # Get selected task index
    def get_selected_index(self):
        selected = self.tree.selection()

        if not selected:
            messagebox.showwarning(
                "Warning", "Please select a task!"
            )
            return None

        return int(selected[0])

    # Complete task
    def complete_task(self):
        index = self.get_selected_index()

        if index is None:
            return

        previous = self.tasks[index].get("completed", False)
        self.tasks[index]["completed"] = True

        if not self.save_tasks():
            self.tasks[index]["completed"] = previous
            return

        self.display_tasks()

        messagebox.showinfo(
            "Success", "Task marked as completed!"
        )

    # Delete task
    def delete_task(self):
        index = self.get_selected_index()

        if index is None:
            return

        confirm = messagebox.askyesno(
            "Confirm Delete",
            "Are you sure you want to delete this task?"
        )

        if confirm:
            removed = self.tasks.pop(index)

            if not self.save_tasks():
                self.tasks.insert(index, removed)
                return

            self.display_tasks()

            messagebox.showinfo(
                "Deleted", "Task deleted successfully!"
            )


if __name__ == "__main__":
    root = tk.Tk()
    app = TodoApp(root)
    root.mainloop()
