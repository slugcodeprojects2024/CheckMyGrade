"""
Unit tests for CheckMyGrade Application.
Covers CRUD for students, courses, professors, grades, and login.
Includes 1000-record bulk tests with search/sort timing.
"""

import unittest
import os
import shutil
import time
import random
import string

# Adjust path so imports work when running from tests/ or project root
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from student import Student
from course import Course
from professor import Professor
from grades import Grades
from login_user import LoginUser

TEST_DATA_DIR = os.path.join(os.path.dirname(__file__), "_test_data")


def setUpModule():
    """Create a clean test data directory."""
    if os.path.exists(TEST_DATA_DIR):
        shutil.rmtree(TEST_DATA_DIR)
    os.makedirs(TEST_DATA_DIR)


def tearDownModule():
    """Remove test data directory after all tests."""
    if os.path.exists(TEST_DATA_DIR):
        shutil.rmtree(TEST_DATA_DIR)


# ═══════════════════════════════════════════════════════════════════
#  GRADES
# ═══════════════════════════════════════════════════════════════════
class TestGrades(unittest.TestCase):
    def setUp(self):
        self.g = Grades(TEST_DATA_DIR)

    def test_default_grades_loaded(self):
        self.assertTrue(len(self.g.grades) >= 13)

    def test_get_grade_for_marks(self):
        self.assertEqual(self.g.get_grade_for_marks(96), "A")
        self.assertEqual(self.g.get_grade_for_marks(50), "F")
        self.assertEqual(self.g.get_grade_for_marks(90), "A-")

    def test_add_delete_grade(self):
        self.g.add_grade("S", "S", 100, 110)
        self.assertEqual(self.g.get_grade_for_marks(105), "S")
        self.g.delete_grade("S")
        self.assertEqual(self.g.get_grade_for_marks(105), "N/A")

    def test_modify_grade(self):
        self.g.modify_grade("A", marks_min=94)
        updated = [g for g in self.g.grades if g["grade_id"] == "A"][0]
        self.assertEqual(updated["marks_min"], 94)
        # restore
        self.g.modify_grade("A", marks_min=93)

    def test_add_duplicate_raises(self):
        with self.assertRaises(ValueError):
            self.g.add_grade("A", "A", 93, 96)

    def test_delete_nonexistent_raises(self):
        with self.assertRaises(ValueError):
            self.g.delete_grade("Z")


# ═══════════════════════════════════════════════════════════════════
#  COURSES
# ═══════════════════════════════════════════════════════════════════
class TestCourse(unittest.TestCase):
    def setUp(self):
        self.c = Course(TEST_DATA_DIR)
        # ensure at least one course
        try:
            self.c.add_new_course("DATA200", "Data Science", "Intro to DS")
        except ValueError:
            pass

    def test_add_course(self):
        try:
            self.c.add_new_course("CS101", "Intro CS", "Computer Science basics")
        except ValueError:
            pass
        self.assertIsNotNone(self.c.get_course("CS101"))

    def test_delete_course(self):
        try:
            self.c.add_new_course("TEMP100", "Temp", "Temp course")
        except ValueError:
            pass
        self.c.delete_new_course("TEMP100")
        self.assertIsNone(self.c.get_course("TEMP100"))

    def test_modify_course(self):
        rec = self.c.modify_course("DATA200", course_name="Data Science Fundamentals")
        self.assertEqual(rec["course_name"], "Data Science Fundamentals")

    def test_search_courses(self):
        results = self.c.search_courses("data")
        self.assertTrue(any(r["course_id"] == "DATA200" for r in results))

    def test_sort_courses(self):
        sorted_c = self.c.sort_courses("course_id")
        ids = [c["course_id"] for c in sorted_c]
        self.assertEqual(ids, sorted(ids, key=str.lower))

    def test_add_duplicate_raises(self):
        with self.assertRaises(ValueError):
            self.c.add_new_course("DATA200", "Dup", "Dup")

    def test_delete_nonexistent_raises(self):
        with self.assertRaises(ValueError):
            self.c.delete_new_course("NONEXIST999")

    def test_add_empty_id_raises(self):
        with self.assertRaises(ValueError):
            self.c.add_new_course("", "No ID", "Fail")


