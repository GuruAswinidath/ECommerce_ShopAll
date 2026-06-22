# ShopAll — All-in-One E-Commerce Marketplace

ShopAll is a full-stack marketplace platform: product catalog, cart,
discounts, orders, an AI shopping assistant, automatic WhatsApp billing, a
personalized recommendation engine, Google Sign-In, and a role-based admin
dashboard. It implements the platform described in `Documents/PRD_ShopAll.docx`,
`SRS_ShopAll.docx`, `HLD_ShopAll.docx`, and `LLD_ShopAll.docx`, plus the
additional features below.

> **Stack deviation from the LLD:** the design documents specify a Python
> FastAPI backend. This implementation uses **Django + Django REST Framework**
> instead (by explicit request), reimplementing every endpoint, model, and
> business rule from the LLD on Django's ORM, `djangorestframework-simplejwt`,
> and `redis-py`. The database schema, REST API contract, JWT lifetimes, OTP
> design, discount/order logic, and RBAC hierarchy all match the LLD. The
> React frontend, Docker Compose topology, and Nginx routing follow the
> HLD/LLD as specified.

For login credentials of every seeded demo user, and a description of every
file in the repo, see **[help.txt](help.txt)**.

---

## Table of contents

1. [Stack](#stack)
2. [Architecture](#architecture)
3. [Project layout](#project-layout)
4. [Running the project](#running-the-project)
5. [Concept: Authentication & JWT](#concept-authentication--jwt)
6. [Concept: Google Sign-In](#concept-google-sign-in)
7. [Concept: OTP (signup verification & forgot password)](#concept-otp-signup-verification--forgot-password)
8. [Concept: AI Chatbot](#concept-ai-chatbot)
9. [Concept: AI Shopping List Scanner](#concept-ai-shopping-list-scanner)
10. [Concept: Recommendation Engine](#concept-recommendation-engine)
11. [Concept: Order Placement & Automatic WhatsApp Billing](#concept-order-placement--automatic-whatsapp-billing)
12. [Concept: Role-Based Access Control](#concept-role-based-access-control)
13. [Environment variables](#environment-variables)
14. [What's implemented](#whats-implemented-prd-phase-1-scope--extras)

---

## Stack

- **Backend**: Django 6 / DRF, SQLite (dev) or PostgreSQL 15, Redis 7, JWT
  auth (`djangorestframework-simplejwt`), Google Sign-In (`google-auth`),
  `anthropic` SDK (Claude AI), `httpx` (Meta WhatsApp Cloud API), Gmail SMTP
  for OTP email.
- **Frontend**: React 18, Vite 5, Tailwind CSS v3, Zustand, React Query,
  Axios, Google Identity Services.
- **Deployment**: Docker Compose (postgres, redis, backend, frontend, nginx).

## Architecture

```mermaid
graph TB
    subgraph Client["Client Layer"]
        Browser["React 18 SPA (Vite)<br/>Desktop / Tablet / Mobile"]
    end

    subgraph Gateway["Gateway"]
        Nginx["Nginx<br/>Reverse Proxy + Static Routing"]
    end

    subgraph App["Application Layer — Django REST Framework"]
        Auth["accounts<br/>JWT, OTP, Google Sign-In"]
        Products["products<br/>Catalog, Personalization,<br/>Recommendations"]
        Cart["cart"]
        Discounts["discounts"]
        Orders["orders<br/>Checkout + Billing trigger"]
        AI["ai_assistant<br/>Chatbot + List Scan"]
        Integrations["integrations<br/>WhatsApp Cloud API"]
        Admin["adminpanel<br/>Dashboard + RBAC"]
    end

    subgraph Data["Data Layer"]
        Postgres[("PostgreSQL 15")]
        Redis[("Redis 7<br/>OTP cache")]
    end

    subgraph External["External Services"]
        Claude["Anthropic Claude API"]
        Meta["Meta WhatsApp Cloud API"]
        Gmail["Gmail SMTP"]
        Google["Google Identity Services"]
    end

    Browser -->|HTTPS / REST| Nginx
    Nginx -->|"/api/*"| App
    Nginx -->|"/ (static)"| Browser

    Auth --> Postgres
    Auth --> Redis
    Auth -->|verify ID token| Google
    Products --> Postgres
    Cart --> Postgres
    Discounts --> Postgres
    Orders --> Postgres
    Orders -->|send bill| Integrations
    Integrations -->|REST| Meta
    AI -->|REST| Claude
    Auth -->|send OTP| Gmail
    Admin --> Postgres
```

## Project layout

```
Backend/      Django project (accounts, products, cart, orders, discounts,
              ai_assistant, integrations, adminpanel apps)
Frontend/     Vite + React SPA
nginx/        Reverse proxy config for the Docker Compose gateway
Documents/    Source PRD/SRS/HLD/LLD docs
docker-compose.yml
help.txt      File-by-file reference, run commands, seeded login credentials
```

## Running the project

Three ways to run it — local backend only, local frontend only, or the full
Docker Compose stack. Full step-by-step commands (including the demo data
seed command and Google Sign-In setup) are in **[help.txt](help.txt)**;
condensed version:

```bash
# Backend
cd Backend && python -m venv venv && venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # fill in real secrets/API keys
python manage.py migrate
python manage.py seed_demo      # 4 categories x 50 products, demo users — see help.txt
python manage.py runserver 8000

# Frontend (separate terminal)
cd Frontend && npm install
cp .env.example .env
npm run dev                      # http://localhost:5173

# OR: everything via Docker Compose
cp .env.example .env && cp Backend/.env.example Backend/.env && cp Frontend/.env.example Frontend/.env
docker compose up --build
docker compose exec backend python manage.py seed_demo
# -> http://localhost/
```

A local Redis instance is required for OTP flows (signup, forgot password):
`docker run -p 6379:6379 redis:7-alpine`.

---

## Concept: Authentication & JWT

Every protected endpoint uses a short-lived JWT **access token** (30 minutes)
plus a longer-lived **refresh token** (7 days), issued by
`accounts/tokens.py::issue_tokens()`. The role claim is embedded directly in
the token, and the frontend's Axios interceptor (`Frontend/src/services/api.js`)
attaches it to every request and force-logs-out on a 401.

```mermaid
sequenceDiagram
    participant U as User (Browser)
    participant F as React Frontend
    participant B as Django Backend
    participant DB as PostgreSQL

    U->>F: Enter email + password
    F->>B: POST /api/v1/auth/login
    B->>DB: Look up user by email
    DB-->>B: User row (bcrypt hash)
    B->>B: check_password() + is_active check
    alt invalid credentials
        B-->>F: 401 Invalid email or password
    else deactivated account
        B-->>F: 403 Account deactivated
    else success
        B->>B: issue_tokens() — access (30m) + refresh (7d), role embedded
        B-->>F: 200 {access_token, refresh_token, user}
        F->>F: useAuthStore.login() — persist to localStorage
        F->>U: Redirect to homepage, navbar shows user name
    end

    Note over F,B: Every subsequent request
    F->>B: Any /api/v1/* request<br/>Authorization: Bearer {access_token}
    B->>B: JWTAuthentication validates signature + expiry
    alt token invalid/expired
        B-->>F: 401
        F->>F: axios interceptor: logout() + redirect to /login
    else token valid
        B-->>F: 200 + requested data
    end
```

## Concept: Google Sign-In

Uses **Google Identity Services** (no extra npm package — just the
`accounts.google.com/gsi/client` script loaded in `Frontend/index.html`).
The backend verifies the ID token server-side before ever trusting it.

```mermaid
sequenceDiagram
    participant U as User
    participant G as Google Identity Services
    participant F as React Frontend
    participant B as Django Backend (GoogleSignInView)
    participant DB as PostgreSQL

    U->>F: Click "Sign in with Google"
    F->>G: Render official Google button (GIS script)
    U->>G: Choose Google account, grant consent
    G-->>F: credential (signed ID token JWT)
    F->>B: POST /api/v1/auth/google {credential}
    B->>G: google-auth: verify_oauth2_token(credential, GOOGLE_CLIENT_ID)
    alt invalid / tampered token
        G-->>B: verification fails
        B-->>F: 401 Invalid Google credential
    else verified
        G-->>B: payload {email, name, picture, email_verified}
        B->>DB: find_or_create User by email
        alt new user
            B->>DB: create user — role=customer, is_verified=true,<br/>unusable password (Google-only login)
        end
        B->>B: issue_tokens() — same JWT pair as password login
        B-->>F: 200 {access_token, refresh_token, user}
        F->>F: useAuthStore.login() — identical to normal login
        F->>U: Redirect to homepage
    end
```

## Concept: OTP (signup verification & forgot password)

OTPs are 6-digit codes stored in Redis with a 5-minute TTL under key
`otp:{email|phone}` — never persisted in the database, and deleted
immediately on successful use.

```mermaid
sequenceDiagram
    participant U as User
    participant F as Frontend
    participant B as Backend
    participant R as Redis
    participant Mail as Gmail SMTP
    participant WA as Meta WhatsApp API

    U->>F: Submit signup form / "Forgot password"
    F->>B: POST /auth/signup  or  POST /auth/forgot-password
    B->>B: generate 6-digit OTP
    B->>R: SET otp:{identifier} = code, EX 300s
    alt identifier is email
        B->>Mail: send_otp_email() — HTML email
    else identifier is phone
        B->>WA: send_whatsapp_message() — OTP text message
    end
    B-->>F: 200 (always 200 for forgot-password, to prevent email enumeration)

    U->>F: Enter the 6-digit code + new password
    F->>B: POST /auth/verify-otp-reset {identifier, otp, new_password}
    B->>R: GET otp:{identifier}
    alt code matches and not expired
        R-->>B: stored code
        B->>R: DEL otp:{identifier}
        B->>B: set_password(new_password)
        B-->>F: 200 Password reset successful
    else mismatch or expired
        B-->>F: 400 Invalid or expired OTP
    end
```

## Concept: AI Chatbot

A floating chat widget (`components/ai/AIChatWidget.jsx`) available on every
page once logged in, backed by Claude with a ShopAll-specific system prompt.
Conversation history is capped to the last 10 turns before each call, to keep
the context window bounded.

```mermaid
sequenceDiagram
    participant U as User
    participant W as AIChatWidget
    participant B as Backend (SupportChatView)
    participant C as Anthropic Claude API

    U->>W: Open chat, type a question
    W->>B: POST /api/v1/ai/support-chat<br/>{message, conversation_history}
    B->>B: Trim history to last 10 turns
    B->>C: messages.create(system=ShopAll persona, messages=[...history, message])
    alt Claude API unavailable / no API key
        C-->>B: error
        B-->>W: 500 "AI service unavailable: chat failed"
        W->>U: Friendly fallback message, chat still usable
    else success
        C-->>B: assistant reply
        B-->>W: 200 {reply, updated_history}
        W->>U: Renders reply bubble, history kept in local state
    end
```

## Concept: AI Shopping List Scanner

Upload a photo or PDF of a printed shopping list; Claude reads it and
matches each line item against the live product catalog in a two-phase call.

```mermaid
flowchart TD
    A[User uploads JPEG/PNG/WebP/PDF, max 10MB] --> B{File type & size valid?}
    B -- No --> Z[400 error, file rejected]
    B -- Yes --> C["Phase 1: Claude Vision<br/>extract_items_from_document()"]
    C --> D["Claude returns JSON array<br/>of item names found on the page"]
    D --> E["Fetch up to 500 active products<br/>(id, name, price, tags)"]
    E --> F["Phase 2: Claude Catalog Matching<br/>match_items_to_catalog()"]
    F --> G["Claude returns:<br/>matched [{item, product_id, confidence}]<br/>unmatched [item, ...]"]
    G --> H[Frontend shows matched items<br/>with high/medium/low confidence badges]
    G --> I[Unmatched items listed<br/>for manual search]
    H --> J["'Add all matched to cart' button"]
    J --> K[POST /cart/add for each matched product]
```

## Concept: Recommendation Engine

`products/recommendations.py` powers the **"Recommended for you"** /
**"Trending now"** section on the homepage.

```mermaid
flowchart TD
    A[GET /products/recommendations] --> B{User authenticated?}
    B -- No --> T[Trending strategy:<br/>best-sellers + featured products,<br/>ranked by units sold]
    B -- Yes --> C[Build category-affinity profile:<br/>count categories from order history<br/>+ recently viewed products]
    C --> D{Any history at all?}
    D -- No --> T
    D -- Yes --> E[Rank affinity categories<br/>by frequency, most relevant first]
    E --> F[For each category, in order:<br/>fetch unpurchased in-stock products,<br/>ranked by units sold]
    F --> G{Reached 12 products?}
    G -- No --> H[Top up remainder with<br/>global trending products]
    G -- Yes --> I[Return up to 12 products,<br/>strategy = 'personalized']
    H --> I
    T --> I2[Return up to 12 products,<br/>strategy = 'trending']
```

Example: a customer who bought a webcam gets recommended other Electronics
items (keyboards, power banks, USB-C cables) ranked by popularity — verified
end-to-end during development (see the recommendations section of `help.txt`
for the seeded demo accounts you can reproduce this with).

## Concept: Order Placement & Automatic WhatsApp Billing

Placing an order is a single atomic transaction; the WhatsApp bill is sent
**after** the transaction commits and never blocks or rolls back the order.

```mermaid
sequenceDiagram
    participant U as User
    participant F as Frontend (CartPage)
    participant B as Backend (PlaceOrderView)
    participant DB as PostgreSQL
    participant WA as Meta WhatsApp Cloud API

    U->>F: Click "Buy Now" (optional discount code applied)
    F->>B: POST /api/v1/orders/place {discount_code?}
    B->>DB: Fetch cart items + validate stock for each
    alt insufficient stock
        B-->>F: 400 Insufficient stock for {product}
    else stock OK
        B->>DB: Validate discount (exists, active, not expired,<br/>under usage limit, min order met)
        Note over B,DB: All in one transaction.atomic() block
        B->>DB: Create Order + OrderItem rows (price snapshots)
        B->>DB: Decrement product.stock for each item
        B->>DB: Increment discount.uses_count
        B->>DB: Delete all cart items for user
        DB-->>B: Commit
        B-->>F: 200 {order_number, totals, status, whatsapp_sent: pending}

        Note over B,WA: Outside the DB transaction — never blocks the order
        B->>B: build_order_receipt_message(order) — itemized bill text
        B->>WA: POST /{phone_number_id}/messages<br/>to: E.164 formatted whatsapp_number
        alt WhatsApp send succeeds
            WA-->>B: 200
            B->>DB: order.whatsapp_sent = true
        else WhatsApp fails / not configured
            WA-->>B: error or timeout
            B->>DB: order.whatsapp_sent = false
            Note over B: Order already succeeded — failure is silent to the user
        end
    end
    F->>U: Redirect to Order History, showing order number + total
```

The bill text includes the order number, an itemized line per product
(quantity × unit price), subtotal, discount, and total — see
`integrations/whatsapp.py::build_order_receipt_message()`.

## Concept: Role-Based Access Control

Four roles form a strict hierarchy. `accounts/permissions.py` implements the
dependency chain; `adminpanel/views.py` and the frontend's `AdminRoute` /
`UserTable` both honor it.

```mermaid
flowchart LR
    customer["customer<br/>(default role)"] --> manager["manager<br/>+ dashboard, limited product edits"]
    manager --> admin["admin<br/>+ full product & discount CRUD"]
    admin --> super_admin["super_admin<br/>+ change any user's role<br/>+ activate/deactivate accounts"]

    subgraph Enforcement
        IsAdminOrAbove["IsAdminOrAbove permission<br/>(manager, admin, super_admin)"]
        IsSuperAdmin["IsSuperAdmin permission<br/>(super_admin only)"]
    end

    manager -.satisfies.-> IsAdminOrAbove
    admin -.satisfies.-> IsAdminOrAbove
    super_admin -.satisfies.-> IsAdminOrAbove
    super_admin -.satisfies.-> IsSuperAdmin
```

---

## Environment variables

Every variable below has a placeholder in `Backend/.env.example` and/or
`Frontend/.env.example` — copy to `.env` and fill in real values yourself
(none are committed). Full setup notes (e.g. where to get a Google Client ID)
are in `help.txt` §3.

| Variable | Where | Purpose |
|---|---|---|
| `SECRET_KEY`, `JWT_SECRET_KEY` | Backend | Django + JWT signing secrets |
| `DATABASE_URL` | Backend | PostgreSQL connection string (falls back to SQLite if unset) |
| `REDIS_URL` | Backend | OTP cache |
| `ALLOWED_HOSTS`, `ALLOWED_ORIGINS` | Backend | Host/CORS allow-lists |
| `GMAIL_USER`, `GMAIL_APP_PASSWORD` | Backend | OTP email delivery |
| `WHATSAPP_ACCESS_TOKEN`, `WHATSAPP_PHONE_NUMBER_ID`, `WHATSAPP_VERIFY_TOKEN` | Backend | Automatic bill delivery via Meta WhatsApp Cloud API |
| `ANTHROPIC_API_KEY`, `CLAUDE_MODEL` | Backend | AI chatbot + list scanner |
| `GOOGLE_CLIENT_ID` | Backend | Verifies Google ID tokens server-side |
| `VITE_API_BASE_URL` | Frontend | API base path (default `/api/v1`) |
| `VITE_GOOGLE_CLIENT_ID` | Frontend | Same Client ID as backend — renders the Google button |
| `POSTGRES_DB/USER/PASSWORD` | root `.env` | Docker Compose Postgres container |

## What's implemented (PRD Phase 1 scope + extras)

- JWT auth with bcrypt password hashing, Redis-backed OTP (signup
  verification, forgot password via email or WhatsApp), **and Google
  Sign-In** issuing the same JWT pair.
- Product catalog: categories, search, pagination, view tracking,
  personalized homepage (recently viewed + previous order items),
  **200 seeded demo products (50 per category)**.
- **Recommendation engine**: category-affinity personalized recommendations
  for returning users, trending fallback for new/anonymous users.
- Cart: add/update/remove/clear with stock validation.
- Discount codes: percentage/flat, expiry, usage limits, min order value.
- Orders: placement with stock decrement, discount application, **automatic
  WhatsApp bill/receipt dispatch**, order history.
- AI: a chatbot widget (Claude, bounded conversation history) and two-phase
  Claude shopping-list scanning (extract → catalog match).
- Admin dashboard: metrics, top products, category revenue, recent orders,
  low-stock alerts, user role management, product CRUD, discount CRUD —
  all behind role-based access control (customer < manager < admin <
  super_admin).
- Full React frontend: auth pages (incl. Google Sign-In), home/category/
  search/product pages, cart & checkout, order history, AI chat widget +
  list scanner, recommendations section, admin dashboard with tabs, route
  guards (guest/private/admin).
- `seed_demo` management command: 4 categories × 50 products, 3 discount
  codes, and demo super_admin/admin/manager/customer accounts — credentials
  in `help.txt`.
