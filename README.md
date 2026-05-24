# ✈️ Trip Wallet

**Travel Together. Split Fairly. Never Fight Over Bills Again.**

A SaaS-level Django web application for travel budget management and group expense splitting. Built as a BCA final-year project with role-based authentication, real-time balance calculations, debt simplification, and an AI travel finance assistant powered by Google Gemini.

---

## ✨ Features

- 🎯 **Smart Expense Splitting** — Equal, percentage, custom, or solo splits with real-time preview
- 💳 **Demo Payment System** — Card + UPI flows with 3 subscription tiers (Free, Pro ₹499, Premium ₹1499)
- 💎 **Subscription Plans** — Free / Pro / Premium with feature gating, auto-renewal, cancellation
- 💰 **Category Budgets** — 10 travel categories with color-coded progress bars
- ⚖️ **Real-Time Balances** — Per-trip and aggregate balance calculations
- 🤝 **Debt Simplification** — Greedy algorithm minimizes the number of settlement transactions
- 🌍 **Multi-Currency** — Track expenses in INR, USD, EUR, GBP, JPY, etc.
- 📊 **Analytics & Reports** — Charts.js dashboards + CSV export
- 🤖 **Trip AI** — Google Gemini-powered chatbot for budgeting and splitting advice
- 🌗 **Dark Mode** — Full ocean-blue dark theme with smooth transitions
- 🛡️ **Role-Based Auth** — Admin, Coordinator, Traveler with strict separation

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.11+, Django 4.2 |
| Database | SQLite3 |
| Frontend | HTML5, CSS3, JavaScript (ES6+), Bootstrap 5 |
| Charts | Chart.js |
| Animations | AOS, GSAP |
| Tables | DataTables |
| Loaders | NProgress |
| Fonts | Nunito, IBM Plex Sans (Google Fonts) |
| AI | google-generativeai (Gemini 1.5 Flash) |
| Auth | Custom session-based (no DRF) |

---

## 🎨 Design Language — "Wanderlust Finance"

- **Primary**: Deep Ocean Blue `#003566`
- **Accent**: Sunset Orange `#FF6B35`
- **Secondary**: Travel Gold `#FFD166`
- **Success**: Jungle Green `#06D6A0`
- **Danger**: Alert Red `#EF233C`

Travel-app inspired UI with passport-stamp motifs, animated budget bars, category icon chips, and slide-up modals.

---

## 🚀 Quick Start

### 1. Clone & set up environment

```bash
git clone <repo-url>
cd Trip-Wallet
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env to add your GEMINI_API_KEY (optional — fallback works without it)
```

### 3. Run migrations & load fixtures

```bash
python manage.py makemigrations
python manage.py migrate
python manage.py loaddata fixtures/initial_data.json
```

This creates the seed admin account and loads 10 expense categories, 5 currencies, and 4 budget templates.

### 4. Start the dev server

```bash
python manage.py runserver
```

Visit:
- **Public site**: http://localhost:8000/
- **Admin login**: http://localhost:8000/accounts/admin/login/ (`admin` / `admin123`)
- **Coordinator register**: http://localhost:8000/accounts/coordinator/register/
- **Traveler register**: http://localhost:8000/accounts/traveler/register/

---

## 👤 Default Credentials

| Role | Username | Password |
|------|----------|----------|
| Admin | `admin` | `admin123` |

> ⚠️ Change the admin password before deploying to production.

---

## 📁 Project Structure

```
Trip-Wallet/
├── tripwallet/          # Project settings, root URLs
├── accounts/            # Login, password reset, decorators
├── admin_panel/         # Admin dashboard, params, cleansing
├── coordinators/        # Coordinator role + views
├── travelers/           # Traveler role + views
├── trips/               # Trip + TripParticipant models
├── expenses/            # Expense, ExpenseCategory, Split + balance utils
├── settlements/         # Settlement, SettlementPayment
├── complaints/          # Complaint system
├── feedback/            # Platform feedback
├── chatbot/             # Trip AI (Gemini)
├── payments/            # Demo payment system + subscriptions
├── templates/           # 33+ HTML templates
├── static/
│   ├── css/style.css    # Wanderlust Finance design
│   └── js/main.js       # Theme, charts, splits, chat
├── fixtures/
│   └── initial_data.json
├── manage.py
├── requirements.txt
├── .env.example
└── README.md
```