# ═══════════════════════════════════════════════════════════════════
#  PROFESSORS
# ═══════════════════════════════════════════════════════════════════
class TestProfessor(unittest.TestCase):
    def setUp(self):
        self.p = Professor(TEST_DATA_DIR)
        try:
            self.p.add_new_professor("micheal@mycsu.edu", "Micheal John",
                                     "Senior Professor", "DATA200")
        except ValueError:
            pass

    def test_add_professor(self):
        self.assertIsNotNone(self.p.get_professor("micheal@mycsu.edu"))

    def test_add_professor_multiple_courses(self):
        """A professor can teach multiple courses."""
        try:
            self.p.add_new_professor("micheal@mycsu.edu", "Micheal John",
                                     "Senior Professor", "CS101")
        except ValueError:
            pass
        courses = self.p.show_course_details_by_professor("micheal@mycsu.edu")
        self.assertIn("DATA200", courses)
        self.assertIn("CS101", courses)

    def test_delete_professor_one_course(self):
        try:
            self.p.add_new_professor("temp@mycsu.edu", "Temp Prof", "Adjunct", "CS101")
        except ValueError:
            pass
        try:
            self.p.add_new_professor("temp@mycsu.edu", "Temp Prof", "Adjunct", "DATA200")
        except ValueError:
            pass
        self.p.delete_professor("temp@mycsu.edu", "CS101")
        courses = self.p.show_course_details_by_professor("temp@mycsu.edu")
        self.assertNotIn("CS101", courses)
        self.assertIn("DATA200", courses)
        # cleanup
        self.p.delete_professor("temp@mycsu.edu")

    def test_delete_professor_all(self):
        try:
            self.p.add_new_professor("temp2@mycsu.edu", "Temp2", "Adjunct", "CS101")
        except ValueError:
            pass
        self.p.delete_professor("temp2@mycsu.edu")
        self.assertIsNone(self.p.get_professor("temp2@mycsu.edu"))

    def test_modify_professor(self):
        rec = self.p.modify_professor_details("micheal@mycsu.edu", rank="Full Professor")
        self.assertEqual(rec["rank"], "Full Professor")

    def test_courses_by_professor(self):
        courses = self.p.show_course_details_by_professor("micheal@mycsu.edu")
        self.assertIn("DATA200", courses)

    def test_search_professors(self):
        results = self.p.search_professors("micheal")
        self.assertTrue(len(results) >= 1)

    def test_add_duplicate_course_raises(self):
        """Same professor + same course should raise."""
        with self.assertRaises(ValueError):
            self.p.add_new_professor("micheal@mycsu.edu", "Dup", "Dup", "DATA200")

    def test_delete_nonexistent_raises(self):
        with self.assertRaises(ValueError):
            self.p.delete_professor("nobody@nowhere.com")


