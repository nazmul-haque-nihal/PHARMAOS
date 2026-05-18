<div align="center">

```
██████╗ ██╗  ██╗ █████╗ ██████╗ ███╗   ███╗ █████╗  ██████╗ ███████╗
██╔══██╗██║  ██║██╔══██╗██╔══██╗████╗ ████║██╔══██╗██╔═══██╗██╔════╝
██████╔╝███████║███████║██████╔╝██╔████╔██║███████║██║   ██║███████╗
██╔═══╝ ██╔══██║██╔══██║██╔══██╗██║╚██╔╝██║██╔══██║██║   ██║╚════██║
██║     ██║  ██║██║  ██║██║  ██║██║ ╚═╝ ██║██║  ██║╚██████╔╝███████║
╚═╝     ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝╚═╝     ╚═╝╚═╝  ╚═╝ ╚═════╝ ╚══════╝
```

### Medicine Shop Intelligence Platform

*Smart Billing · Expiry Tracker · WhatsApp Refill Reminders · Profit Dashboard*

---

[![FastAPI](https://img.shields.io/badge/FastAPI-0.111-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square&logo=python&logoColor=white)](https://python.org)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=flat-square&logo=docker&logoColor=white)](https://docker.com)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-336791?style=flat-square&logo=postgresql&logoColor=white)](https://postgresql.org)
[![WhatsApp](https://img.shields.io/badge/WhatsApp-Business_API-25D366?style=flat-square&logo=whatsapp&logoColor=white)](https://business.whatsapp.com)
[![License](https://img.shields.io/badge/License-MIT-00e5a0?style=flat-square)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Active_Development-blueviolet?style=flat-square)]()

</div>

---

## What is PharmaOS?

**PharmaOS** is a full-stack medicine shop management web application built for small and mid-sized pharmacies in Bangladesh. It replaces paper ledgers and guesswork with intelligent automation — stopping profit leaks, automating patient follow-ups, and giving shop owners a real-time view of what's making them money.

> Built for my uncle's medicine shop. Then realized every pharmacy in the country needed this.

### The three problems it solves

| Problem | Old way | PharmaOS way |
|---|---|---|
| Medicine expires unsold | Noticed too late, full loss | AI predicts unsold items weeks ahead, triggers discount |
| Patients forget to refill | Shop loses repeat sale | WhatsApp auto-reminder sent on exact refill day |
| No idea about daily profit | Mental math, rough guesses | Live dashboard with margin per medicine |

---

## Screenshots

### Dashboard — Command center

![Dashboard](dashboard.png)

> Real-time revenue, bill count, expiry risk summary, and AI insights — all visible in one screen without scrolling.

### Smart Billing — Fast checkout

![Smart Billing](smart_billing.png)

> Select medicine → set quantity → done. Auto-price fetch, live bill preview, WhatsApp receipt in one click.

### Expiry Tracker — Stop silent losses

![Expiry Tracker](expiry_tracker.png)

> Every item shows days remaining vs sell rate. Items that won't sell in time are flagged red with one-click discount action.

### WhatsApp Reminders — Passive revenue engine

![WhatsApp Reminders](whatsapp_reminders.png)

> Auto-queues patients due for refill. Sends personalised Bangla messages. Tracks confirmed, pending, and delivered orders.

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        PharmaOS Platform                        │
├────────────────────────┬────────────────────────────────────────┤
│     Frontend Layer     │           Backend Layer                │
│                        │                                        │
│  index.html            │  FastAPI Application                   │
│  login.html            │  ├── Authentication (JWT)              │
│  (Vanilla JS + CSS)    │  ├── Medicine CRUD                     │
│                        │  ├── Billing Engine                    │
│  Connects to live API  │  ├── Expiry Intelligence               │
│  via fetch()           │  ├── WhatsApp Reminder Service         │
│                        │  └── Dashboard Aggregations            │
├────────────────────────┴────────────────────────────────────────┤
│                     Infrastructure Layer                        │
│   PostgreSQL 16  ·  Docker Compose  ·  Nginx (optional)        │
└─────────────────────────────────────────────────────────────────┘
```

---

## Project Structure

```
pharmaos/
│
├── backend/
│   ├── app/
│   │   ├── main.py                  # FastAPI app entry point
│   │   ├── config.py                # Environment config & settings
│   │   ├── database.py              # SQLAlchemy engine & session
│   │   │
│   │   ├── models/                  # SQLAlchemy ORM models (6 tables)
│   │   │   ├── user.py              # Shop users & roles
│   │   │   ├── medicine.py          # Medicine inventory
│   │   │   ├── bill.py              # Bills & line items
│   │   │   ├── patient.py           # Patient profiles
│   │   │   ├── expiry.py            # Expiry tracking records
│   │   │   └── reminder.py          # WhatsApp reminder queue
│   │   │
│   │   ├── schemas/                 # Pydantic request/response models
│   │   │   ├── medicine.py
│   │   │   ├── bill.py
│   │   │   ├── patient.py
│   │   │   └── reminder.py
│   │   │
│   │   ├── api/                     # Route handlers
│   │   │   ├── auth.py              # Login, register, JWT refresh
│   │   │   ├── medicines.py         # Inventory CRUD
│   │   │   ├── bills.py             # Bill creation & history
│   │   │   ├── expiry.py            # Expiry alerts & discount actions
│   │   │   ├── reminders.py         # WhatsApp queue management
│   │   │   └── dashboard.py         # Aggregated stats & AI insights
│   │   │
│   │   ├── services/                # Business logic layer
│   │   │   ├── billing_service.py   # Price calc, receipt generation
│   │   │   ├── expiry_service.py    # Sell-rate prediction engine
│   │   │   ├── reminder_service.py  # Refill date calculation
│   │   │   └── insight_service.py   # AI insight generation
│   │   │
│   │   ├── middleware/              # Request pipeline
│   │   │   ├── auth.py              # JWT token validation
│   │   │   ├── rate_limit.py        # Per-IP rate limiting
│   │   │   └── security.py          # CORS, headers, XSS protection
│   │   │
│   │   └── utils/                   # Helpers
│   │       ├── security.py          # Password hashing, token signing
│   │       └── whatsapp.py          # WhatsApp Business API client
│   │
│   ├── tests/                       # Pytest test suite
│   ├── Dockerfile
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/
│   ├── index.html                   # Main app (updated with live API)
│   └── login.html                   # Authentication screen
│
├── docker-compose.yml               # Full stack orchestration
├── pharmaos.html                    # Standalone prototype (no backend)
├── AGENTS.md                        # AI agent instructions
├── RUN.txt                          # Quick-start commands
└── README.md
```

---

## Tech Stack

### Backend
| Layer | Technology | Why |
|---|---|---|
| Framework | FastAPI 0.111 | Async, auto-docs, production-grade |
| Language | Python 3.11+ | Type hints, modern async support |
| ORM | SQLAlchemy 2.0 | Relationship-aware queries, migrations |
| Database | PostgreSQL 16 | Reliable, JSONB for flexible medicine data |
| Auth | JWT (python-jose) | Stateless, scalable |
| Validation | Pydantic v2 | Fast, strict schema enforcement |
| Messaging | WhatsApp Business API | Direct integration, no third party |
| Containerisation | Docker + Compose | One-command deploy |

### Frontend
| Layer | Technology |
|---|---|
| Core | Vanilla HTML/CSS/JS (no framework overhead) |
| Fonts | Syne (display) + DM Sans (body) + DM Mono |
| Theme | Dark mode first, CSS variables, flat design |
| Charts | Custom SVG bar charts (zero dependencies) |

---

## Quick Start

### Prerequisites

- Docker & Docker Compose installed
- WhatsApp Business API credentials (optional — app works without reminders)

### 1. Clone the repo

```bash
git clone https://github.com/nazmul-haque-nihal/pharmaos.git
cd pharmaos
```

### 2. Set up environment

```bash
cp backend/.env.example backend/.env
```

Edit `backend/.env`:

```env
DATABASE_URL=postgresql://pharmaos:pharmaos@db:5432/pharmaos
SECRET_KEY=your-super-secret-jwt-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60

# WhatsApp Business API (optional)
WHATSAPP_API_URL=https://graph.facebook.com/v18.0
WHATSAPP_TOKEN=your_whatsapp_token
WHATSAPP_PHONE_ID=your_phone_number_id

# Shop info
SHOP_NAME=Rahman Medical Store
SHOP_ADDRESS=Mirpur-10, Dhaka
SHOP_PHONE=01711-XXXXXX
```

### 3. Run with Docker

```bash
docker-compose up --build
```

The app will be available at:

| Service | URL |
|---|---|
| Frontend | http://localhost:8080 |
| API | http://localhost:8000 |
| API Docs | http://localhost:8000/docs |
| Redoc | http://localhost:8000/redoc |

### 4. Run without Docker (development)

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Open `frontend/index.html` in your browser.

---

## API Reference

All endpoints are documented interactively at `/docs`. Key endpoints:

```
POST   /api/auth/login              Login, returns JWT token
POST   /api/auth/register           Register new shop user

GET    /api/medicines               List all medicines with stock
POST   /api/medicines               Add new medicine
PATCH  /api/medicines/{id}          Update stock or price
DELETE /api/medicines/{id}          Remove medicine

POST   /api/bills                   Create new bill
GET    /api/bills                   Bill history with filters
GET    /api/bills/{id}              Single bill detail

GET    /api/expiry                  List expiry alerts (sorted by urgency)
POST   /api/expiry/discount/{id}    Apply discount to near-expiry item

GET    /api/reminders               Today's reminder queue
POST   /api/reminders/send          Send WhatsApp to a patient
POST   /api/reminders/send-all      Bulk send all pending reminders

GET    /api/dashboard               Aggregated stats + AI insights
```

---

## Key Features Deep Dive

### Expiry Intelligence Engine

The expiry service doesn't just count days — it calculates whether stock will actually sell before expiry:

```python
# services/expiry_service.py (simplified)

def assess_expiry_risk(medicine):
    days_remaining = (medicine.expiry_date - date.today()).days
    avg_sell_rate = get_7day_avg_sell_rate(medicine.id)
    units_will_sell = avg_sell_rate * days_remaining

    if units_will_sell < medicine.stock:
        unsold = medicine.stock - units_will_sell
        loss_value = unsold * medicine.cost_price
        return ExpiryRisk(
            status="will_expire_unsold",
            unsold_units=unsold,
            projected_loss=loss_value,
            recommended_discount=calculate_clearance_discount(medicine)
        )
```

### WhatsApp Reminder Scheduler

Refill date is calculated from last purchase date + medicine course length, then a reminder fires automatically:

```python
# services/reminder_service.py (simplified)

def schedule_refill_reminder(bill_item):
    course_days = estimate_course_length(
        medicine=bill_item.medicine,
        quantity=bill_item.quantity
    )
    refill_date = bill_item.bill_date + timedelta(days=course_days)

    ReminderQueue.create(
        patient_id=bill_item.bill.patient_id,
        medicine_id=bill_item.medicine_id,
        scheduled_date=refill_date,
        status="pending"
    )
```

---

## Database Schema

```
users ──────────────── bills ──────────── bill_items
  │                      │                    │
  │                      └── patients          └── medicines
  │                                                    │
  └── (admin)                              expiry_records
                                           reminder_queue
```

**6 tables:** `users`, `medicines`, `patients`, `bills`, `bill_items`, `reminders`

---

## Running Tests

```bash
cd backend
pytest tests/ -v --cov=app --cov-report=html
```

Test coverage target: 80%+ on services and API routes.

---

## Roadmap

- [x] Smart billing with auto-price fetch
- [x] Expiry tracker with sell-rate prediction
- [x] WhatsApp refill reminder automation
- [x] Profit & margin dashboard
- [x] JWT authentication
- [x] Docker deployment
- [ ] Mobile-responsive PWA
- [ ] AI prescription image reader (OCR)
- [ ] Drug interaction checker
- [ ] Supplier purchase order automation
- [ ] Multi-branch support
- [ ] Offline mode (IndexedDB sync)

---

## Contributing

Pull requests are welcome. For major changes, open an issue first to discuss what you'd like to change.

```bash
# Fork → Clone → Branch → Code → Test → PR
git checkout -b feature/your-feature-name
```

Please run tests before submitting.

---

## License

MIT License — free to use, modify, and distribute with attribution.

---

## Developer

<div align="center">

**Nazmul Haque Nihal**

*Full-Stack Developer · Problem Solver · Building for real people*

[![Email](https://img.shields.io/badge/Email-nazmulhaque.green@gmail.com-EA4335?style=flat-square&logo=gmail&logoColor=white)](mailto:nazmulhaque.green@gmail.com)
[![GitHub](https://img.shields.io/badge/GitHub-nazmul--haque--nihal-181717?style=flat-square&logo=github&logoColor=white)](https://github.com/nazmul-haque-nihal)

*"Built with architecture in mind, empathy at heart, and enough caffeine to power a pharmacy."*

</div>

---

<div align="center">

Made with care for small business owners in Bangladesh

⭐ Star this repo if it helped you or your uncle

</div>
