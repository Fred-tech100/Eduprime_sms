# 🏫 EduPrime SMS — Uganda School Management System
**Developer:** ElgonNova Tech Solutions  
**Version:** 2.1.0  
**Stack:** Django 5 · PostgreSQL · Bootstrap 5 · Chart.js · Celery · Redis · Africa's Talking

---

## 🚀 Quick Start

### 1. Clone & Setup Environment
```bash
git clone <repo-url> eduprime_sms
cd eduprime_sms
python -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env           # Edit .env with your values
```

### 2. Database Setup
```bash
# Create PostgreSQL database
psql -U postgres -c "CREATE DATABASE eduprime_sms;"
python manage.py migrate
python manage.py createsuperuser
```

### 3. Load Initial Data (optional)
```bash
python manage.py loaddata fixtures/initial_data.json
```

### 4. Run Development Server
```bash
python manage.py runserver
# In separate terminals:
celery -A eduprime_sms worker -l info
celery -A eduprime_sms beat -l info
```

Open: http://localhost:8000

---

## 📁 Project Structure

```
eduprime_sms/
├── eduprime_sms/          # Django project config
│   ├── settings.py        # Main settings
│   ├── urls.py            # Root URL router
│   ├── celery.py          # Celery config
│   ├── wsgi.py            # WSGI entry
│   └── asgi.py            # ASGI + WebSockets
├── apps/
│   ├── accounts/          # Custom User, RBAC, Auth
│   ├── schools/           # Multi-tenant school model
│   ├── academics/         # Students, Teachers, Exams, Results
│   ├── finance/           # Fees, Payments, Invoices (UGX)
│   ├── attendance/        # Daily attendance tracking
│   ├── reports/           # PDF report card generation
│   ├── health/            # Medical records, sick bay
│   ├── analytics/         # Dashboard charts & insights
│   └── messaging/         # Internal messaging + SMS
├── templates/             # Django HTML templates
├── static/                # CSS, JS, images
│   ├── css/main.css       # Main stylesheet (dark/light)
│   └── js/main.js         # Main JS (Chart.js, theme)
├── media/                 # User uploads
├── requirements.txt
├── .env.example
├── Procfile               # Heroku/Render deployment
└── README.md
```

---

## 🏫 Multi-Tenant Architecture

- **Super Admin** creates schools (Primary / Secondary / Combined)
- Each school is **data-isolated** via `school` FK on all models
- `SchoolTenantMiddleware` attaches `request.current_school` to every request
- Super Admin can switch school context via session
- Teachers/Students/Parents only access their assigned school

---

## 📊 Analytics Endpoints (REST API)

| Endpoint | Description |
|----------|-------------|
| `GET /api/v1/analytics/academic-performance/` | Subject avg scores |
| `GET /api/v1/analytics/fee-collection/` | UGX collection by class |
| `GET /api/v1/analytics/attendance-trend/` | Daily attendance % |
| `GET /api/v1/analytics/division-distribution/` | Div I–IV breakdown |
| `GET /api/v1/analytics/top-students/` | Top performers |
| `GET /api/v1/analytics/system-overview/` | KPI summary |

---

## 📄 Report Card Generation

1. Navigate to **Reports → Generate**
2. Select student, term, exam
3. Add teacher/headteacher remarks
4. Click **Generate** — PDF created via ReportLab
5. Features: QR code verification, watermark, unique Report ID
6. **Bulk generation** available for entire class

Verify any report card: `https://verify.eduprime.ug/<REPORT_ID>`

---

## 📱 SMS Notifications (Africa's Talking)

Configure in `.env`:
```
AT_USERNAME=your-username
AT_API_KEY=your-api-key
```

Triggers:
- Fee payment reminders
- Attendance alerts (absent students)
- Results published notification

---

## 🎨 School Customization

Each school can:
- Upload school logo
- Set primary/secondary/accent colors (hex)
- Configure academic year & term dates
- Set grading scales (O-Level Divisions, P.L.E. Aggregates)

---

## 🔐 Security

- Custom User model (email-based auth)
- Role-Based Access Control (RBAC)
- Multi-tenant data isolation enforced at middleware level
- Django Auditlog for key action tracking
- HTTPS enforced in production
- Session-based auth (8 hour expiry)

---

## ☁️ Deployment (Render / Railway)

```bash
# Environment variables to set on hosting platform:
SECRET_KEY=<50-char-random>
DEBUG=False
ALLOWED_HOSTS=yourdomain.com
DATABASE_URL=postgresql://...
REDIS_URL=redis://...
```

---

## 👨‍💻 Developer

**ElgonNova Tech Solutions**  
Uganda · EduPrime SMS v2.1.0  