# ═══════════════════════════════════════════════════════════════════
#  STUDENTS (including 1000-record bulk tests)
# ═══════════════════════════════════════════════════════════════════
class TestStudent(unittest.TestCase):
    def setUp(self):
        self.g = Grades(TEST_DATA_DIR)
        self.s = Student(TEST_DATA_DIR, grades_manager=self.g)

    def test_add_student(self):
        try:
            rec = self.s.add_new_student("sam@mycsu.edu", "Sam", "Carpenter",
                                          "DATA200", marks=96)
        except ValueError:
            rec = self.s.get_student("sam@mycsu.edu", "DATA200")[0]
        self.assertEqual(rec["first_name"], "Sam")

    def test_delete_student(self):
        try:
            self.s.add_new_student("del@mycsu.edu", "Del", "User", "DATA200", marks=70)
        except ValueError:
            pass
        self.s.delete_student("del@mycsu.edu", "DATA200")
        self.assertEqual(len(self.s.get_student("del@mycsu.edu", "DATA200")), 0)

    def test_update_student(self):
        try:
            self.s.add_new_student("upd@mycsu.edu", "Upd", "User", "DATA200", marks=80)
        except ValueError:
            pass
        rec = self.s.update_student_record("upd@mycsu.edu", "DATA200", marks=95)
        self.assertEqual(float(rec["marks"]), 95.0)
        self.assertEqual(rec["grades"], "A")

    def test_check_grades(self):
        try:
            self.s.add_new_student("grade@mycsu.edu", "G", "User", "DATA200", marks=88)
        except ValueError:
            pass
        grades = self.s.check_my_grades("grade@mycsu.edu")
        self.assertTrue(len(grades) >= 1)

    def test_check_marks(self):
        try:
            self.s.add_new_student("marks@mycsu.edu", "M", "User", "DATA200", marks=75)
        except ValueError:
            pass
        marks = self.s.check_my_marks("marks@mycsu.edu")
        self.assertTrue(len(marks) >= 1)

    def test_add_duplicate_raises(self):
        try:
            self.s.add_new_student("dup@mycsu.edu", "D", "U", "DATA200", marks=80)
        except ValueError:
            pass
        with self.assertRaises(ValueError):
            self.s.add_new_student("dup@mycsu.edu", "D", "U", "DATA200", marks=80)

    def test_delete_nonexistent_raises(self):
        with self.assertRaises(ValueError):
            self.s.delete_student("ghost@nowhere.com")


class TestStudentBulk(unittest.TestCase):
    """Bulk tests with >= 1000 records: search and sort with timing."""

    @classmethod
    def setUpClass(cls):
        """Generate 1000 student records."""
        cls.bulk_dir = os.path.join(TEST_DATA_DIR, "bulk")
        if os.path.exists(cls.bulk_dir):
            shutil.rmtree(cls.bulk_dir)
        os.makedirs(cls.bulk_dir)

        cls.g = Grades(cls.bulk_dir)
        cls.s = Student(cls.bulk_dir, grades_manager=cls.g)

        random.seed(42)
        first_names = ["Alice", "Bob", "Carol", "Dave", "Eve", "Frank",
                       "Grace", "Hank", "Ivy", "Jack", "Karen", "Leo",
                       "Mia", "Nick", "Olivia", "Pat", "Quinn", "Rose",
                       "Steve", "Tina"]
        last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones",
                      "Garcia", "Miller", "Davis", "Rodriguez", "Martinez",
                      "Anderson", "Taylor", "Thomas", "Moore", "Jackson",
                      "Martin", "Lee", "Perez", "White", "Harris"]
        courses = ["DATA200", "CS101", "MATH301", "PHYS201", "ENG100"]

        for i in range(1000):
            fn = random.choice(first_names)
            ln = random.choice(last_names)
            email = f"{fn.lower()}{ln.lower()}{i}@mycsu.edu"
            cid = random.choice(courses)
            marks = round(random.uniform(40, 100), 1)
            cls.s.add_new_student(email, fn, ln, cid, marks=marks)

        print(f"\n[Bulk Setup] Loaded {len(cls.s.students)} student records.")

    def test_bulk_record_count(self):
        self.assertGreaterEqual(len(self.s.students), 1000)

    def test_bulk_search_timing(self):
        """Search for a keyword and print elapsed time."""
        results, elapsed = self.s.search_students("alice")
        print(f"[Search] 'alice': {len(results)} results in {elapsed:.6f}s")
        self.assertTrue(len(results) > 0)

    def test_bulk_sort_by_marks_asc(self):
        sorted_list, elapsed = self.s.sort_students("marks", reverse=False)
        print(f"[Sort] marks ASC: {elapsed:.6f}s")
        marks = [float(s["marks"]) for s in sorted_list]
        self.assertEqual(marks, sorted(marks))

    def test_bulk_sort_by_marks_desc(self):
        sorted_list, elapsed = self.s.sort_students("marks", reverse=True)
        print(f"[Sort] marks DESC: {elapsed:.6f}s")
        marks = [float(s["marks"]) for s in sorted_list]
        self.assertEqual(marks, sorted(marks, reverse=True))

    def test_bulk_sort_by_email_asc(self):
        sorted_list, elapsed = self.s.sort_students("email_address", reverse=False)
        print(f"[Sort] email ASC: {elapsed:.6f}s")
        emails = [s["email_address"].lower() for s in sorted_list]
        self.assertEqual(emails, sorted(emails))

    def test_bulk_sort_by_email_desc(self):
        sorted_list, elapsed = self.s.sort_students("email_address", reverse=True)
        print(f"[Sort] email DESC: {elapsed:.6f}s")
        emails = [s["email_address"].lower() for s in sorted_list]
        self.assertEqual(emails, sorted(emails, reverse=True))

    def test_bulk_average_median(self):
        avg = self.s.average_marks_for_course("DATA200")
        med = self.s.median_marks_for_course("DATA200")
        print(f"[Stats] DATA200 – avg: {avg:.2f}, median: {med:.2f}")
        self.assertIsNotNone(avg)
        self.assertIsNotNone(med)

    def test_bulk_report_by_course(self):
        report = self.s.report_by_course("DATA200")
        self.assertTrue(len(report) > 0)


