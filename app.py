import os
from contextlib import closing
from datetime import datetime

import pymysql
from flask import Flask, flash, redirect, render_template, request, url_for
from pymysql.cursors import DictCursor


def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "student-db-secret")
    app.config["DB_HOST"] = os.getenv("DB_HOST", "localhost")
    app.config["DB_PORT"] = int(os.getenv("DB_PORT", "3306"))
    app.config["DB_USER"] = os.getenv("DB_USER", "root")
    app.config["DB_PASSWORD"] = os.getenv("DB_PASSWORD", "root")
    app.config["DB_NAME"] = os.getenv("DB_NAME", "student_management_system")

    def get_connection():
        return pymysql.connect(
            host=app.config["DB_HOST"],
            port=app.config["DB_PORT"],
            user=app.config["DB_USER"],
            password=app.config["DB_PASSWORD"],
            database=app.config["DB_NAME"],
            cursorclass=DictCursor,
            autocommit=False,
        )

    def fetch_all(query, params=None):
        with closing(get_connection()) as connection:
            with connection.cursor() as cursor:
                cursor.execute(query, params or ())
                return cursor.fetchall()

    def fetch_one(query, params=None):
        with closing(get_connection()) as connection:
            with connection.cursor() as cursor:
                cursor.execute(query, params or ())
                return cursor.fetchone()

    def execute_write(query, params=None):
        with closing(get_connection()) as connection:
            with connection.cursor() as cursor:
                cursor.execute(query, params or ())
            connection.commit()

    def load_reference_data():
        return {
            "departments": fetch_all(
                "SELECT department_id, department_name FROM departments ORDER BY department_name"
            ),
            "instructors": fetch_all(
                """
                SELECT instructor_id, CONCAT(first_name, ' ', last_name) AS full_name
                FROM instructors
                ORDER BY first_name, last_name
                """
            ),
            "students": fetch_all(
                """
                SELECT student_id, roll_number, CONCAT(first_name, ' ', last_name) AS full_name
                FROM students
                ORDER BY first_name, last_name
                """
            ),
            "courses": fetch_all(
                "SELECT course_id, course_code, title FROM courses ORDER BY course_code"
            ),
        }

    def parse_int(value, field_name):
        try:
            return int(value)
        except (TypeError, ValueError):
            raise ValueError(f"{field_name} must be a valid number.")

    @app.route("/")
    def dashboard():
        stats = {
            "students": fetch_one("SELECT COUNT(*) AS total FROM students")["total"],
            "instructors": fetch_one("SELECT COUNT(*) AS total FROM instructors")["total"],
            "courses": fetch_one("SELECT COUNT(*) AS total FROM courses")["total"],
            "enrollments": fetch_one("SELECT COUNT(*) AS total FROM enrollments")["total"],
        }

        departments = fetch_all(
            """
            SELECT department_id, department_name, office_location
            FROM departments
            ORDER BY department_name
            """
        )
        instructors = fetch_all(
            """
            SELECT i.instructor_id, i.first_name, i.last_name, i.email, i.hire_date,
                   d.department_name
            FROM instructors i
            INNER JOIN departments d ON d.department_id = i.department_id
            ORDER BY i.first_name, i.last_name
            """
        )
        students = fetch_all(
            """
            SELECT s.student_id, s.roll_number, s.first_name, s.last_name, s.email,
                   s.admission_year, d.department_name
            FROM students s
            INNER JOIN departments d ON d.department_id = s.department_id
            ORDER BY s.roll_number
            """
        )
        courses = fetch_all(
            """
            SELECT c.course_id, c.course_code, c.title, c.credits,
                   d.department_name,
                   CONCAT(i.first_name, ' ', i.last_name) AS instructor_name
            FROM courses c
            INNER JOIN departments d ON d.department_id = c.department_id
            INNER JOIN instructors i ON i.instructor_id = c.instructor_id
            ORDER BY c.course_code
            """
        )
        enrollments = fetch_all(
            """
            SELECT e.enrollment_id,
                   CONCAT(s.first_name, ' ', s.last_name) AS student_name,
                   s.roll_number,
                   c.course_code,
                   c.title,
                   e.semester,
                   e.academic_year,
                   e.status,
                   e.grade
            FROM enrollments e
            INNER JOIN students s ON s.student_id = e.student_id
            INNER JOIN courses c ON c.course_id = e.course_id
            ORDER BY e.academic_year DESC, e.semester, s.roll_number
            """
        )

        return render_template(
            "dashboard.html",
            stats=stats,
            departments=departments,
            instructors=instructors,
            students=students,
            courses=courses,
            enrollments=enrollments,
            refs=load_reference_data(),
            current_year=datetime.now().year,
        )

    @app.post("/departments")
    def add_department():
        department_name = request.form.get("department_name", "").strip()
        office_location = request.form.get("office_location", "").strip()

        if not department_name:
            flash("Department name is required.", "error")
            return redirect(url_for("dashboard"))

        try:
            execute_write(
                """
                INSERT INTO departments (department_name, office_location)
                VALUES (%s, %s)
                """,
                (department_name, office_location or None),
            )
            flash("Department added successfully.", "success")
        except pymysql.MySQLError as exc:
            flash(f"Could not add department: {exc}", "error")

        return redirect(url_for("dashboard"))

    @app.post("/instructors")
    def add_instructor():
        first_name = request.form.get("first_name", "").strip()
        last_name = request.form.get("last_name", "").strip()
        email = request.form.get("email", "").strip()
        phone = request.form.get("phone", "").strip()
        hire_date = request.form.get("hire_date", "").strip()

        try:
            department_id = parse_int(request.form.get("department_id"), "Department")
        except ValueError as exc:
            flash(str(exc), "error")
            return redirect(url_for("dashboard"))

        if not all([first_name, last_name, email, hire_date]):
            flash("Instructor first name, last name, email, and hire date are required.", "error")
            return redirect(url_for("dashboard"))

        try:
            execute_write(
                """
                INSERT INTO instructors (
                    department_id, first_name, last_name, email, phone, hire_date
                )
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (department_id, first_name, last_name, email, phone or None, hire_date),
            )
            flash("Instructor added successfully.", "success")
        except pymysql.MySQLError as exc:
            flash(f"Could not add instructor: {exc}", "error")

        return redirect(url_for("dashboard"))

    @app.post("/students")
    def add_student():
        roll_number = request.form.get("roll_number", "").strip()
        first_name = request.form.get("first_name", "").strip()
        last_name = request.form.get("last_name", "").strip()
        email = request.form.get("email", "").strip()
        date_of_birth = request.form.get("date_of_birth", "").strip()

        try:
            department_id = parse_int(request.form.get("department_id"), "Department")
            admission_year = parse_int(request.form.get("admission_year"), "Admission year")
        except ValueError as exc:
            flash(str(exc), "error")
            return redirect(url_for("dashboard"))

        if not all([roll_number, first_name, last_name, email, date_of_birth]):
            flash("All student identity fields are required.", "error")
            return redirect(url_for("dashboard"))

        try:
            execute_write(
                """
                INSERT INTO students (
                    department_id, roll_number, first_name, last_name, email,
                    date_of_birth, admission_year
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    department_id,
                    roll_number,
                    first_name,
                    last_name,
                    email,
                    date_of_birth,
                    admission_year,
                ),
            )
            flash("Student added successfully.", "success")
        except pymysql.MySQLError as exc:
            flash(f"Could not add student: {exc}", "error")

        return redirect(url_for("dashboard"))

    @app.post("/courses")
    def add_course():
        course_code = request.form.get("course_code", "").strip()
        title = request.form.get("title", "").strip()

        try:
            department_id = parse_int(request.form.get("department_id"), "Department")
            instructor_id = parse_int(request.form.get("instructor_id"), "Instructor")
            credits = parse_int(request.form.get("credits"), "Credits")
        except ValueError as exc:
            flash(str(exc), "error")
            return redirect(url_for("dashboard"))

        if not all([course_code, title]):
            flash("Course code and title are required.", "error")
            return redirect(url_for("dashboard"))

        try:
            execute_write(
                """
                INSERT INTO courses (
                    department_id, instructor_id, course_code, title, credits
                )
                VALUES (%s, %s, %s, %s, %s)
                """,
                (department_id, instructor_id, course_code, title, credits),
            )
            flash("Course added successfully.", "success")
        except pymysql.MySQLError as exc:
            flash(f"Could not add course: {exc}", "error")

        return redirect(url_for("dashboard"))

    @app.post("/enrollments")
    def add_enrollment():
        semester = request.form.get("semester", "").strip()
        grade = request.form.get("grade", "").strip() or None
        status = request.form.get("status", "").strip()

        try:
            student_id = parse_int(request.form.get("student_id"), "Student")
            course_id = parse_int(request.form.get("course_id"), "Course")
            academic_year = parse_int(request.form.get("academic_year"), "Academic year")
        except ValueError as exc:
            flash(str(exc), "error")
            return redirect(url_for("dashboard"))

        if not all([semester, status]):
            flash("Semester and status are required for an enrollment.", "error")
            return redirect(url_for("dashboard"))

        try:
            execute_write(
                """
                INSERT INTO enrollments (
                    student_id, course_id, semester, academic_year, grade, status
                )
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (student_id, course_id, semester, academic_year, grade, status),
            )
            flash("Enrollment recorded successfully.", "success")
        except pymysql.MySQLError as exc:
            flash(f"Could not record enrollment: {exc}", "error")

        return redirect(url_for("dashboard"))

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
