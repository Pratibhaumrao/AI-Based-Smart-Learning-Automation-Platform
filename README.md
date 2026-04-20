# 🧠 SmartLearn AI — Django Learning Platform

An AI-powered smart learning platform built with **Django + Bootstrap 5**.

## 🚀 Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run migrations
python manage.py makemigrations
python manage.py migrate

# 3. Seed sample data (courses, quizzes, users)
python manage.py seed_data

# 4. Start the server
python manage.py runserver
```

Then open **http://127.0.0.1:8000**

## 🔑 Demo Accounts

| Role    | Username  | Password    |
|---------|-----------|-------------|
| Admin   | admin     | admin123    |
| Teacher | teacher   | teacher123  |
| Student | student   | student123  |

## 📦 Features

- **Student**: Enroll in courses, take quizzes, track progress, earn certificates, give feedback
- **Teacher**: Manage courses, view student feedback and ratings
- **Admin**: Full user management, course oversight, analytics reports with charts

## 🏗️ Project Structure

```
smartlearn/
├── manage.py
├── requirements.txt
├── smartlearn/          # Django config
│   ├── settings.py
│   └── urls.py
└── learning/            # Main app
    ├── models.py        # User, Course, Enrollment, Quiz, Certificate, etc.
    ├── views.py         # All view logic
    ├── urls.py          # URL routing
    ├── forms.py         # Forms
    ├── admin.py         # Django admin
    ├── templates/       # HTML templates (Bootstrap 5)
    └── management/      # seed_data command
```
