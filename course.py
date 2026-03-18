"""
Course module for CheckMyGrade Application.
Manages course records with CSV persistence.
"""

import csv
import os


class Course:
    """Manages course records (add / delete / modify / display)."""

    FIELDNAMES = ["course_id", "course_name", "description"]

    def __init__(self, data_dir="data"):
        self.data_dir = data_dir
        self.filepath = os.path.join(data_dir, "courses.csv")
        self.courses = []  # list of dicts
        self._load()

    # ── persistence ──────────────────────────────────────────────────
    def _load(self):
        if not os.path.exists(self.filepath):
            self.courses = []
            self._save()
            return
        with open(self.filepath, newline="") as f:
            self.courses = list(csv.DictReader(f))

    def _save(self):
        os.makedirs(self.data_dir, exist_ok=True)
        with open(self.filepath, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=self.FIELDNAMES)
            writer.writeheader()
            writer.writerows(self.courses)

    # ── CRUD ─────────────────────────────────────────────────────────
    def display_courses(self):
        """Return all courses."""
        return list(self.courses)

    def get_course(self, course_id):
        """Return a single course by ID, or None."""
        for c in self.courses:
            if c["course_id"] == course_id:
                return dict(c)
        return None

    def add_new_course(self, course_id, course_name, description=""):
        """Add a course. course_id must be unique and non-empty."""
        if not course_id:
            raise ValueError("course_id cannot be empty.")
        if self.get_course(course_id):
            raise ValueError(f"Course '{course_id}' already exists.")
        record = {
            "course_id": course_id,
            "course_name": course_name,
            "description": description,
        }
        self.courses.append(record)
        self._save()
        return record

    def delete_new_course(self, course_id):
        """Delete a course by course_id."""
        before = len(self.courses)
        self.courses = [c for c in self.courses if c["course_id"] != course_id]
        if len(self.courses) == before:
            raise ValueError(f"Course '{course_id}' not found.")
        self._save()

    def modify_course(self, course_id, **kwargs):
        """Update fields of an existing course."""
        for c in self.courses:
            if c["course_id"] == course_id:
                for key, val in kwargs.items():
                    if key in self.FIELDNAMES and key != "course_id":
                        c[key] = val
                self._save()
                return c
        raise ValueError(f"Course '{course_id}' not found.")

    # ── search / sort ────────────────────────────────────────────────
    def search_courses(self, keyword):
        """Return courses whose name or id contains keyword (case-insensitive)."""
        kw = keyword.lower()
        return [c for c in self.courses
                if kw in c["course_id"].lower() or kw in c["course_name"].lower()]

    def sort_courses(self, key="course_id", reverse=False):
        """Return courses sorted by the given key."""
        return sorted(self.courses, key=lambda c: c.get(key, "").lower(), reverse=reverse)
