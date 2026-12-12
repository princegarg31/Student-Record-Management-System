"""
Student Record Management System
Beginner-level Python project using Tkinter and JSON file handling.

Run:
    python main.py

No third-party packages are required. Python 3 with Tkinter is needed.
"""

import json
import os
import tkinter as tk
from tkinter import ttk, messagebox

DATA_FILE = "students.json"


class StudentRecordApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Student Record Management System")
        self.root.geometry("900x600")
        self.root.minsize(760, 500)

        self.students = []
        self.selected_roll = None
        self.load_records()
        self.build_interface()
        self.refresh_table()

    def load_records(self):
        """Load saved student records from the JSON file."""
        if not os.path.exists(DATA_FILE):
            self.students = []
            return
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as file:
                data = json.load(file)
            self.students = data if isinstance(data, list) else []
        except (json.JSONDecodeError, OSError):
            self.students = []
            messagebox.showwarning(
                "Data file issue",
                "The saved data file could not be read. A new record list will be used."
            )

    def save_records(self):
        """Save all student records to the JSON file."""
        try:
            with open(DATA_FILE, "w", encoding="utf-8") as file:
                json.dump(self.students, file, indent=4, ensure_ascii=False)
        except OSError as error:
            messagebox.showerror("Save error", f"Could not save records:\n{error}")

    def build_interface(self):
        heading = ttk.Label(
            self.root,
            text="Student Record Management System",
            font=("Arial", 19, "bold")
        )
        heading.pack(pady=(15, 10))

        form = ttk.LabelFrame(self.root, text="Student Details", padding=12)
        form.pack(fill="x", padx=18, pady=8)

        ttk.Label(form, text="Roll Number:").grid(row=0, column=0, sticky="w", padx=5, pady=6)
        self.roll_entry = ttk.Entry(form, width=25)
        self.roll_entry.grid(row=0, column=1, padx=5, pady=6, sticky="ew")

        ttk.Label(form, text="Student Name:").grid(row=0, column=2, sticky="w", padx=5, pady=6)
        self.name_entry = ttk.Entry(form, width=30)
        self.name_entry.grid(row=0, column=3, padx=5, pady=6, sticky="ew")

        ttk.Label(form, text="Course/Class:").grid(row=1, column=0, sticky="w", padx=5, pady=6)
        self.course_entry = ttk.Entry(form, width=25)
        self.course_entry.grid(row=1, column=1, padx=5, pady=6, sticky="ew")

        ttk.Label(form, text="Marks (0-100):").grid(row=1, column=2, sticky="w", padx=5, pady=6)
        self.marks_entry = ttk.Entry(form, width=30)
        self.marks_entry.grid(row=1, column=3, padx=5, pady=6, sticky="ew")

        for column in (1, 3):
            form.columnconfigure(column, weight=1)

        buttons = ttk.Frame(self.root)
        buttons.pack(fill="x", padx=18, pady=5)

        ttk.Button(buttons, text="Add Student", command=self.add_student).pack(side="left", padx=4)
        ttk.Button(buttons, text="Update Selected", command=self.update_student).pack(side="left", padx=4)
        ttk.Button(buttons, text="Delete Selected", command=self.delete_student).pack(side="left", padx=4)
        ttk.Button(buttons, text="Clear Fields", command=self.clear_fields).pack(side="left", padx=4)

        search_frame = ttk.Frame(self.root)
        search_frame.pack(fill="x", padx=18, pady=(10, 5))
        ttk.Label(search_frame, text="Search by roll number or name:").pack(side="left", padx=(0, 8))
        self.search_entry = ttk.Entry(search_frame, width=30)
        self.search_entry.pack(side="left")
        ttk.Button(search_frame, text="Search", command=self.search_student).pack(side="left", padx=5)
        ttk.Button(search_frame, text="Show All", command=self.refresh_table).pack(side="left", padx=5)

        table_frame = ttk.Frame(self.root)
        table_frame.pack(fill="both", expand=True, padx=18, pady=8)

        columns = ("roll", "name", "course", "marks", "grade")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=13)
        headings = {
            "roll": "Roll Number",
            "name": "Student Name",
            "course": "Course/Class",
            "marks": "Marks",
            "grade": "Grade"
        }
        widths = {"roll": 130, "name": 230, "course": 170, "marks": 100, "grade": 100}
        for column in columns:
            self.tree.heading(column, text=headings[column])
            self.tree.column(column, width=widths[column], anchor="center")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.tree.bind("<<TreeviewSelect>>", self.on_row_select)

        self.status_label = ttk.Label(self.root, text="Ready", anchor="w")
        self.status_label.pack(fill="x", padx=20, pady=(0, 10))

    @staticmethod
    def calculate_grade(marks):
        if marks >= 90:
            return "A+"
        if marks >= 80:
            return "A"
        if marks >= 70:
            return "B"
        if marks >= 60:
            return "C"
        if marks >= 50:
            return "D"
        return "Needs Improvement"

    def get_form_data(self):
        roll = self.roll_entry.get().strip()
        name = self.name_entry.get().strip()
        course = self.course_entry.get().strip()
        marks_text = self.marks_entry.get().strip()

        if not roll or not name or not course or not marks_text:
            messagebox.showwarning("Missing information", "Please fill in all four fields.")
            return None

        try:
            marks = float(marks_text)
        except ValueError:
            messagebox.showwarning("Invalid marks", "Marks must be a number from 0 to 100.")
            return None

        if not 0 <= marks <= 100:
            messagebox.showwarning("Invalid marks", "Marks must be between 0 and 100.")
            return None

        return {
            "roll": roll,
            "name": name,
            "course": course,
            "marks": marks,
            "grade": self.calculate_grade(marks)
        }

    def add_student(self):
        record = self.get_form_data()
        if record is None:
            return
        if any(student["roll"].casefold() == record["roll"].casefold() for student in self.students):
            messagebox.showerror("Duplicate roll number", "This roll number already exists.")
            return
        self.students.append(record)
        self.save_records()
        self.refresh_table()
        self.clear_fields()
        self.status_label.config(text="Student record added successfully.")

    def update_student(self):
        if self.selected_roll is None:
            messagebox.showinfo("Select a record", "Please select a student record from the table.")
            return
        record = self.get_form_data()
        if record is None:
            return

        for student in self.students:
            if student["roll"] == self.selected_roll:
                if record["roll"] != self.selected_roll and any(
                    item["roll"].casefold() == record["roll"].casefold()
                    for item in self.students
                ):
                    messagebox.showerror("Duplicate roll number", "That roll number is already in use.")
                    return
                student.update(record)
                break

        self.save_records()
        self.refresh_table()
        self.clear_fields()
        self.status_label.config(text="Student record updated successfully.")

    def delete_student(self):
        if self.selected_roll is None:
            messagebox.showinfo("Select a record", "Please select a student record from the table.")
            return
        confirm = messagebox.askyesno("Confirm delete", "Delete the selected student record?")
        if not confirm:
            return
        self.students = [s for s in self.students if s["roll"] != self.selected_roll]
        self.save_records()
        self.refresh_table()
        self.clear_fields()
        self.status_label.config(text="Student record deleted.")

    def search_student(self):
        query = self.search_entry.get().strip().casefold()
        if not query:
            messagebox.showinfo("Search", "Enter a roll number or student name.")
            return
        matches = [
            s for s in self.students
            if query in s["roll"].casefold() or query in s["name"].casefold()
        ]
        self.populate_table(matches)
        self.status_label.config(text=f"{len(matches)} matching record(s) found.")

    def refresh_table(self):
        self.populate_table(self.students)
        self.status_label.config(text=f"Total student records: {len(self.students)}")

    def populate_table(self, records):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for student in records:
            marks = student.get("marks", "")
            marks_display = f"{marks:g}" if isinstance(marks, (int, float)) else str(marks)
            self.tree.insert(
                "", "end",
                values=(
                    student.get("roll", ""),
                    student.get("name", ""),
                    student.get("course", ""),
                    marks_display,
                    student.get("grade", "")
                )
            )

    def on_row_select(self, _event):
        selection = self.tree.selection()
        if not selection:
            return
        values = self.tree.item(selection[0], "values")
        self.clear_fields(reset_selection=False)
        self.roll_entry.insert(0, values[0])
        self.name_entry.insert(0, values[1])
        self.course_entry.insert(0, values[2])
        self.marks_entry.insert(0, values[3])
        self.selected_roll = values[0]

    def clear_fields(self, reset_selection=True):
        for entry in (self.roll_entry, self.name_entry, self.course_entry, self.marks_entry):
            entry.delete(0, tk.END)
        if reset_selection:
            self.selected_roll = None
            for item in self.tree.selection():
                self.tree.selection_remove(item)


if __name__ == "__main__":
    root = tk.Tk()
    app = StudentRecordApp(root)
    root.mainloop()