# ═══════════════════════════════════════════════════════════════════
#  LOGIN / PASSWORD ENCRYPTION
# ═══════════════════════════════════════════════════════════════════
class TestLoginUser(unittest.TestCase):
    def setUp(self):
        self.login_dir = os.path.join(TEST_DATA_DIR, "login")
        if os.path.exists(self.login_dir):
            shutil.rmtree(self.login_dir)
        os.makedirs(self.login_dir)
        self.lm = LoginUser(self.login_dir)

    def test_encrypt_decrypt(self):
        plain = "Welcome12#_"
        enc = LoginUser.encrypt_password(plain)
        self.assertNotEqual(enc, plain)
        dec = LoginUser.decrypt_password(enc)
        self.assertEqual(dec, plain)

    def test_register_and_login(self):
        self.lm.register("test@mycsu.edu", "SecretPass", "student")
        user = self.lm.login("test@mycsu.edu", "SecretPass")
        self.assertEqual(user["role"], "student")

    def test_password_stored_encrypted(self):
        self.lm.register("enc@mycsu.edu", "MyPassword", "professor")
        stored = [u for u in self.lm.users if u["user_id"] == "enc@mycsu.edu"][0]
        self.assertNotEqual(stored["password"], "MyPassword")

    def test_wrong_password_raises(self):
        self.lm.register("wrong@mycsu.edu", "RightPass", "student")
        with self.assertRaises(ValueError):
            self.lm.login("wrong@mycsu.edu", "WrongPass")

    def test_change_password(self):
        self.lm.register("chg@mycsu.edu", "OldPass", "student")
        self.lm.change_password("chg@mycsu.edu", "OldPass", "NewPass")
        user = self.lm.login("chg@mycsu.edu", "NewPass")
        self.assertEqual(user["user_id"], "chg@mycsu.edu")

    def test_register_duplicate_raises(self):
        self.lm.register("dup@mycsu.edu", "Pass", "student")
        with self.assertRaises(ValueError):
            self.lm.register("dup@mycsu.edu", "Pass2", "student")

    def test_logout(self):
        self.lm.register("out@mycsu.edu", "Pass", "student")
        self.lm.login("out@mycsu.edu", "Pass")
        self.assertIsNotNone(self.lm.get_current_user())
        self.lm.logout()
        self.assertIsNone(self.lm.get_current_user())

    def test_delete_user(self):
        self.lm.register("delme@mycsu.edu", "Pass", "student")
        self.lm.delete_user("delme@mycsu.edu")
        with self.assertRaises(ValueError):
            self.lm.login("delme@mycsu.edu", "Pass")


if __name__ == "__main__":
    unittest.main(verbosity=2)