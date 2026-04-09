# Student Database Management System

A compact student database management system built with Python, Flask, MySQL, and `pymysql`.

## Features

- 5 normalized relational tables: `departments`, `instructors`, `students`, `courses`, `enrollments`
- Referential integrity using foreign keys
- Constraints using `PRIMARY KEY`, `UNIQUE`, `CHECK`, `ENUM`, and `NOT NULL`
- Clean HTML frontend for adding and viewing records
- Simple dashboard with record counts

## Normalization

This design is close to 3NF for the requested scope:

- `departments` stores department facts only once.
- `students` and `instructors` depend on department keys instead of duplicating department names.
- `courses` references both department and instructor instead of storing repeated text values.
- `enrollments` resolves the many-to-many relationship between students and courses.

## Project Structure

```text
.
|-- app.py
|-- requirements.txt
|-- sql
|   |-- schema.sql
|   `-- seed.sql
|-- static
|   `-- styles.css
`-- templates
    |-- base.html
    `-- dashboard.html
```

## Setup

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Create the database schema in MySQL:

```sql
SOURCE sql/schema.sql;
SOURCE sql/seed.sql;
```

4. Set environment variables if your MySQL config differs from the defaults:

```powershell
$env:DB_HOST="localhost"
$env:DB_PORT="3306"
$env:DB_USER="root"
$env:DB_PASSWORD="your_password"
$env:DB_NAME="student_management_system"
```

You can also copy `.env.example` to `.env` and fill in your real MySQL password there.

5. Run the app:

```bash
python app.py
```

6. Open `http://127.0.0.1:5000`

## Notes

- The frontend is intentionally compact and includes only the necessary features.
- Foreign keys use `ON DELETE RESTRICT` so parent records cannot be removed while dependent records exist.
- If you use an older MySQL version, `CHECK` constraints may be parsed but enforced differently depending on server version.
