# Student Learning Portal (SLP)

A desktop-based Student Learning Portal developed using **Python, PyQt6 and PostgreSQL**. The project brings together the PROG211 Object-Oriented Programming 1 application and the DCOMP 114 Database Systems backend.

## Project overview

The Student Learning Portal provides separate workspaces for three user roles:

- **Students:** access courses, learning materials, assignments, submissions, results, notifications and profile information.
- **Lecturers:** manage assigned courses, learning materials and assignments; review student submissions; record results and feedback.
- **Administrators:** manage student and lecturer records, departments, courses, academic terms, enrolments, user accounts, announcements and notifications.

## Main technologies

- Python
- PyQt6
- PostgreSQL
- psycopg2
- Git and GitHub

## Repository structure

```text
SLP/
├── assets/                 # Application images and supporting assets
├── database/
│   ├── physical_model/     # Physical ERD
│   ├── sql/                # PostgreSQL scripts
│   ├── testing/            # Database test evidence and results
│   └── README.md           # Database setup and documentation
├── scripts/                # Development and setup scripts
├── services/               # Authentication and database service functions
├── ui/                     # PyQt6 login and role dashboards
├── database.py             # PostgreSQL connection configuration
├── main.py                 # Application entry point
├── requirements.txt        # Python dependencies
└── README.md               # Project overview and application setup
```

## Application setup

1. Install Python and PostgreSQL.
2. Clone or download this repository.
3. Create and activate a Python virtual environment.
4. Install the dependencies listed in `requirements.txt`. If the file is not present, install the required packages used by the project, including `PyQt6` and `psycopg2-binary`.
5. Create the PostgreSQL database and load its schema and sample data using the instructions in [`database/README.md`](database/README.md).
6. Configure the local database connection in `database.py` or the project's local environment configuration.
7. Start the application:

```bash
python main.py
```

## Object-Oriented Programming 1 application

The application uses PyQt6 to provide a graphical desktop interface. The interface is organized into login and role-specific dashboard modules. Shared dashboard behaviour is provided through a common dashboard base class, while authentication and database operations are separated into service modules.

The application communicates with PostgreSQL through `database.py` and `psycopg2`. Authentication is handled by `services/auth_services.py`, and dashboard data operations are handled by `services/dashboard_service.py`.

## Database Systems component

The PostgreSQL backend stores user accounts, role profiles, departments, academic terms, courses, enrolments, learning materials, assignments, submissions, results, announcements and notifications.

The database directory contains the physical model, schema creation script, sample data, SQL queries, advanced database features and testing scripts. See [`database/README.md`](database/README.md) for the exact database setup sequence.

## Security

- Do not commit database passwords, API keys or other credentials.
- Do not commit plain-text user passwords or private student information.
- Keep local configuration and secrets outside version control.
- Use parameterized SQL queries when interacting with PostgreSQL.
- Only include demonstration data approved for the project.

## Group information

**Group members:** [Add all group member names]

**Database Systems lecturer:** Sheik Umar Kanu

**OOP 1 lecturer:** Amandus Benjamin Coker

---

This README describes the project repository. Confirm that the folder names, dependency file and setup instructions match the final version uploaded to GitHub.