---

## 🧮 Balance & Debt Algorithms

**`expenses/utils.py`** contains:

- **`calculate_balances(trip_id)`** — Returns `{login_id: net_balance}` for a trip. Positive = others owe you, negative = you owe.
- **`simplify_debts(balances)`** — Greedy debt simplification minimizing transactions.
- **`get_settlement_matrix(trip_id)`** — Net "who-owes-whom" matrix.
- **`build_expense_splits(...)`** — Creates `ExpenseSplit` rows for equal / percentage / custom / only_me.

### Split Types

| Type | Behavior |
|------|----------|
| **Equal** | `amount / participant_count` per person |
| **Percentage** | `(percentage/100) * amount` per person |
| **Custom** | Explicit amounts per person (must sum to total) |
| **Only Me** | Full amount to payer (personal expense) |

---

## 🔐 Authentication

Custom session-based authentication, **NO** Django Auth User model. Three role decorators:

- `@admin_required`
- `@coordinator_required`
- `@traveler_required`
- `@trip_access_required` — coordinator owns OR traveler is participant

Passwords are hashed with SHA-256 + salt (`accounts/utils.py`).

---

## 🤖 Trip AI Chatbot

Powered by **Google Gemini 1.5 Flash**. If `GEMINI_API_KEY` is not set, the bot falls back to keyword-based travel-finance responses (budgeting, splitting, settling, currency, cost-saving).

System prompt: *"You are Trip Wallet's AI travel finance assistant..."*

To enable real AI:
```bash
# .env
GEMINI_API_KEY=your_key_here
```

---

## 💳 Demo Payment System

Trip Wallet ships with a **fully functional but simulated** payment processor — no real money or third-party gateway involved.

### Subscription Tiers

| Plan | Price (INR/30d) | Trips | Participants | AI | Analytics | PDF | Priority Support |
|------|-----------------|-------|--------------|----|-----------| ----|------------------|
| **Free** ✈️ | ₹0 | 1 | 5 | ❌ | ❌ | ❌ | ❌ |
| **Pro** 🗺️ | ₹499 | 10 | 25 | ✅ | ✅ | ❌ | ❌ |
| **Premium** 👑 | ₹1499 | ∞ | ∞ | ✅ | ✅ | ✅ | ✅ |

### Payment Flow

1. Visit `/payments/pricing/` → choose a plan
2. Free → activates instantly. Paid → `/payments/checkout/<plan_id>/`
3. Pick **Card** (any 13–19 digit number, any expiry, any CVV) or **UPI** (any `name@bank` ID)
4. Submit → 90% simulated success rate (10% failure for testing the failed-payment flow)
5. On success: subscription activated, redirect to `/payments/success/<id>/`
6. View history at `/payments/history/`, manage at `/payments/subscription/`

### Security & Compliance Notes

- ✅ Card numbers are **never stored** beyond the last 4 digits
- ✅ CVV is never persisted
- ✅ All payment records flagged `is_demo=True` in DB
- ✅ Clear "DEMO" banners on every payment screen
- ⚠️ This is **not** PCI-DSS compliant and **must not** be used to process real cards

### Admin Tools

- `/payments/admin/all/` — view all transactions, revenue (demo), success/fail counts
- `/payments/admin/subscriptions/` — view all user subscriptions, expiries, auto-renew status

---

## 🧪 Manual Testing Flow

1. Register as a **Coordinator** → create a trip → note the 6-digit join code.
2. Register as a **Traveler** → join the trip with that code.
3. Log expenses with various split types.
4. View **Settlement Matrix** and **Simplified Debts**.
5. Chat with **Trip AI** for budgeting tips.
6. Login as **admin** → review dashboards, telemetry, complaints.

---

## 🎓 Project Context

This is a **BCA final-year project** demonstrating:

- Full-stack Django development without DRF
- Custom role-based authentication
- Algorithm design (debt simplification, balance calc)
- Modern UI/UX (dark mode, animations, charts)
- AI integration (Gemini API)
- Clean separation of concerns across 10 Django apps

---

## 📜 License

Educational project — free for learning and academic use.

---

**Built with ✈️ for fearless travelers.**
