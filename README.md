# 💸 ExpenseFlow — Production SaaS Expense Tracker

<div align="center">

![ExpenseFlow](https://img.shields.io/badge/ExpenseFlow-v1.0-6366f1?style=for-the-badge&logo=python)
![Flask](https://img.shields.io/badge/Flask-3.1-black?style=for-the-badge&logo=flask)
![Python](https://img.shields.io/badge/Python-3.11+-blue?style=for-the-badge&logo=python)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0-red?style=for-the-badge)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

**A full-stack, production-grade Expense Tracker SaaS built with Flask, SQLAlchemy, and a premium dark-mode UI.**

[Live Demo](#) • [API Docs](#api-documentation) • [Docker Setup](#docker-deployment)

</div>

---

## 🌟 Overview

ExpenseFlow is a resume-worthy, portfolio-ready **SaaS expense management platform** designed to showcase professional full-stack and backend engineering skills. It demonstrates:

- **Clean architecture** with Flask Blueprints and a dedicated service layer
- **REST API** with JWT authentication for mobile/third-party clients
- **Modern UI** with glassmorphism, dark/light modes, and animated Chart.js dashboards
- **Production patterns**: logging, rate limiting, CSRF protection, bcrypt hashing
- **Database design**: normalized schema with foreign keys, indexes, and constraints

---

## ✨ Features

### Authentication
- ✅ User registration with validation
- ✅ bcrypt password hashing
- ✅ Flask-Login session auth (web) + JWT tokens (API)
- ✅ Remember me (30-day cookie)
- ✅ Forgot password UI
- ✅ Rate-limited login (20 req/min)

### Expense Management
- ✅ Add / Edit / Delete expenses
- ✅ 8 built-in categories with icons and colors
- ✅ Search, filter by category / date / payment method
- ✅ Sort by date, amount, or title (asc/desc)
- ✅ Pagination (15 per page)
- ✅ Notes and recurring expense flag
- ✅ CSV export

### Analytics Dashboard
- ✅ Monthly bar chart (Chart.js)
- ✅ Category doughnut chart
- ✅ Weekly spending breakdown
- ✅ 6-month trend line
- ✅ Year/month filter
- ✅ Category breakdown table with percentages

### Dashboard KPIs
- ✅ Total this month (animated counter)
- ✅ This week spending
- ✅ Total expense count
- ✅ Budget progress bar with alerts
- ✅ Month-over-month % change
- ✅ Top spending category
- ✅ Recent transactions table

### Profile & Settings
- ✅ Avatar upload (profile photo)
- ✅ Currency selection (7 currencies)
- ✅ Monthly budget setting
- ✅ Dark/light mode toggle (persisted)
- ✅ Change password
- ✅ Activity/audit log
- ✅ API reference in settings page

### REST API (v1)
- ✅ Register / Login / Refresh tokens
- ✅ CRUD for expenses
- ✅ Category listing
- ✅ Dashboard stats
- ✅ Monthly analytics

---

## 🛠 Tech Stack

| Layer | Technology |
|-------|-----------|
| **Language** | Python 3.11+ |
| **Framework** | Flask 3.1 |
| **ORM** | SQLAlchemy 2.0 + Flask-Migrate |
| **Auth (web)** | Flask-Login + Flask-Bcrypt |
| **Auth (API)** | Flask-JWT-Extended |
| **Database** | SQLite (dev) / MySQL 8 (prod) |
| **Forms / CSRF** | Flask-WTF + WTForms |
| **Rate Limiting** | Flask-Limiter |
| **Frontend** | Jinja2, Vanilla CSS, Vanilla JS |
| **Charts** | Chart.js 4.4 (CDN) |
| **Deployment** | Gunicorn + Docker + Docker Compose |

---

## 📁 Project Structure

```
project/
├── app/
│   ├── __init__.py          # App factory
│   ├── auth/                # Authentication blueprint
│   │   ├── __init__.py
│   │   └── routes.py
│   ├── expenses/            # Expense CRUD blueprint
│   │   ├── __init__.py
│   │   └── routes.py
│   ├── analytics/           # Analytics blueprint
│   │   ├── __init__.py
│   │   └── routes.py
│   ├── profile/             # Profile & settings blueprint
│   │   ├── __init__.py
│   │   └── routes.py
│   ├── api/                 # REST API v1 blueprint
│   │   ├── __init__.py
│   │   └── routes.py
│   ├── main/                # Main (landing + dashboard)
│   │   ├── __init__.py
│   │   └── routes.py
│   ├── models/              # SQLAlchemy ORM models
│   │   ├── user.py
│   │   ├── category.py
│   │   ├── expense.py
│   │   ├── budget.py
│   │   └── activity_log.py
│   ├── services/            # Business logic layer
│   │   ├── expense_service.py
│   │   ├── analytics_service.py
│   │   └── user_service.py
│   ├── utils/               # Helpers and decorators
│   │   ├── helpers.py
│   │   └── decorators.py
│   ├── extensions/          # Flask extension instances
│   │   └── __init__.py
│   ├── config/              # Config classes
│   │   └── config.py
│   ├── templates/           # Jinja2 HTML templates
│   └── static/              # CSS, JS assets
│       ├── css/
│       │   ├── main.css     # Design system
│       │   ├── landing.css
│       │   └── auth.css
│       └── js/
│           └── main.js      # Theme, toasts, utilities
├── migrations/              # Flask-Migrate (Alembic)
├── run.py                   # Application entry point
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── .env.example
```

---

## 🚀 Local Setup (SQLite — zero config)

```bash
# 1. Clone the repository
git clone https://github.com/yourusername/expenseflow.git
cd expenseflow

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Copy environment file
copy .env.example .env         # Windows
# cp .env.example .env         # macOS/Linux

# 5. Initialize database (SQLite by default)
python -c "from app import create_app; from app.extensions import db; app=create_app(); app.app_context().push(); db.create_all()"

# 6. Seed default categories
python -c "
from app import create_app
from app.extensions import db
from app.models.category import Category
app = create_app()
with app.app_context():
    cats = [
        {'name':'Food & Dining','icon':'🍔','color':'#f97316'},
        {'name':'Travel','icon':'✈️','color':'#3b82f6'},
        {'name':'Shopping','icon':'🛍️','color':'#a855f7'},
        {'name':'Bills & Utilities','icon':'🧾','color':'#ef4444'},
        {'name':'Entertainment','icon':'🎬','color':'#ec4899'},
        {'name':'Health & Fitness','icon':'💪','color':'#10b981'},
        {'name':'Education','icon':'📚','color':'#6366f1'},
        {'name':'Others','icon':'📦','color':'#6b7280'},
    ]
    [db.session.add(Category(**c)) for c in cats if not Category.query.filter_by(name=c['name']).first()]
    db.session.commit()
    print('Done!')
"

# 7. Run the development server
python run.py
```

Open **http://127.0.0.1:5000** in your browser.

---

## 🐳 Docker Deployment (MySQL)

```bash
# 1. Copy and edit environment
copy .env.example .env

# 2. Build and start
docker-compose up --build -d

# 3. View logs
docker-compose logs -f web
```

The app will be available at **http://localhost:8000**.

---

## 🗄️ MySQL Setup (Production)

```bash
# In .env, set:
DATABASE_URL=mysql+pymysql://user:password@localhost/expenseflow

# Or set individual variables:
DB_HOST=localhost
DB_PORT=3306
DB_NAME=expenseflow
DB_USER=root
DB_PASSWORD=yourpassword

# Run migrations
flask db init
flask db migrate -m "Initial migration"
flask db upgrade
flask seed-categories
```

---

## 📡 API Documentation

### Authentication

```http
POST /api/v1/auth/register
Content-Type: application/json

{
  "username": "jane",
  "email": "jane@example.com",
  "password": "securepass123",
  "full_name": "Jane Doe"
}
```

```http
POST /api/v1/auth/login
Content-Type: application/json

{
  "identifier": "jane@example.com",
  "password": "securepass123"
}
```

### Expenses (JWT Required)

```http
GET  /api/v1/expenses?page=1&per_page=15&category=1&q=lunch
POST /api/v1/expenses
PUT  /api/v1/expenses/{id}
DELETE /api/v1/expenses/{id}
```

**POST body:**
```json
{
  "title": "Lunch",
  "amount": 25.50,
  "category_id": 1,
  "date": "2026-05-15",
  "payment_method": "card",
  "notes": "Team lunch"
}
```

### Analytics

```http
GET /api/v1/analytics/dashboard
GET /api/v1/analytics/monthly?year=2026
GET /api/v1/categories
GET /api/v1/user/me
```

All protected endpoints require:
```http
Authorization: Bearer <access_token>
```

---

## 🔐 Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `SECRET_KEY` | Flask secret key | (required) |
| `DATABASE_URL` | SQLAlchemy connection string | SQLite |
| `JWT_SECRET_KEY` | JWT signing key | (required) |
| `FLASK_ENV` | `development` / `production` | `development` |
| `UPLOAD_FOLDER` | Avatar upload directory | `app/static/uploads` |
| `RATELIMIT_DEFAULT` | Rate limit rule | `200 per day;50 per hour` |

---

## 🗃️ Database Schema

```
users
├── id, username, email, password_hash
├── full_name, avatar_url, bio
├── currency, currency_symbol, theme
├── monthly_budget, is_active, is_admin
└── created_at, updated_at, last_login

categories
└── id, name, icon, color

expenses
├── id, user_id (FK), category_id (FK)
├── title, amount, date, notes
├── payment_method, is_recurring
└── created_at, updated_at
[Index: (user_id, date), (user_id, category_id)]

budgets
├── id, user_id (FK), category_id (FK)
├── amount, month, year
[Unique: (user_id, category_id, month)]

recurring_expenses
├── id, user_id (FK), category_id (FK)
├── title, amount, frequency, next_due
└── is_active

activity_logs
└── id, user_id (FK), action, description, ip_address, created_at
```

---

## 🎨 UI Screenshots

> Register → Dashboard → Expenses → Analytics → Profile → Settings → Dark/Light Mode

---

## 🔮 Future Improvements

- [ ] Email verification and password reset via SendGrid
- [ ] Income vs Expense tracking
- [ ] PDF report export
- [ ] Admin dashboard with user management
- [ ] Multi-currency conversion (exchange rate API)
- [ ] Spending alerts (email/push notifications)
- [ ] OAuth2 (Google / GitHub login)
- [ ] Mobile app with REST API
- [ ] Unit and integration tests (pytest)
- [ ] CI/CD pipeline (GitHub Actions)
- [ ] Redis-backed rate limiting and caching

---

## 👨‍💻 Author

Built with ❤️ using **Python, Flask, SQLAlchemy, and Chart.js**.

*This project demonstrates production-level backend engineering, REST API design, modern UI/UX, and scalable architecture — suitable for portfolio and resume use.*

---

## 📄 License

MIT License — free to use and modify.
