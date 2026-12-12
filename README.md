# Todo Site — Django Task Management Platform

A full-stack task management application built with **Django** and **Django REST Framework**.

Todo Site helps users organize their daily tasks, manage categories, set priorities and reminders, and track their progress through a clean and responsive interface. It also provides a RESTful API for programmatic access to the application.

---

## Features

### User Authentication
- Custom user model with phone-number-based authentication.
- User registration and login.
- Password management and password reset functionality.
- User-specific data and access control.

### Task Management
- Create, update, view, and delete tasks.
- Set task priorities (Low, Medium, High).
- Mark tasks as completed or pending.
- Set reminder dates and times.
- Track task creation and modification timestamps.
- Automatically track task completion time.

### Category Management
- Create and manage personal task categories.
- Edit and delete categories.
- Organize tasks by category.
- User-specific category management.

### Task Filtering
- Filter tasks by completion status.
- Filter tasks by category and priority.
- Filter tasks using date-based criteria.
- Quickly organize and find relevant tasks.

### REST API
- Separate API application built with Django REST Framework.
- JWT-based authentication.
- User-specific API access and permissions.
- Task and category serialization.
- API pagination.
- Search and ordering capabilities.

### User Interface
- Responsive and user-friendly design.
- Persian (RTL) interface.
- Jalali date support.
- Custom HTML and CSS styling.
- No Bootstrap dependency.

---

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Django | Backend framework |
| Django REST Framework | REST API development |
| Simple JWT | API authentication |
| SQLite | Development database |
| HTML5 | Frontend structure |
| CSS3 | Styling and responsive design |
| Pipenv | Dependency management |
| Git & GitHub | Version control |

---

## Project Structure

```text
Todo-Site/
│
├── accounts/          # User authentication and account management
│
├── api/               # REST API, serializers, views and pagination
│
├── config/            # Django project configuration
│
├── core/              # Tasks, categories and main application logic
│
├── static/
│   └── css/           # Custom stylesheets
│
├── templates/         # Shared templates (if applicable)
│
├── manage.py
├── Pipfile
├── Pipfile.lock
├── .gitignore
└── README.md
```

---

## Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/HosseinTigerCoder/Todo-Site.git
cd Todo-Site
```

### 2. Install Pipenv

```bash
pip install pipenv
```

### 3. Install dependencies

```bash
pipenv install
```

### 4. Activate the virtual environment

```bash
pipenv shell
```

### 5. Configure environment variables

Create a `.env` file in the project root:

```env
DJANGO_SECRET_KEY=your-secret-key
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost
```

**Important:** Never commit your `.env` file or expose your Django secret key.

### 6. Apply database migrations

```bash
python manage.py migrate
```

### 7. Create a superuser

```bash
python manage.py createsuperuser
```

### 8. Run the development server

```bash
python manage.py runserver
```

Open the application:

```text
http://127.0.0.1:8000/
```

---

## Running Tests

The project includes automated tests for its main application components.

Run the complete test suite:

```bash
python manage.py test
```

To run tests for individual applications:

```bash
python manage.py test accounts
python manage.py test core
python manage.py test api
```

**Latest test result:**

- 61 automated tests passed.
- No Django system-check issues.

---

## API

The project includes a separate REST API application built with Django REST Framework.

API capabilities include:

- JWT authentication.
- Task and category management.
- User-based data isolation.
- Filtering, searching and ordering.
- Pagination.
- Permission-controlled access.

The API is designed to work alongside the traditional Django views, sharing the same application models and database.

---

## Project Goals

This project was developed to strengthen practical backend development skills, with a focus on:

- Django application architecture.
- Custom authentication and authorization.
- Database modeling and ORM.
- REST API development.
- Automated testing.
- Secure handling of environment variables.
- Git and version control.

---

## Author

**Hossein**

Aspiring Django Backend Developer

GitHub: [@HosseinTigerCoder](https://github.com/HosseinTigerCoder)

---

*Built with Python and Django.*