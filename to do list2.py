import json
from pathlib import Path
from datetime import date

FILE = Path(__file__).with_name("tasks.json")

PRIORITY_ORDER = {
    "High": 1,
    "Medium": 2,
    "Low": 3
}


# Load tasks
def load_tasks():
    if FILE.exists():
        try:
            with open(FILE, "r", encoding="utf-8") as file:
                return json.load(file)
        except (json.JSONDecodeError, OSError):
            print("Could not load saved tasks.")
    return []


# Save tasks
def save_tasks(tasks):
    with open(FILE, "w", encoding="utf-8") as file:
        json.dump(tasks, file, indent=4)


# Add task
def add_task(tasks):
    title = input("Enter task name: ").strip()

    if not title:
        print("Task name cannot be empty!")
        return

    deadline = input("Enter deadline (YYYY-MM-DD): ").strip()

    try:
        date.fromisoformat(deadline)
    except ValueError:
        print("Invalid date! Use YYYY-MM-DD.")
        return

    print("\nChoose Priority:")
    print("1. High")
    print("2. Medium")
    print("3. Low")

    choice = input("Enter priority (1-3): ")

    priorities = {
        "1": "High",
        "2": "Medium",
        "3": "Low"
    }

    if choice not in priorities:
        print("Invalid priority!")
        return

    priority = priorities[choice]

    task = {
        "title": title,
        "deadline": deadline,
        "priority": priority,
        "completed": False
    }

    tasks.append(task)
    save_tasks(tasks)

    print("Task added successfully!")


# Get task status
def get_status(task):
    if task.get("completed", False):
        return "Completed"

    deadline = task.get("deadline")

    if not deadline:
        return "Pending"

    try:
        due_date = date.fromisoformat(deadline)

        if due_date < date.today():
            return "OVERDUE"
        elif due_date == date.today():
            return "DUE TODAY"
        else:
            return "Pending"

    except ValueError:
        return "Invalid deadline"


# Sort tasks by priority
def sort_tasks(tasks):
    return sorted(
        enumerate(tasks),
        key=lambda item: PRIORITY_ORDER.get(
            item[1].get("priority", "Medium"), 2
        )
    )


# View tasks
def view_tasks(tasks):
    if not tasks:
        print("No tasks available!")
        return

    print("\n========== YOUR TASKS ==========")

    sorted_tasks = sort_tasks(tasks)

    for original_index, task in sorted_tasks:
        print(f"\nTask {original_index + 1}: {task['title']}")
        print(f"Priority: {task.get('priority', 'Medium')}")
        print(f"Deadline: {task.get('deadline') or 'Not set'}")
        print(f"Status: {get_status(task)}")


# Complete task
def complete_task(tasks):
    view_tasks(tasks)

    if not tasks:
        return

    try:
        number = int(input("\nEnter task number to complete: "))

        if 1 <= number <= len(tasks):
            tasks[number - 1]["completed"] = True
            save_tasks(tasks)
            print("Task completed successfully!")
        else:
            print("Invalid task number!")

    except ValueError:
        print("Please enter a valid number!")


# Delete task
def delete_task(tasks):
    view_tasks(tasks)

    if not tasks:
        return

    try:
        number = int(input("\nEnter task number to delete: "))

        if 1 <= number <= len(tasks):
            removed = tasks.pop(number - 1)
            save_tasks(tasks)
            print(f"Deleted: {removed['title']}")
        else:
            print("Invalid task number!")

    except ValueError:
        print("Please enter a valid number!")
# Search tasks by keyword
def search_tasks(tasks):
    keyword = input("Enter task name to search: ").strip()

    if not keyword:
        print("Please enter a search keyword!")
        return

    results = []

    for index, task in enumerate(tasks):
        if keyword.casefold() in task["title"].casefold():
            results.append((index, task))

    if not results:
        print("No matching tasks found!")
        return

    print("\n========== SEARCH RESULTS ==========")

    # Display matching tasks in priority order
    results.sort(
        key=lambda item: PRIORITY_ORDER.get(
            item[1].get("priority", "Medium"), 2
        )
    )

    for index, task in results:
        print(f"\nTask {index + 1}: {task['title']}")
        print(f"Priority: {task.get('priority', 'Medium')}")
        print(f"Deadline: {task.get('deadline') or 'Not set'}")
        print(f"Status: {get_status(task)}")

    print(f"\nTotal matching tasks: {len(results)}")


# Main program
def main():
    tasks = load_tasks()

    while True:
        print("\n========== TO-DO LIST ==========")
        print("1. Add Task")
        print("2. View Tasks")
        print("3. Complete Task")
        print("4. Delete Task")
        print("5. Search Tasks")
        print("6. Save Tasks")
        print("7. Exit")

        choice = input("\nEnter your choice (1-7): ")

        if choice == "1":
            add_task(tasks)

        elif choice == "2":
            view_tasks(tasks)

        elif choice == "3":
            complete_task(tasks)

        elif choice == "4":
            delete_task(tasks)

        elif choice == "5":
            search_tasks(tasks)

        elif choice == "6":
            save_tasks(tasks)
            print("Tasks saved successfully!")

        elif choice == "7":
            print("Thank you for using To-Do List!")
            break

        else:
            print("Invalid choice! Try again.")


if __name__ == "__main__":
    main()
