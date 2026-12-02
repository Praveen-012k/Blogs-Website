# Blogs Website

A multi-user blog web app built with Flask. Users can register, log in, write blog posts with a rich text editor, and comment on posts. Only the admin can edit or delete posts.

Live demo: https://blogs-v6en.onrender.com

## Features
- User registration and login with hashed passwords (Werkzeug)
- Create blog posts with a rich text editor (CKEditor)
- Comment on posts (login required)
- Admin-only edit and delete of posts
- User avatars with Gravatar
- Responsive layout with Bootstrap 5

## Tech used
- Python, Flask
- Flask-SQLAlchemy (database), Flask-Login (sessions), Flask-WTF (forms)
- Flask-CKEditor, Flask-Gravatar, Bootstrap-Flask
- Deployed on Render (PostgreSQL via environment variable)

## Run it locally
1. Clone the repo and install the packages: pip install -r requirements.txt
2. Set environment variables: SECRET_KEY (any random string) and DB_URL (your database URL, e.g. sqlite:///posts.db)
3. Run: python main.py
4. Open http://localhost:5002
