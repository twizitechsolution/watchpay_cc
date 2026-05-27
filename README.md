# PayNex | White-Label Payment Aggregator SaaS Platform

PayNex is a full-stack, enterprise-grade white-label payment gateway SaaS platform. It functions as a secure payment aggregator sitting between an upstream processor (RSPay) and multiple sub-merchant clients, managing user credentials, digital ledgers, and transactions.

---

## ⚡ Key Features

1. **Dual Portal Frontends**:
   - **Merchant Portal**: Dashboard tracking wallet balances, 7-day volume graphs, filtered pay-in/pay-out history tables, API credentials masking, and bank payout forms.
   - **Super Admin Console**: Platform metrics tracking cross-merchant volumes, direct merchant CRUD, live RSPay balance monitor widget, and platform settings.
2. **Robust Security**:
   - **Header Authentication**: Secure API verification checking `X-Api-Key` and `X-Api-Secret`.
   - **Request Hashing**: Mandatory SHA256 parameter signature checks (ASCII ascending).
   - **Double-Spend Guard**: Atomic PostgreSQL transactions and row locking (`select_for_update`) during balance deduction.
   - **IP Whitelisting**: Strict source verification constraints.
3. **Local Developer Sandbox**:
   - Built-in **RSPay Simulator** and gorgeous simulated **Cashier Page** enabling out-of-the-box local testing of callbacks and UTR entry without live credentials.
4. **Asynchronous Processing**:
   - Celery background workers and Redis queues for handling outbound callbacks with a 5-stage exponential retry backoff.

---

## 🛠️ Technology Stack

- **Backend**: Django & Django REST Framework (Python)
- **Frontend**: React + Vite + TailwindCSS (served via Nginx reverse proxy)
- **Database**: PostgreSQL 15
- **Broker / Task Queue**: Celery & Redis 7
- **Auth**: JWT (SimpleJWT)
- **Deployment**: Docker & Docker Compose

---

## 🚀 Getting Started & Launching

The entire environment is configured to launch with a single Docker command, running all dependencies inside isolated Linux environments.

### 1. Prerequisites
Ensure you have [Docker](https://docs.docker.com/get-docker/) and [Docker Compose](https://docs.docker.com/compose/install/) installed.

### 2. Configure Environment
1. Copy the reference environment file to `.env`:
   ```bash
   cp .env.example .env
   ```
2. Adjust variables as desired. Leaving the `RSPay Credentials` section empty automatically launches the platform in **Sandbox Simulator Mode**, which is ideal for testing!

### 3. Launch with Docker Compose
Run the following command in the root workspace directory:
```bash
docker-compose up --build
```
This builds and boots all services:
- `db`: PostgreSQL database on port `5432`
- `redis`: Redis broker on port `6379`
- `backend`: Django API server on port `8000`
- `celery_worker` & `celery_beat`: Webhook processing pipelines
- `frontend`: Vite React portal served by Nginx on port `80`

### 4. Admin Access
Upon first launch, the Docker backend automatically runs migrations and initializes a default Super Administrator user:
- **Admin Console URL**: `http://localhost/admin/` or `http://localhost/#/admin/`
- **Username**: `admin`
- **Password**: `admin`

---

## 🧪 Testing the Transaction Flow (Local Sandbox)

No live RSPay credentials are required to test the entire end-to-end payment aggregation flow. Follow these steps:

1. **Log in as Super Admin**:
   - Go to `http://localhost/#/admin/login` and enter `admin` / `admin`.
2. **Create a Merchant Client**:
   - Navigate to the **Merchants (CRUD)** tab, click **Add Merchant Client**, fill in details, and initialize their portal credentials (e.g., username: `PAYNEX_M001`, password: `PayNexTempPassword123!`).
   - Copy the generated `X-Api-Key` and `X-Api-Secret` variables shown on the screen.
3. **Log in as the Merchant**:
   - Go to `http://localhost/#/merchant/login` and enter `PAYNEX_M001` / `PayNexTempPassword123!`.
4. **Trigger a Payment Collect Order**:
   - Use our integration SDK script `test_gateway.py`. Open it and replace `API_KEY` and `API_SECRET` with the merchant keys you copied, then run it:
     ```bash
     python test_gateway.py
     ```
   - Alternatively, use the included **Postman Collection** (`postman_collection.json`) to call `POST /api/v1/pay/create`.
5. **Simulate Customer Checkout**:
   - The API response contains a `pay_url` pointing to our local sandbox cashier: `http://localhost/mock/cashier/<platform_order_id>/`.
   - Open this cashier link in your browser. It renders a clean cashier screen.
   - Enter a simulated 12-digit UTR and click **Simulate Payment Completion**.
   - This fires our secure `/webhook/rspay/deposit/` endpoint locally, updating the database and crediting the Merchant's available wallet balance.
6. **Trigger Payout / Bank Settlement**:
   - Go to the merchant dashboard, open the **Withdraw Funds** page, enter your bank credentials, and request a settlement. PayNex deducts the balance atomically and fires the payout channel!

---

## 🔐 Signature Hashing Specifications

All public client calls require requests to be signed using the merchant's `api_secret`.

### Algorithm
1. Filter out the `sign` key from parameters.
2. Exclude parameters containing empty strings or `None` values.
3. Sort all remaining parameter keys alphabetically (ASCII ascending).
4. Join them into a URL query-like format: `key=value&key=value`.
5. Append `&key=<secret_key>` to the end.
6. Generate a SHA256 hash of the final string and convert the result into a **lowercase hex string**.

*Refer to `test_gateway.py` or the JavaScript and Python examples inside the Merchant Portal **Integration Guide** tab for concrete code snippets.*
