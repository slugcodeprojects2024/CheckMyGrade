"""
Student module for CheckMyGrade Application.
Manages student records with CSV persistence.
Includes sorting, searching, and statistical functions.
"""

import csv
import os
import time
from statistics import mean, median


class Student:
    """Manages student records (add / delete / modify / display / search / sort)."""

    FIELDNAMES = [
        "email_address", "first_name", "last_name",
        "course_id", "grades", "marks",
    ]

    def __init__(self, data_dir="data", grades_manager=None):
        self.data_dir = data_dir
        self.filepath = os.path.join(data_dir, "students.csv")
        self.students = []  # list of dicts
        self.grades_manager = grades_manager  # optional Grades instance
        self._load()

    # ── persistence ──────────────────────────────────────────────────
    def _load(self):
        if not os.path.exists(self.filepath):
            self.students = []
            self._save()
            return
        with open(self.filepath, newline="") as f:
            reader = csv.DictReader(f)
            self.students = []
            for row in reader:
                # normalise marks to float
                try:
                    row["marks"] = float(row["marks"])
                except (ValueError, KeyError):
                    row["marks"] = 0.0
                self.students.append(row)

    def _save(self):
        os.makedirs(self.data_dir, exist_ok=True)
        with open(self.filepath, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=self.FIELDNAMES)
            writer.writeheader()
            writer.writerows(self.students)

    # ── CRUD ─────────────────────────────────────────────────────────
    def display_records(self):
        """Return all student records."""
        return list(self.students)

    def get_student(self, email_address, course_id=None):
        """Return student record(s) matching email (and optionally course)."""
        results = [s for s in self.students if s["email_address"] == email_address]
        if course_id:
            results = [s for s in results if s["course_id"] == course_id]
        return results

    def add_new_student(self, email_address, first_name, last_name,
                        course_id, grades="", marks=0):
        """Add a student record. email+course must be unique; email non-empty."""
        email_address = email_address.strip()
        course_id = course_id.strip()
        if not email_address:
            raise ValueError("email_address cannot be empty.")
        if self.get_student(email_address, course_id):
            raise ValueError(
                f"Student '{email_address}' already enrolled in '{course_id}'."
            )
        marks = float(marks)
        # auto-compute letter grade from marks if grades_manager available
        if not grades and self.grades_manager:
            grades = self.grades_manager.get_grade_for_marks(marks)
        record = {
            "email_address": email_address,
            "first_name": first_name,
            "last_name": last_name,
            "course_id": course_id,
            "grades": grades,
            "marks": marks,
        }
        self.students.append(record)
        self._save()
        return record

    def delete_student(self, email_address, course_id=None):
        """Delete student record(s). If course_id given, delete only that enrollment."""
        before = len(self.students)
        if course_id:
            self.students = [
                s for s in self.students
                if not (s["email_address"] == email_address and s["course_id"] == course_id)
            ]
        else:
            self.students = [s for s in self.students if s["email_address"] != email_address]
        if len(self.students) == before:
            raise ValueError(f"Student '{email_address}' not found.")
        self._save()

    def update_student_record(self, email_address, course_id, **kwargs):
        """Update fields for a specific student+course record."""
        for s in self.students:
            if s["email_address"] == email_address and s["course_id"] == course_id:
                for key, val in kwargs.items():
                    if key in self.FIELDNAMES and key not in ("email_address", "course_id"):
                        s[key] = float(val) if key == "marks" else val
                # recompute grade if marks changed
                if "marks" in kwargs and self.grades_manager:
                    s["grades"] = self.grades_manager.get_grade_for_marks(s["marks"])
                self._save()
                return s
        raise ValueError(f"Record for '{email_address}' in '{course_id}' not found.")

    def check_my_grades(self, email_address):
        """Return all grades for a student."""
        records = self.get_student(email_address)
        return [(r["course_id"], r["grades"]) for r in records]

    def check_my_marks(self, email_address):
        """Return all marks for a student."""
        records = self.get_student(email_address)
        return [(r["course_id"], r["marks"]) for r in records]

    # ── searching (with timing) ──────────────────────────────────────
    def search_students(self, keyword):
        """Search records by keyword across name/email/course. Returns (results, time_sec)."""
        kw = keyword.lower()
        start = time.perf_counter()
        results = [
            s for s in self.students
            if kw in s["email_address"].lower()
            or kw in s["first_name"].lower()
            or kw in s["last_name"].lower()
            or kw in s["course_id"].lower()
        ]
        elapsed = time.perf_counter() - start
        return results, elapsed

    # ── sorting (with timing) ────────────────────────────────────────
    def sort_students(self, key="last_name", reverse=False):
        """Sort records by a given key. Returns (sorted_list, time_sec)."""
        start = time.perf_counter()
        if key == "marks":
            sorted_list = sorted(self.students,
                                 key=lambda s: float(s.get("marks", 0)),
                                 reverse=reverse)
        else:
            sorted_list = sorted(self.students,
                                 key=lambda s: str(s.get(key, "")).lower(),
                                 reverse=reverse)
        elapsed = time.perf_counter() - start
        return sorted_list, elapsed

    # ── statistics ───────────────────────────────────────────────────
    def average_marks_for_course(self, course_id):
        """Return the average marks for a given course."""
        marks_list = [float(s["marks"]) for s in self.students
                      if s["course_id"] == course_id]
        if not marks_list:
            return None
        return mean(marks_list)

    def median_marks_for_course(self, course_id):
        """Return the median marks for a given course."""
        marks_list = [float(s["marks"]) for s in self.students
                      if s["course_id"] == course_id]
        if not marks_list:
            return None
        return median(marks_list)

    # ── reports ──────────────────────────────────────────────────────
    def report_by_course(self, course_id):
        """Grade report for a specific course."""
        return [s for s in self.students if s["course_id"] == course_id]

    def report_by_student(self, email_address):
        """Grade report for a specific student."""
        return self.get_student(email_address)

    def report_by_professor(self, professor_obj, professor_id):
        """Grade report for courses taught by a given professor."""
        course_ids = professor_obj.show_course_details_by_professor(professor_id)
        return [s for s in self.students if s["course_id"] in course_ids]