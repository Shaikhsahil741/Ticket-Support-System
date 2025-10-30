# Ticket Support System

A Django web app for managing support tickets. Users can create tickets, track updates, and reply. Admins can manage all tickets, change statuses, and view activity logs.

- User registration, login, and password reset
- Raise tickets with title, description, category, priority, and attachments
- Ticket status: Open, In Progress, Closed
- Conversation thread for replies
- Admin dashboard to manage tickets with filters
- In-app notifications
- Activity logs for ticket actions
- Role-based access control

## Setup

Clone the project

Install dependencies:

pip install Django==5.2.7

Apply migrations:
python manage.py migrate

Create a superuser:
python manage.py createsuperuser

Run the server:
python manage.py runserver

Open http://127.0.0.1:8000/ in your browser.
