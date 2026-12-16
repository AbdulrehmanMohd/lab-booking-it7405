# Lab Equipment Booking System (IT7405 Project)

Django 5.2 + MongoDB (django-mongodb-backend) + Bootstrap 5.

Features: manage equipment, make bookings (with clash detection), approve/reject/cancel bookings, Django admin.

## Quick start
```bash
python -m venv venv
# Windows:  venv\Scripts\activate      Mac/Linux:  source venv/bin/activate
pip install -r requirements.txt
# MongoDB must be running locally (or set MONGODB_URI to an Atlas connection string)
python manage.py migrate
python manage.py seed_data --bookings 300
python manage.py runserver
```
Open http://127.0.0.1:8000/ and log in with `staff` / `Staff12345!` or `student` / `Student12345!`.

See the Word README and report for full instructions and screenshots.
