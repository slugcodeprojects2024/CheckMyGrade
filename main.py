"""
CheckMyGrade Console Application
Main entry point – provides a text-menu interface that delegates
all work to the business-logic classes.
"""

from student import Student
from course import Course
from professor import Professor
from grades import Grades
from login_user import LoginUser

DATA_DIR = "data"


class CheckMyGradeApp:
    """Console controller – thin layer over the domain classes."""

    def __init__(self, data_dir=DATA_DIR):
        self.grades_mgr = Grades(data_dir)
        self.course_mgr = Course(data_dir)
        self.prof_mgr = Professor(data_dir)
        self.student_mgr = Student(data_dir, grades_manager=self.grades_mgr)
        self.login_mgr = LoginUser(data_dir)

    # ══════════════════════════════════════════════════════════════════
    #  MENUS
    # ══════════════════════════════════════════════════════════════════
    def run(self):
        """Top-level loop."""
        while True:
            print("\n╔══════════════════════════════════════╗")
            print("║     CheckMyGrade Application         ║")
            print("╠══════════════════════════════════════╣")
            print("║  1. Register                         ║")
            print("║  2. Login                            ║")
            print("║  3. Exit                             ║")
            print("╚══════════════════════════════════════╝")
            choice = input("Select option: ").strip()
            if choice == "1":
                self._register()
            elif choice == "2":
                self._login()
            elif choice == "3":
                print("Goodbye!")
                break
            else:
                print("Invalid option.")

    # ── auth ─────────────────────────────────────────────────────────
    def _register(self):
        uid = input("Email (user id): ").strip()
        pwd = input("Password: ").strip()
        role = input("Role (student/professor): ").strip().lower() or "student"
        try:
            self.login_mgr.register(uid, pwd, role)
            print(f"Registered '{uid}' successfully.")
        except ValueError as e:
            print(f"Error: {e}")

    def _login(self):
        uid = input("Email (user id): ").strip()
        pwd = input("Password: ").strip()
        try:
            user = self.login_mgr.login(uid, pwd)
            print(f"Welcome, {user['user_id']}! (role: {user['role']})")
            self._main_menu()
            self.login_mgr.logout()
        except ValueError as e:
            print(f"Login failed: {e}")

    # ── role helper ────────────────────────────────────────────────
    def _is_professor(self):
        user = self.login_mgr.get_current_user()
        return user and user.get("role") == "professor"

    def _current_uid(self):
        user = self.login_mgr.get_current_user()
        return user["user_id"] if user else None

    # ── main menu (post-login) ───────────────────────────────────────
    def _main_menu(self):
        while True:
            prof = self._is_professor()
            print("\n── Main Menu ──────────────────────────")
            if prof:
                print("  1. Student Management")
                print("  2. Course Management")
                print("  3. Professor Management")
                print("  4. Grade Scale Management")
                print("  5. Reports & Statistics")
                print("  6. Change Password")
                print("  7. Logout")
            else:
                print("  1. Check My Grades")
                print("  2. Check My Marks")
                print("  3. Search Students")
                print("  4. Sort Students")
                print("  5. Reports & Statistics")
                print("  6. Change Password")
                print("  7. Logout")
            choice = input("Select option: ").strip()
            if prof:
                if   choice == "1": self._student_menu()
                elif choice == "2": self._course_menu()
                elif choice == "3": self._professor_menu()
                elif choice == "4": self._grade_menu()
                elif choice == "5": self._reports_menu()
                elif choice == "6": self._change_password()
                elif choice == "7": break
                else: print("Invalid option.")
            else:
                if   choice == "1": self._student_check_grades()
                elif choice == "2": self._student_check_marks()
                elif choice == "3": self._student_search()
                elif choice == "4": self._student_sort()
                elif choice == "5": self._reports_menu()
                elif choice == "6": self._change_password()
                elif choice == "7": break
                else: print("Invalid option.")

    # ── student menu ─────────────────────────────────────────────────
    def _student_menu(self):
        while True:
            print("\n── Student Management ─────────────────")
            print("  1. Display All Students")
            print("  2. Add Student")
            print("  3. Delete Student")
            print("  4. Update Student Record")
            print("  5. Check My Grades")
            print("  6. Check My Marks")
            print("  7. Search Students")
            print("  8. Sort Students")
            print("  9. Back")
            c = input("Select option: ").strip()
            if c == "1":
                for s in self.student_mgr.display_records():
                    print(s)
            elif c == "2":
                email = input("Email: ").strip()
                fn = input("First name: ").strip()
                ln = input("Last name: ").strip()
                while True:
                    try:
                        cid = input("Course ID (e.g. DATA200): ").strip()
                        marks = input("Marks (e.g. 96): ").strip()
                        rec = self.student_mgr.add_new_student(email, fn, ln, cid, marks=marks)
                        print(f"Added: {rec}")
                    except ValueError as e:
                        print(f"Error: {e}")
                    another = input("Add another course for this student? (y/n): ").strip().lower()
                    if another != "y":
                        break
            elif c == "3":
                try:
                    email = input("Email to delete: ").strip()
                    cid = input("Course ID (blank = all): ").strip() or None
                    self.student_mgr.delete_student(email, cid)
                    print("Deleted.")
                except ValueError as e:
                    print(f"Error: {e}")
            elif c == "4":
                try:
                    email = input("Email: ").strip()
                    cid = input("Course ID: ").strip()
                    print("  What to update?")
                    print("    1. Marks")
                    print("    2. First name")
                    print("    3. Last name")
                    field_choice = input("  Select (1/2/3): ").strip()
                    if field_choice == "1":
                        val = input("New marks (single number, e.g. 95): ").strip()
                        rec = self.student_mgr.update_student_record(email, cid, marks=val)
                    elif field_choice == "2":
                        val = input("New first name: ").strip()
                        rec = self.student_mgr.update_student_record(email, cid, first_name=val)
                    elif field_choice == "3":
                        val = input("New last name: ").strip()
                        rec = self.student_mgr.update_student_record(email, cid, last_name=val)
                    else:
                        print("Invalid choice.")
                        continue
                    print(f"Updated: {rec}")
                except ValueError as e:
                    print(f"Error: {e}")
            elif c == "5":
                email = input("Email: ").strip()
                print(self.student_mgr.check_my_grades(email))
            elif c == "6":
                email = input("Email: ").strip()
                print(self.student_mgr.check_my_marks(email))
            elif c == "7":
                kw = input("Search keyword: ").strip()
                results, elapsed = self.student_mgr.search_students(kw)
                for r in results:
                    print(r)
                print(f"Search time: {elapsed:.6f} seconds ({len(results)} results)")
            elif c == "8":
                key = input("Sort by (email_address/last_name/marks): ").strip() or "last_name"
                order = input("Descending? (y/n): ").strip().lower() == "y"
                results, elapsed = self.student_mgr.sort_students(key, reverse=order)
                for r in results:
                    print(r)
                print(f"Sort time: {elapsed:.6f} seconds")
            elif c == "9":
                break

    # ── course menu ──────────────────────────────────────────────────
    def _course_menu(self):
        while True:
            print("\n── Course Management ──────────────────")
            print("  1. Display All Courses")
            print("  2. Add Course")
            print("  3. Delete Course")
            print("  4. Modify Course")
            print("  5. Back")
            c = input("Select option: ").strip()
            if c == "1":
                for course in self.course_mgr.display_courses():
                    print(course)
            elif c == "2":
                try:
                    cid = input("Course ID: ").strip()
                    name = input("Course name: ").strip()
                    desc = input("Description: ").strip()
                    rec = self.course_mgr.add_new_course(cid, name, desc)
                    print(f"Added: {rec}")
                except ValueError as e:
                    print(f"Error: {e}")
            elif c == "3":
                try:
                    cid = input("Course ID to delete: ").strip()
                    self.course_mgr.delete_new_course(cid)
                    print("Deleted.")
                except ValueError as e:
                    print(f"Error: {e}")
            elif c == "4":
                try:
                    cid = input("Course ID: ").strip()
                    field = input("Field (course_name/description): ").strip()
                    val = input("New value: ").strip()
                    rec = self.course_mgr.modify_course(cid, **{field: val})
                    print(f"Updated: {rec}")
                except ValueError as e:
                    print(f"Error: {e}")
            elif c == "5":
                break

    # ── professor menu ───────────────────────────────────────────────
    def _professor_menu(self):
        while True:
            print("\n── Professor Management ───────────────")
            print("  1. Display All Professors")
            print("  2. Add Professor")
            print("  3. Delete Professor")
            print("  4. Modify Professor")
            print("  5. Courses by Professor")
            print("  6. Back")
            c = input("Select option: ").strip()
            if c == "1":
                grouped = self.prof_mgr.display_grouped()
                if not grouped:
                    print("No professors found.")
                else:
                    for pid, info in grouped.items():
                        print(f"  {info['professor_name']} ({pid})")
                        print(f"    Rank: {info['rank']}")
                        print(f"    Courses: {', '.join(info['courses'])}")
            elif c == "2":
                pid = input("Professor email/ID: ").strip()
                name = input("Name: ").strip()
                rank = input("Rank: ").strip()
                while True:
                    try:
                        cid = input("Course ID (e.g. DATA200): ").strip()
                        rec = self.prof_mgr.add_new_professor(pid, name, rank, cid)
                        print(f"Added: {rec}")
                    except ValueError as e:
                        print(f"Error: {e}")
                    another = input("Add another course for this professor? (y/n): ").strip().lower()
                    if another != "y":
                        break
            elif c == "3":
                try:
                    pid = input("Professor ID to delete: ").strip()
                    cid = input("Course ID (blank = remove from all courses): ").strip() or None
                    self.prof_mgr.delete_professor(pid, cid)
                    print("Deleted.")
                except ValueError as e:
                    print(f"Error: {e}")
            elif c == "4":
                pid = input("Professor ID: ").strip()
                records = self.prof_mgr.get_professor(pid)
                if not records:
                    print(f"Professor '{pid}' not found.")
                    continue
                info = self.prof_mgr.display_grouped().get(pid)
                print(f"\n  {info['professor_name']} ({pid})")
                print(f"  Rank: {info['rank']}")
                print(f"  Courses: {', '.join(info['courses'])}")
                print("\n  What to modify?")
                print("    1. Edit Name")
                print("    2. Edit Rank")
                print("    3. Add Course")
                print("    4. Remove Course")
                print("    5. Cancel")
                mc = input("  Select (1-5): ").strip()
                try:
                    if mc == "1":
                        val = input("New name: ").strip()
                        self.prof_mgr.update_all_records(pid, professor_name=val)
                        print(f"Name updated to '{val}' for all records.")
                    elif mc == "2":
                        val = input("New rank: ").strip()
                        self.prof_mgr.update_all_records(pid, rank=val)
                        print(f"Rank updated to '{val}' for all records.")
                    elif mc == "3":
                        cid = input("Course ID to add: ").strip()
                        self.prof_mgr.add_new_professor(
                            pid, info["professor_name"], info["rank"], cid
                        )
                        print(f"Added course '{cid}'.")
                    elif mc == "4":
                        if len(info["courses"]) == 1:
                            print("Cannot remove the only course. Use Delete Professor instead.")
                        else:
                            print(f"  Current courses: {', '.join(info['courses'])}")
                            cid = input("Course ID to remove: ").strip()
                            self.prof_mgr.delete_professor(pid, cid)
                            print(f"Removed course '{cid}'.")
                    elif mc == "5":
                        pass
                except ValueError as e:
                    print(f"Error: {e}")
            elif c == "5":
                pid = input("Professor ID: ").strip()
                courses = self.prof_mgr.show_course_details_by_professor(pid)
                if courses:
                    print(f"Courses taught by {pid}: {', '.join(courses)}")
                else:
                    print(f"No courses found for professor '{pid}'.")
            elif c == "6":
                break

    # ── grade scale menu ─────────────────────────────────────────────
    def _grade_menu(self):
        while True:
            print("\n── Grade Scale Management ─────────────")
            print("  1. Display Grade Scale")
            print("  2. Add Grade")
            print("  3. Delete Grade")
            print("  4. Modify Grade")
            print("  5. Back")
            c = input("Select option: ").strip()
            if c == "1":
                for g in self.grades_mgr.display_grade_report():
                    print(g)
            elif c == "2":
                try:
                    gid = input("Grade ID (e.g. A+): ").strip()
                    grade = input("Grade letter: ").strip()
                    lo = input("Marks min: ").strip()
                    hi = input("Marks max: ").strip()
                    self.grades_mgr.add_grade(gid, grade, lo, hi)
                    print("Added.")
                except ValueError as e:
                    print(f"Error: {e}")
            elif c == "3":
                try:
                    gid = input("Grade ID to delete: ").strip()
                    self.grades_mgr.delete_grade(gid)
                    print("Deleted.")
                except ValueError as e:
                    print(f"Error: {e}")
            elif c == "4":
                try:
                    gid = input("Grade ID: ").strip()
                    field = input("Field (grade/marks_min/marks_max): ").strip()
                    val = input("New value: ").strip()
                    self.grades_mgr.modify_grade(gid, **{field: val})
                    print("Modified.")
                except ValueError as e:
                    print(f"Error: {e}")
            elif c == "5":
                break

    # ── reports & statistics ─────────────────────────────────────────
    def _reports_menu(self):
        while True:
            print("\n── Reports & Statistics ───────────────")
            print("  1. Report by Course")
            print("  2. Report by Student")
            print("  3. Report by Professor")
            print("  4. Course Average & Median")
            print("  5. Back")
            c = input("Select option: ").strip()
            if c == "1":
                cid = input("Course ID: ").strip()
                report = self.student_mgr.report_by_course(cid)
                if not report:
                    print(f"No student records found for course '{cid}'.")
                else:
                    for r in report:
                        print(r)
                    print(f"({len(report)} total records)")
            elif c == "2":
                email = input("Student email: ").strip()
                report = self.student_mgr.report_by_student(email)
                if not report:
                    print(f"No records found for student '{email}'.")
                else:
                    for r in report:
                        print(r)
            elif c == "3":
                pid = input("Professor ID: ").strip()
                courses = self.prof_mgr.show_course_details_by_professor(pid)
                if not courses:
                    print(f"No courses found for professor '{pid}'.")
                else:
                    print(f"Courses taught by {pid}: {', '.join(courses)}")
                    report = self.student_mgr.report_by_professor(self.prof_mgr, pid)
                    if not report:
                        print("No student records found for these courses yet.")
                    else:
                        for r in report:
                            print(r)
                        print(f"({len(report)} total records)")
            elif c == "4":
                cid = input("Course ID: ").strip()
                avg = self.student_mgr.average_marks_for_course(cid)
                med = self.student_mgr.median_marks_for_course(cid)
                if avg is None:
                    print(f"No student data found for course '{cid}'.")
                else:
                    print(f"Average: {avg:.2f}  |  Median: {med:.1f}")
            elif c == "5":
                break

    # ── change password ──────────────────────────────────────────────
    def _change_password(self):
        user = self.login_mgr.get_current_user()
        if not user:
            print("Not logged in.")
            return
        old = input("Current password: ").strip()
        new = input("New password: ").strip()
        try:
            self.login_mgr.change_password(user["user_id"], old, new)
            print("Password changed.")
        except ValueError as e:
            print(f"Error: {e}")

    # ── student-role limited views ───────────────────────────────────
    def _student_check_grades(self):
        uid = self._current_uid()
        grades = self.student_mgr.check_my_grades(uid)
        if not grades:
            print("No grades found.")
        else:
            print(f"\nGrades for {uid}:")
            for course, grade in grades:
                print(f"  {course}: {grade}")

    def _student_check_marks(self):
        uid = self._current_uid()
        marks = self.student_mgr.check_my_marks(uid)
        if not marks:
            print("No marks found.")
        else:
            print(f"\nMarks for {uid}:")
            for course, mark in marks:
                print(f"  {course}: {mark}")

    def _student_search(self):
        kw = input("Search keyword: ").strip()
        results, elapsed = self.student_mgr.search_students(kw)
        for r in results:
            print(r)
        print(f"Search time: {elapsed:.6f} seconds ({len(results)} results)")

    def _student_sort(self):
        key = input("Sort by (email_address/last_name/marks): ").strip() or "last_name"
        order = input("Descending? (y/n): ").strip().lower() == "y"
        results, elapsed = self.student_mgr.sort_students(key, reverse=order)
        for r in results:
            print(r)
        print(f"Sort time: {elapsed:.6f} seconds")


if __name__ == "__main__":
    app = CheckMyGradeApp()
    app.run()