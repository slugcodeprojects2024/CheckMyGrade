"""
Grades module for CheckMyGrade Application.
Manages grade definitions (letter grade, marks range) and grade report generation.
"""

import csv
import os

DEFAULT_GRADES = [
    {"grade_id": "A+", "grade": "A+", "marks_min": 97, "marks_max": 100},
    {"grade_id": "A",  "grade": "A",  "marks_min": 93, "marks_max": 96},
    {"grade_id": "A-", "grade": "A-", "marks_min": 90, "marks_max": 92},
    {"grade_id": "B+", "grade": "B+", "marks_min": 87, "marks_max": 89},
    {"grade_id": "B",  "grade": "B",  "marks_min": 83, "marks_max": 86},
    {"grade_id": "B-", "grade": "B-", "marks_min": 80, "marks_max": 82},
    {"grade_id": "C+", "grade": "C+", "marks_min": 77, "marks_max": 79},
    {"grade_id": "C",  "grade": "C",  "marks_min": 73, "marks_max": 76},
    {"grade_id": "C-", "grade": "C-", "marks_min": 70, "marks_max": 72},
    {"grade_id": "D+", "grade": "D+", "marks_min": 67, "marks_max": 69},
    {"grade_id": "D",  "grade": "D",  "marks_min": 63, "marks_max": 66},
    {"grade_id": "D-", "grade": "D-", "marks_min": 60, "marks_max": 62},
    {"grade_id": "F",  "grade": "F",  "marks_min": 0,  "marks_max": 59},
]


class Grades:
    """Manages grade scale definitions and grade report generation."""

    FIELDNAMES = ["grade_id", "grade", "marks_min", "marks_max"]

    def __init__(self, data_dir="data"):
        self.data_dir = data_dir
        self.filepath = os.path.join(data_dir, "grades.csv")
        self.grades = []  # list of dicts
        self._load()

    # ── persistence ──────────────────────────────────────────────────
    def _load(self):
        """Load grades from CSV. If file missing, seed with defaults."""
        if not os.path.exists(self.filepath):
            self.grades = [dict(g) for g in DEFAULT_GRADES]
            self._save()
            return
        with open(self.filepath, newline="") as f:
            reader = csv.DictReader(f)
            self.grades = []
            for row in reader:
                row["marks_min"] = int(row["marks_min"])
                row["marks_max"] = int(row["marks_max"])
                self.grades.append(row)

    def _save(self):
        """Persist current grades list to CSV."""
        os.makedirs(self.data_dir, exist_ok=True)
        with open(self.filepath, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=self.FIELDNAMES)
            writer.writeheader()
            writer.writerows(self.grades)

    # ── CRUD ─────────────────────────────────────────────────────────
    def display_grade_report(self):
        """Return all grade definitions as a list of dicts."""
        return list(self.grades)

    def get_grade_for_marks(self, marks):
        """Return the letter grade for a given numeric marks value."""
        marks = float(marks)
        for g in self.grades:
            if g["marks_min"] <= marks <= g["marks_max"]:
                return g["grade"]
        return "N/A"

    def add_grade(self, grade_id, grade, marks_min, marks_max):
        """Add a new grade definition. grade_id must be unique and not null."""
        if not grade_id:
            raise ValueError("grade_id cannot be empty.")
        if any(g["grade_id"] == grade_id for g in self.grades):
            raise ValueError(f"Grade '{grade_id}' already exists.")
        self.grades.append({
            "grade_id": grade_id,
            "grade": grade,
            "marks_min": int(marks_min),
            "marks_max": int(marks_max),
        })
        self._save()

    def delete_grade(self, grade_id):
        """Delete a grade definition by grade_id."""
        before = len(self.grades)
        self.grades = [g for g in self.grades if g["grade_id"] != grade_id]
        if len(self.grades) == before:
            raise ValueError(f"Grade '{grade_id}' not found.")
        self._save()

    def modify_grade(self, grade_id, **kwargs):
        """Modify fields of an existing grade definition."""
        for g in self.grades:
            if g["grade_id"] == grade_id:
                for key, val in kwargs.items():
                    if key in self.FIELDNAMES and key != "grade_id":
                        g[key] = int(val) if key.startswith("marks_") else val
                self._save()
                return g
        raise ValueError(f"Grade '{grade_id}' not found.")
