"""
Professor module for CheckMyGrade Application.
Manages professor records with CSV persistence.
"""

import csv
import os


class Professor:
    """Manages professor records (add / delete / modify / display)."""

    FIELDNAMES = ["professor_id", "professor_name", "rank", "course_id"]

    def __init__(self, data_dir="data"):
        self.data_dir = data_dir
        self.filepath = os.path.join(data_dir, "professors.csv")
        self.professors = []
        self._load()

    # ── persistence ──────────────────────────────────────────────────
    def _load(self):
        if not os.path.exists(self.filepath):
            self.professors = []
            self._save()
            return
        with open(self.filepath, newline="") as f:
            self.professors = list(csv.DictReader(f))

    def _save(self):
        os.makedirs(self.data_dir, exist_ok=True)
        with open(self.filepath, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=self.FIELDNAMES)
            writer.writeheader()
            writer.writerows(self.professors)

    # ── CRUD ─────────────────────────────────────────────────────────
    def professors_details(self):
        """Return all professors."""
        return list(self.professors)

    def get_professor(self, professor_id, course_id=None):
        """Return professor record(s). If course_id given, match that specific assignment."""
        results = [p for p in self.professors if p["professor_id"] == professor_id]
        if course_id:
            results = [p for p in results if p["course_id"] == course_id]
        return results if results else None

    def add_new_professor(self, professor_id, professor_name, rank, course_id):
        """Add a professor-course assignment. professor_id + course_id must be unique."""
        professor_id = professor_id.strip()
        course_id = course_id.strip()
        if not professor_id:
            raise ValueError("professor_id cannot be empty.")
        if self.get_professor(professor_id, course_id):
            raise ValueError(f"Professor '{professor_id}' already assigned to '{course_id}'.")
        record = {
            "professor_id": professor_id,
            "professor_name": professor_name.strip(),
            "rank": rank.strip(),
            "course_id": course_id,
        }
        self.professors.append(record)
        self._save()
        return record

    def delete_professor(self, professor_id, course_id=None):
        """Delete professor record(s). If course_id given, delete only that assignment."""
        professor_id = professor_id.strip()
        if course_id:
            course_id = course_id.strip()
        before = len(self.professors)
        if course_id:
            self.professors = [
                p for p in self.professors
                if not (p["professor_id"] == professor_id and p["course_id"] == course_id)
            ]
        else:
            self.professors = [p for p in self.professors if p["professor_id"] != professor_id]
        if len(self.professors) == before:
            raise ValueError(f"Professor '{professor_id}' not found.")
        self._save()

    def modify_professor_details(self, professor_id, filter_course_id=None, **kwargs):
        """Update fields of an existing professor. If filter_course_id given, update that specific record."""
        for p in self.professors:
            if p["professor_id"] == professor_id:
                if filter_course_id and p["course_id"] != filter_course_id:
                    continue
                for key, val in kwargs.items():
                    if key in self.FIELDNAMES and key != "professor_id":
                        p[key] = val
                self._save()
                return p
        raise ValueError(f"Professor '{professor_id}' not found.")

    def show_course_details_by_professor(self, professor_id):
        """Return all course_ids taught by a professor."""
        return [p["course_id"] for p in self.professors
                if p["professor_id"] == professor_id]

    def display_grouped(self):
        """Return professors grouped by ID: {id: {name, rank, courses[]}}."""
        grouped = {}
        for p in self.professors:
            pid = p["professor_id"]
            if pid not in grouped:
                grouped[pid] = {
                    "professor_id": pid,
                    "professor_name": p["professor_name"],
                    "rank": p["rank"],
                    "courses": [],
                }
            grouped[pid]["courses"].append(p["course_id"])
        return grouped

    def update_all_records(self, professor_id, **kwargs):
        """Update name or rank across ALL rows for a professor."""
        found = False
        for p in self.professors:
            if p["professor_id"] == professor_id:
                found = True
                for key, val in kwargs.items():
                    if key in ("professor_name", "rank"):
                        p[key] = val
        if not found:
            raise ValueError(f"Professor '{professor_id}' not found.")
        self._save()

    # ── search / sort ────────────────────────────────────────────────
    def search_professors(self, keyword):
        kw = keyword.lower()
        return [p for p in self.professors
                if kw in p["professor_id"].lower()
                or kw in p["professor_name"].lower()
                or kw in p["course_id"].lower()]

    def sort_professors(self, key="professor_name", reverse=False):
        return sorted(self.professors, key=lambda p: p.get(key, "").lower(), reverse=reverse)