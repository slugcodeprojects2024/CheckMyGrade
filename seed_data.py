"""
Seed script for CheckMyGrade Application.
Pre-populates CSV files with realistic sample data.

Run:  python seed_data.py
Re-seed:  rm -rf data && python seed_data.py
"""

import os
import shutil
from student import Student
from course import Course
from professor import Professor
from grades import Grades
from login_user import LoginUser

DATA_DIR = "data"


def seed():
    # Wipe and recreate for a clean seed
    if os.path.exists(DATA_DIR):
        shutil.rmtree(DATA_DIR)
    os.makedirs(DATA_DIR)

    # ── Grades ───────────────────────────────────────────────────────
    grades_mgr = Grades(DATA_DIR)
    print(f"  Grades: {len(grades_mgr.grades)} grade definitions loaded.")

    # ── Courses (8 courses) ──────────────────────────────────────────
    course_mgr = Course(DATA_DIR)
    courses = [
        ("DATA200", "Data Science",              "Provides insight about DS and Python"),
        ("DATA220", "Data Structures",           "Arrays, linked lists, trees, and graphs"),
        ("DATA240", "Database Management",       "SQL, NoSQL, and relational design"),
        ("CS101",   "Intro to Computer Science", "Fundamentals of programming and CS"),
        ("CS201",   "Object-Oriented Programming","OOP principles in Java and Python"),
        ("MATH201", "Linear Algebra",            "Vectors, matrices, and linear transformations"),
        ("MATH210", "Statistics",                "Probability, distributions, and hypothesis testing"),
        ("ENG100",  "Technical Writing",         "Writing for science and technology audiences"),
    ]
    for cid, name, desc in courses:
        try:
            course_mgr.add_new_course(cid, name, desc)
        except ValueError:
            pass
    print(f"  Courses: {len(course_mgr.courses)} records.")

    # ── Professors (6 professors, most teach 2-3 courses) ────────────
    prof_mgr = Professor(DATA_DIR)
    professor_assignments = [
        # (email, name, rank, course_id)
        # Lab spec example
        ("micheal@mycsu.edu",  "Micheal John",     "Senior Professor",    "DATA200"),
        ("micheal@mycsu.edu",  "Micheal John",     "Senior Professor",    "DATA220"),
        ("micheal@mycsu.edu",  "Micheal John",     "Senior Professor",    "DATA240"),
        # Sarah teaches stats and linear algebra
        ("sarah@mycsu.edu",    "Sarah Williams",   "Associate Professor", "MATH201"),
        ("sarah@mycsu.edu",    "Sarah Williams",   "Associate Professor", "MATH210"),
        # James teaches CS courses
        ("james@mycsu.edu",    "James Chen",       "Assistant Professor", "CS101"),
        ("james@mycsu.edu",    "James Chen",       "Assistant Professor", "CS201"),
        # Linda teaches writing and a CS course
        ("linda@mycsu.edu",    "Linda Martinez",   "Senior Professor",    "ENG100"),
        ("linda@mycsu.edu",    "Linda Martinez",   "Senior Professor",    "CS101"),
        # Robert is newer, one course
        ("robert@mycsu.edu",   "Robert Kim",       "Adjunct",             "DATA200"),
        # Patricia teaches stats
        ("patricia@mycsu.edu", "Patricia Nguyen",  "Associate Professor", "MATH210"),
        ("patricia@mycsu.edu", "Patricia Nguyen",  "Associate Professor", "DATA240"),
    ]
    for pid, name, rank, cid in professor_assignments:
        try:
            prof_mgr.add_new_professor(pid, name, rank, cid)
        except ValueError:
            pass
    print(f"  Professors: {len(prof_mgr.professors)} records ({len(set(p[0] for p in professor_assignments))} unique professors).")

    # ── Students (30 students, many in multiple courses) ─────────────
    student_mgr = Student(DATA_DIR, grades_manager=grades_mgr)
    students = [
        # email, first, last, course, marks
        # --- DATA200 ---
        ("sam@mycsu.edu",        "Sam",      "Carpenter",   "DATA200", 96),
        ("alice@mycsu.edu",      "Alice",    "Johnson",     "DATA200", 88),
        ("bob@mycsu.edu",        "Bob",      "Smith",       "DATA200", 72),
        ("carol@mycsu.edu",      "Carol",    "Davis",       "DATA200", 91),
        ("dave@mycsu.edu",       "Dave",     "Wilson",      "DATA200", 65),
        ("rachel@mycsu.edu",     "Rachel",   "Green",       "DATA200", 83),
        ("tom@mycsu.edu",        "Tom",      "Hardy",       "DATA200", 77),
        ("uma@mycsu.edu",        "Uma",      "Patel",       "DATA200", 94),
        # --- DATA220 ---
        ("eve@mycsu.edu",        "Eve",      "Brown",       "DATA220", 83),
        ("frank@mycsu.edu",      "Frank",    "Taylor",      "DATA220", 77),
        ("grace@mycsu.edu",      "Grace",    "Anderson",    "DATA220", 95),
        ("hank@mycsu.edu",       "Hank",     "Thomas",      "DATA220", 58),
        ("sam@mycsu.edu",        "Sam",      "Carpenter",   "DATA220", 89),
        ("wendy@mycsu.edu",      "Wendy",    "Brooks",      "DATA220", 71),
        # --- DATA240 ---
        ("alice@mycsu.edu",      "Alice",    "Johnson",     "DATA240", 85),
        ("victor@mycsu.edu",     "Victor",   "Reyes",       "DATA240", 92),
        ("wendy@mycsu.edu",      "Wendy",    "Brooks",      "DATA240", 68),
        ("xavier@mycsu.edu",     "Xavier",   "Cruz",        "DATA240", 78),
        # --- CS101 ---
        ("ivy@mycsu.edu",        "Ivy",      "Jackson",     "CS101",   90),
        ("jack@mycsu.edu",       "Jack",     "White",       "CS101",   84),
        ("karen@mycsu.edu",      "Karen",    "Harris",      "CS101",   69),
        ("leo@mycsu.edu",        "Leo",      "Martin",      "CS101",   73),
        ("sam@mycsu.edu",        "Sam",      "Carpenter",   "CS101",   87),
        ("yuki@mycsu.edu",       "Yuki",     "Tanaka",      "CS101",   91),
        ("zara@mycsu.edu",       "Zara",     "Ali",         "CS101",   82),
        # --- CS201 ---
        ("ivy@mycsu.edu",        "Ivy",      "Jackson",     "CS201",   88),
        ("jack@mycsu.edu",       "Jack",     "White",       "CS201",   79),
        ("yuki@mycsu.edu",       "Yuki",     "Tanaka",      "CS201",   93),
        ("grace@mycsu.edu",      "Grace",    "Anderson",    "CS201",   86),
        # --- MATH201 ---
        ("mia@mycsu.edu",        "Mia",      "Garcia",      "MATH201", 97),
        ("nick@mycsu.edu",       "Nick",     "Rodriguez",   "MATH201", 81),
        ("olivia@mycsu.edu",     "Olivia",   "Lee",         "MATH201", 62),
        ("alice@mycsu.edu",      "Alice",    "Johnson",     "MATH201", 79),
        ("dave@mycsu.edu",       "Dave",     "Wilson",      "MATH201", 55),
        ("quinn@mycsu.edu",      "Quinn",    "Foster",      "MATH201", 88),
        # --- MATH210 ---
        ("mia@mycsu.edu",        "Mia",      "Garcia",      "MATH210", 93),
        ("nick@mycsu.edu",       "Nick",     "Rodriguez",   "MATH210", 76),
        ("quinn@mycsu.edu",      "Quinn",    "Foster",      "MATH210", 84),
        ("rachel@mycsu.edu",     "Rachel",   "Green",       "MATH210", 91),
        ("tom@mycsu.edu",        "Tom",      "Hardy",       "MATH210", 67),
        # --- ENG100 ---
        ("olivia@mycsu.edu",     "Olivia",   "Lee",         "ENG100",  85),
        ("bob@mycsu.edu",        "Bob",      "Smith",       "ENG100",  78),
        ("carol@mycsu.edu",      "Carol",    "Davis",       "ENG100",  92),
        ("zara@mycsu.edu",       "Zara",     "Ali",         "ENG100",  88),
        ("xavier@mycsu.edu",     "Xavier",   "Cruz",        "ENG100",  74),
        ("frank@mycsu.edu",      "Frank",    "Taylor",      "ENG100",  81),
    ]
    for email, fn, ln, cid, marks in students:
        try:
            student_mgr.add_new_student(email, fn, ln, cid, marks=marks)
        except ValueError:
            pass

    unique_students = len(set(s[0] for s in students))
    print(f"  Students: {len(student_mgr.students)} enrollment records ({unique_students} unique students).")

    # ── Login Users (all professors + a selection of students) ───────
    login_mgr = LoginUser(DATA_DIR)
    users = [
        # Professors
        ("micheal@mycsu.edu",   "AQpass",       "professor"),
        ("sarah@mycsu.edu",     "SarahPass",    "professor"),
        ("james@mycsu.edu",     "JamesPass",    "professor"),
        ("linda@mycsu.edu",     "LindaPass",    "professor"),
        ("robert@mycsu.edu",    "RobertPass",   "professor"),
        ("patricia@mycsu.edu",  "PatriciaPass", "professor"),
        # Students
        ("sam@mycsu.edu",       "SamPass",      "student"),
        ("alice@mycsu.edu",     "AlicePass",    "student"),
        ("bob@mycsu.edu",       "BobPass",      "student"),
        ("carol@mycsu.edu",     "CarolPass",    "student"),
        ("dave@mycsu.edu",      "DavePass",     "student"),
        ("eve@mycsu.edu",       "EvePass",      "student"),
        ("frank@mycsu.edu",     "FrankPass",    "student"),
        ("grace@mycsu.edu",     "GracePass",    "student"),
        ("hank@mycsu.edu",      "HankPass",     "student"),
        ("ivy@mycsu.edu",       "IvyPass",      "student"),
        ("jack@mycsu.edu",      "JackPass",     "student"),
        ("karen@mycsu.edu",     "KarenPass",    "student"),
        ("leo@mycsu.edu",       "LeoPass",      "student"),
        ("mia@mycsu.edu",       "MiaPass",      "student"),
        ("nick@mycsu.edu",      "NickPass",     "student"),
        ("olivia@mycsu.edu",    "OliviaPass",   "student"),
        ("quinn@mycsu.edu",     "QuinnPass",    "student"),
        ("rachel@mycsu.edu",    "RachelPass",   "student"),
        ("tom@mycsu.edu",       "TomPass",      "student"),
        ("uma@mycsu.edu",       "UmaPass",      "student"),
        ("victor@mycsu.edu",    "VictorPass",   "student"),
        ("wendy@mycsu.edu",     "WendyPass",    "student"),
        ("xavier@mycsu.edu",    "XavierPass",   "student"),
        ("yuki@mycsu.edu",      "YukiPass",     "student"),
        ("zara@mycsu.edu",      "ZaraPass",     "student"),
    ]
    for uid, pwd, role in users:
        try:
            login_mgr.register(uid, pwd, role)
        except ValueError:
            pass
    print(f"  Login users: {len(login_mgr.users)} records.")

    # ── Summary ──────────────────────────────────────────────────────
    print(f"\nSeed complete. CSV files written to: {os.path.abspath(DATA_DIR)}")
    print("\nSample logins:")
    print("  Professor:  micheal@mycsu.edu  / AQpass    (teaches DATA200, DATA220, DATA240)")
    print("  Professor:  james@mycsu.edu    / JamesPass (teaches CS101, CS201)")
    print("  Student:    sam@mycsu.edu      / SamPass   (enrolled in DATA200, DATA220, CS101)")
    print("  Student:    alice@mycsu.edu    / AlicePass (enrolled in DATA200, DATA240, MATH201)")


if __name__ == "__main__":
    print("Seeding CheckMyGrade data...\n")
    seed()