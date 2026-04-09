USE student_management_system;

INSERT INTO departments (department_name, office_location)
VALUES
    ('Computer Science', 'Block A - 204'),
    ('Electronics', 'Block B - 118'),
    ('Business Administration', 'Block C - 302')
ON DUPLICATE KEY UPDATE
    office_location = VALUES(office_location);

INSERT INTO instructors (department_id, first_name, last_name, email, phone, hire_date)
VALUES
    (1, 'Anita', 'Sharma', 'anita.sharma@college.edu', '+91-9811100001', '2020-07-10'),
    (1, 'Rahul', 'Verma', 'rahul.verma@college.edu', '+91-9811100002', '2019-01-15'),
    (2, 'Kiran', 'Patel', 'kiran.patel@college.edu', '+91-9811100003', '2021-08-01')
ON DUPLICATE KEY UPDATE
    phone = VALUES(phone),
    hire_date = VALUES(hire_date);

INSERT INTO students (department_id, roll_number, first_name, last_name, email, date_of_birth, admission_year)
VALUES
    (1, 'CS2024-001', 'Aarav', 'Mehta', 'aarav.mehta@student.edu', '2005-04-12', 2024),
    (1, 'CS2024-002', 'Diya', 'Nair', 'diya.nair@student.edu', '2005-08-25', 2024),
    (2, 'EC2023-014', 'Rohan', 'Gupta', 'rohan.gupta@student.edu', '2004-02-08', 2023)
ON DUPLICATE KEY UPDATE
    admission_year = VALUES(admission_year),
    email = VALUES(email);

INSERT INTO courses (department_id, instructor_id, course_code, title, credits)
VALUES
    (1, 1, 'CS301', 'Database Systems', 4),
    (1, 2, 'CS210', 'Data Structures', 4),
    (2, 3, 'EC205', 'Digital Electronics', 3)
ON DUPLICATE KEY UPDATE
    title = VALUES(title),
    credits = VALUES(credits),
    instructor_id = VALUES(instructor_id);

INSERT INTO enrollments (student_id, course_id, semester, academic_year, grade, status)
VALUES
    (1, 1, 'Fall', 2026, NULL, 'Enrolled'),
    (2, 1, 'Fall', 2026, NULL, 'Enrolled'),
    (3, 3, 'Spring', 2026, 'A', 'Completed')
ON DUPLICATE KEY UPDATE
    grade = VALUES(grade),
    status = VALUES(status);
