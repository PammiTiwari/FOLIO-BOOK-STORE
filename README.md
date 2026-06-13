# Folio — AI-Powered Book Store

A full-stack e-commerce bookstore with AI image search, dark cinematic UI, and real-time stock management.

---

## Features

- **AI Book Search** — Upload any book cover photo; Groq vision identifies the book and finds matches in the catalog
- **AI Recommendations** — Chat with an LLM to get personalised book suggestions
- **Dark Cinematic UI** — Batman: Arkham-inspired theme with particle canvas, parallax, and word-reveal animations
- **Stock Management** — Live stock tracking; out-of-stock books blocked at cart and checkout; admin can restock inline
- **Admin Panel** — Add/delete books, view users and orders, edit stock directly on cards
- **JWT Auth** — 7-day sessions, role-based access (admin / user)
- **Cart & Orders** — Full checkout flow with stock decrement on purchase

---

## Tech Stack

| Layer | Tech |
|-------|------|
| Frontend | Vue 3 (Composition API), Vite, Bootstrap 5 |
| Backend | Flask, Flask-RESTful, Flask-JWT-Extended |
| Database | SQLite (SQLAlchemy ORM) |
| AI | Groq API — Llama 4 Scout (vision) + Llama 3.1 (chat) |
| Styling | Custom dark CSS, Bebas Neue + Rajdhani fonts |

---

## Getting Started

### Prerequisites

- Python 3.10+
- Node.js 18+
- A [Groq API key](https://console.groq.com)

### 1. Clone

```bash
git clone https://github.com/PammiTiwari/folio-store.git
cd folio-store
```

### 2. Backend

```bash
cd backend
pip install -r ../requirements.txt

# Create .env file
echo "GROQ_API_KEY=your_key_here" > .env

python3 main.py
# Runs on http://localhost:5000
```

### 3. Frontend

```bash
cd frontend
npm install
npm run dev
# Runs on http://localhost:5174
```

Open **http://localhost:5174** — login page loads directly.

---

## Demo Accounts

| Role | Email | Password |
|------|-------|----------|
| Admin | admin@folio.com | admin123 |
| User | user@folio.com | user123 |

---

## Project Structure

```
folio-store/
├── backend/
│   ├── apps/
│   │   ├── api.py        # All REST endpoints
│   │   ├── models.py     # SQLAlchemy models
│   │   └── config.py     # JWT, DB, Mail config
│   ├── books_data.py     # Seed data
│   └── main.py           # Flask app + seeder
├── frontend/
│   └── src/
│       ├── components/   # All Vue pages
│       ├── router/       # Vue Router + guards
│       ├── api.js        # Fetch wrapper + auth store
│       └── assets/       # Global dark CSS
└── requirements.txt
```

---

## Screenshots

> Home page with particle ember animation and parallax book stack

> Browse with out-of-stock overlays and admin restock button

> Admin panel with inline stock editor

---

## Environment Variables

| Variable | Description |
|----------|-------------|
| `GROQ_API_KEY` | Required for AI features |
| `JWT_SECRET` | JWT signing key (defaults to dev key) |
| `MAIL_*` | Optional — for order confirmation emails |
