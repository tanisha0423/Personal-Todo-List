import json
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog

# Class to represent a single task with title, description, category, and completion status
class Task:
    def __init__(self, title, description, category, completed=False):
        self.title = title
        self.description = description
        self.category = category
        self.completed = completed

    # Method to mark the task as completed
    def mark_completed(self):
        self.completed = True


# Save list of Task objects to JSON file, converting each to a dictionary
def save_tasks(tasks, filename='tasks.json'):
    with open(filename, 'w') as f:
        json.dump([task.__dict__ for task in tasks], f, indent=4)


# Load tasks from JSON file, building Task objects from dictionaries
def load_tasks(filename='tasks.json'):
    try:
        with open(filename, 'r') as f:
            return [Task(**data) for data in json.load(f)]
    except FileNotFoundError:
        # If no file exists yet, return empty list
        return []


class ToDoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Personal To-Do List")
        self.root.geometry('500x450')

        # Load existing tasks or start with empty list
        self.tasks = load_tasks()

        # Main frame to hold all widgets with padding for spacing
        main_frame = ttk.Frame(root, padding=15)
        main_frame.grid(sticky="NSEW")

        # Title label with bold font
        title_label = ttk.Label(main_frame, text="My To-Do List", font=("Helvetica", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=4, pady=(0, 10))

        # Frame containing the listbox and scrollbar
        list_frame = ttk.Frame(main_frame)
        list_frame.grid(row=1, column=0, columnspan=4, sticky='NSEW')

        # Listbox widget to display tasks, supports selecting one at a time
        self.task_listbox = tk.Listbox(list_frame, height=15, width=55, selectmode=tk.BROWSE)
        self.task_listbox.grid(row=0, column=0, sticky='NSEW')

        # Vertical scrollbar linked to the listbox to allow scrolling
        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=self.task_listbox.yview)
        scrollbar.grid(row=0, column=1, sticky='NS')
        self.task_listbox.config(yscrollcommand=scrollbar.set)

        # Configurations to allow resizing behavior for better UI scaling
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(1, weight=1)
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)

        # Set up the buttons for all actions with their respective commands
        btn_add = ttk.Button(main_frame, text="Add Task", command=self.add_task)
        btn_complete = ttk.Button(main_frame, text="Mark Completed", command=self.mark_completed)
        btn_edit = ttk.Button(main_frame, text="Edit Task", command=self.edit_task)
        btn_delete = ttk.Button(main_frame, text="Delete Task", command=self.delete_task)
        btn_details = ttk.Button(main_frame, text="View Details", command=self.view_details)
        btn_exit = ttk.Button(main_frame, text="Exit", command=self.exit_app)

        # Arrange buttons in a grid with padding and equal width
        btn_add.grid(row=2, column=0, sticky="EW", pady=10, padx=5)
        btn_complete.grid(row=2, column=1, sticky="EW", pady=10, padx=5)
        btn_edit.grid(row=2, column=2, sticky="EW", pady=10, padx=5)
        btn_delete.grid(row=2, column=3, sticky="EW", pady=10, padx=5)
        btn_details.grid(row=3, column=0, columnspan=2, sticky="EW", pady=5, padx=5)
        btn_exit.grid(row=3, column=2, columnspan=2, sticky="EW", pady=5, padx=5)

        # Initial load of tasks into the listbox
        self.refresh_list()

    # Refresh the listbox to display current tasks with completion status
    def refresh_list(self):
        self.task_listbox.delete(0, tk.END)
        for task in self.tasks:
            status = "✔" if task.completed else "✘"
            display_text = f"{status} {task.title} [{task.category}]"
            self.task_listbox.insert(tk.END, display_text)

    # Add a new task by asking user inputs for title, description, and category
    def add_task(self):
        title = simpledialog.askstring("Add Task", "Enter task title:", parent=self.root)
        if not title:  # If title empty, cancel adding
            return
        description = simpledialog.askstring("Add Task", "Enter task description:", parent=self.root)
        if description is None:  # Allow empty description
            description = ""
        category = simpledialog.askstring("Add Task", "Enter task category (Work, Personal, Urgent):", parent=self.root)
        if not category:
            category = "General"
        # Create new Task and add to list, then refresh and save
        new_task = Task(title, description, category)
        self.tasks.append(new_task)
        self.refresh_list()
        save_tasks(self.tasks)

    # Mark selected task as completed with validation for selection
    def mark_completed(self):
        selected = self.task_listbox.curselection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a task to mark completed.", parent=self.root)
            return
        index = selected[0]
        self.tasks[index].mark_completed()
        self.refresh_list()
        save_tasks(self.tasks)

    # Edit the details of a selected task with input dialogs pre-filled with existing data
    def edit_task(self):
        selected = self.task_listbox.curselection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a task to edit.", parent=self.root)
            return
        index = selected[0]
        task = self.tasks[index]

        # Get updated values from the user
        title = simpledialog.askstring("Edit Task", "Edit task title:", initialvalue=task.title, parent=self.root)
        if not title:
            return
        description = simpledialog.askstring("Edit Task", "Edit task description:", initialvalue=task.description, parent=self.root)
        if description is None:
            description = ""
        category = simpledialog.askstring("Edit Task", "Edit task category:", initialvalue=task.category, parent=self.root)
        if not category:
            category = "General"

        # Update the task's properties
        task.title = title
        task.description = description
        task.category = category

        self.refresh_list()
        save_tasks(self.tasks)

    # Delete the selected task after confirmation
    def delete_task(self):
        selected = self.task_listbox.curselection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a task to delete.", parent=self.root)
            return
        index = selected[0]
        task_title = self.tasks[index].title
        if messagebox.askyesno("Confirm Delete", f"Delete task '{task_title}'?", parent=self.root):
            del self.tasks[index]
            self.refresh_list()
            save_tasks(self.tasks)

    # Show detailed info of selected task in a pop-up message box
    def view_details(self):
        selected = self.task_listbox.curselection()
        if not selected:
            messagebox.showinfo("Info", "Please select a task to view details.", parent=self.root)
            return
        task = self.tasks[selected[0]]
        info = (
            f"Title: {task.title}\n"
            f"Description: {task.description}\n"
            f"Category: {task.category}\n"
            f"Completed: {'Yes' if task.completed else 'No'}"
        )
        messagebox.showinfo("Task Details", info, parent=self.root)

    # Save tasks to file and close the application window
    def exit_app(self):
        save_tasks(self.tasks)
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = ToDoApp(root)
    root.mainloop()
