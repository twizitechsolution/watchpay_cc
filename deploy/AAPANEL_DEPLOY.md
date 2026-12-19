# WatchPay (`https://watchpay.cc`) — Step-by-Step aaPanel + MySQL Deployment Guide

## Step 1: Point Domain DNS
Point your domain DNS `A` records to your VPS IP address:
- `@` → `YOUR_VPS_IP`
- `www` → `YOUR_VPS_IP`

## Step 2: Create Website & SSL in aaPanel
1. Go to **aaPanel → Website → Add Site**
2. **Domain Name:** `watchpay.cc` (and add `www.watchpay.cc`)
3. **Root directory:** `/www/wwwroot/watchpay.cc`
4. **PHP Version:** `Pure static` (backend runs via Python Gunicorn)
5. After creating the site, click **SSL → Let's Encrypt → Apply** and enable **Force HTTPS** (mandatory for WatchPay real-time webhooks).

## Step 3: Create MySQL Database in aaPanel
1. Go to **aaPanel → Databases → Add Database**
2. Settings:
   - **Database Name:** `watchpay_db`
   - **Username:** `watchpay_user`
   - **Password:** *(copy and save a strong password)*
   - **Charset:** `utf8mb4`
3. *(Optional)* Open **phpMyAdmin** and import `deploy/watchpay_mysql_schema.sql`, **OR** simply let Django `migrate` create all tables cleanly in Step 5.

## Step 4: Upload Project Files
Upload the project (`backend/`, `frontend/dist/`, `deploy/`) into `/www/wwwroot/watchpay.cc/`:
- **Frontend built files:** `/www/wwwroot/watchpay.cc/frontend/dist/`
- **Backend:** `/www/wwwroot/watchpay.cc/backend/`
- **Deploy scripts:** `/www/wwwroot/watchpay.cc/deploy/`

Create `/www/wwwroot/watchpay.cc/.env` (copy from `deploy/.env.production.example`):
```env
SECRET_KEY=REPLACE_WITH_LONG_RANDOM_DJANGO_SECRET_KEY
DEBUG=False
ALLOWED_HOSTS=watchpay.cc,www.watchpay.cc,127.0.0.1,localhost
CORS_ORIGINS=https://watchpay.cc,https://www.watchpay.cc
DATABASE_URL=mysql://watchpay_user:YOUR_MYSQL_PASSWORD@127.0.0.1:3306/watchpay_db
CELERY_BROKER_URL=redis://127.0.0.1:6379/0
REDIS_URL=redis://127.0.0.1:6379/0
```

## Step 5: Install Python Packages & Migrate MySQL
Open **aaPanel → Terminal** and run:
```bash
cd /www/wwwroot/watchpay.cc/backend
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py createsuperuser
```
*(If you imported `watchpay_mysql_schema.sql` first, run `python manage.py migrate --fake-initial` instead of `python manage.py migrate`.)*

## Step 6: Run Backend with Supervisor (Auto-Restart)
1. Install **Supervisor** from **aaPanel → App Store** (if not installed).
2. Add a new Daemon in Supervisor:
   - **Name:** `watchpay-backend`
   - **Run Dir:** `/www/wwwroot/watchpay.cc/backend`
   - **Start Command:** `bash /www/wwwroot/watchpay.cc/deploy/start_backend.sh`
3. Start it and confirm Gunicorn is listening on `127.0.0.1:8000`.

## Step 7: Configure aaPanel Nginx
1. Go to **aaPanel → Website → `watchpay.cc` → Config**.
2. Replace the `root` / `location` section using [aapanel_nginx.conf](aapanel_nginx.conf).
3. Click **Save** and reload Nginx.

## Step 8: Configure WatchPay Live Credentials
1. Open **`https://watchpay.cc/#/admin/login`** and sign in with your superuser (setup 2FA on first login).
2. Go to **Platform Settings**:
   - **watchpay_enabled:** Enabled (`✓`)
   - **watchpay_base_url:** `https://api.wataiglobal.com`
   - **watchpay_mch_id:** `100666328`
   - **watchpay_payin_key:** *(your WatchPay Payin Secret Key)*
   - **watchpay_payout_key:** *(your WatchPay Payout Secret Key — required for balance & payouts)*
   - **watchpay_pay_type:** `101`
   - **site_base_url:** `https://watchpay.cc`
   - **deposit_expiry_minutes:** `60`
3. Click **Save WatchPay Settings** → **Test WatchPay Connection**.

## Step 9: Add 1-Hour Unpaid Deposit Expiry Cron Job
Go to **aaPanel → Cron → Add Task**:
- **Type:** Shell Script
- **Name:** `watchpay-expire-orders`
- **Schedule:** Every **5 minutes**
- **Command:**
```bash
cd /www/wwwroot/watchpay.cc/backend && source venv/bin/activate && python manage.py shell -c "from gateway.tasks import auto_expire_pending_deposits; print(auto_expire_pending_deposits())"
```

## Live URLs Checklist
- **Merchant Login (Chinese default + EN toggle):** `https://watchpay.cc/`
- **Admin Console (English only):** `https://watchpay.cc/#/admin/login`
- **WatchPay Pay-in Webhook:** `https://watchpay.cc/api/watchpay_notify.php`
- **WatchPay Pay-out Webhook:** `https://watchpay.cc/api/watchpay_payout_notify.php`
- **WatchPay Return URL:** `https://watchpay.cc/pay_return.php`
