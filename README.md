# 🚨 ResQ Command

ResQ Command is an offline-capable Flask emergency operations platform built for secure incident management, role-based workflows, and mission control.

## ✨ Features

- 🔐 Role-based access control with administrator and operational roles
- 🛡️ Secure login with bcrypt password hashing and account lockout
- 🚑 Incident, team, resource, shelter, vehicle, hospital, and notice management
- 📋 Audit logging and login history tracking
- 🌐 Self-contained UI with no CDN dependencies
- ⚡ Seed data for rapid local setup and testing

## 🚀 Quick Start

### 📌 Prerequisites

- Python 3.11+ or compatible Python 3.x runtime
- MySQL Community Edition (or compatible MySQL/MariaDB)
- Git and a terminal

### 🛠️ Setup

1. Clone the repository.
2. Create and activate a Python virtual environment.
3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Copy `.env.example` to `.env` and configure:
   - `SECRET_KEY`
   - `DATABASE_URL`

5. Create the MySQL database and user, then run the seed script:

```bash
python seed.py
```

6. Start the app:

```bash
python run.py
```

7. Open `http://127.0.0.1:5000` in your browser.

## 🔑 Default Credentials

After running `seed.py`, use the seeded administrator account:

- Username: `Rishi`
- Password: `rishi@157505`

> If the database already exists, `seed.py` will create the `Rishi` user only when it is missing.

## ☁️ Deployment

For production, use a WSGI server and HTTPS. Example:

```bash
gunicorn --workers 3 --bind unix:/run/resq-command.sock run:app
```

Use `deployment/nginx.conf` as a starting point and enable secure cookie settings behind TLS.

## 📁 Project Structure

- `app/` - Flask application package
  - `models.py` - database models and relationships
  - `routes/` - blueprint routes for auth, main UI, and operations
  - `services.py` - audit and helper services
  - `templates/` - Jinja2 templates
  - `static/` - local CSS, JS, and assets
- `seed.py` - initializes the database and inserts seed data
- `run.py` - application entry point
- `README.md` - project documentation

## 🛡️ Security Notes

- 🔒 Passwords are stored as bcrypt hashes
- 🧾 CSRF tokens protect form submissions
- ⛔ Five failed login attempts lock an account for 15 minutes
- 📅 Session permanence and audit logging are enabled

## � Author

- Rishi Mohan Jha

## �📎 Notes

The app is designed to run without external API calls. For offline map usage, provide local tiles in `app/static/tiles/{z}/{x}/{y}.png` when deploying with Leaflet or another map renderer.
