import logging
import requests
from decimal import Decimal
from django.utils import timezone
from django.core.cache import cache
from celery import shared_task

from .models import DepositOrder, WithdrawalOrder, Merchant, PlatformConfig, WebhookLog
from .utils import generate_signature, WatchPayClient

logger = logging.getLogger(__name__)

# Retry intervals: 0s, 5m, 10m, 15m, 20m
RETRY_INTERVALS = [0, 300, 600, 900, 1200]


# =====================================================================
# DEPOSIT WEBHOOK Delivery
# =====================================================================

@shared_task(bind=True, max_retries=4)
def forward_deposit_webhook(self, deposit_order_id):
    """
    Celery task to send deposit status notification callback to the merchant's notify_url.
    Retries up to 5 times (total) at 0, 5m, 10m, 15m, 20m intervals on failure.
    """
    try:
        order = DepositOrder.objects.get(id=deposit_order_id)
    except DepositOrder.DoesNotExist:
        logger.error(f"Deposit order {deposit_order_id} not found for webhook forwarding")
        return
        
    merchant = order.merchant
    if not order.notify_url:
        logger.warning(f"No notify_url configured for deposit order {order.platform_order_id}")
        return
        
    # Construct merchant payload
    payload = {
        "merchant_order_id": order.merchant_order_id,
        "platform_order_id": order.platform_order_id,
        "amount": float(order.amount),
        "actual_amount": float(order.actual_amount),
        "currency": order.currency,
        "status": order.status,
        "utr": order.utr or '',
        "ext": order.ext or '',
        "timestamp": int(timezone.now().timestamp() * 1000)
    }
    
    # Sign callback payload using Merchant's api_secret so they can verify it
    payload['sign'] = generate_signature(payload, merchant.api_secret)
    
    # Log outbound attempt
    log = WebhookLog.objects.create(
        direction='OUTBOUND',
        order_type='DEPOSIT',
        payload=payload
    )
    
    headers = {'Content-Type': 'application/json'}
    try:
        logger.info(f"Forwarding deposit webhook to {order.notify_url}: {payload}")
        response = requests.post(order.notify_url, json=payload, headers=headers, timeout=10)
        
        log.response_sent = f"HTTP {response.status_code}: {response.text[:200]}"
        log.save()
        
        if response.status_code == 200 and response.text.strip().lower() == 'success':
            logger.info(f"Webhook successfully delivered to {order.notify_url}")
            return "SUCCESS"
        else:
            raise Exception(f"Invalid merchant response: HTTP {response.status_code}, body: {response.text}")
            
    except Exception as e:
        logger.warning(f"Deposit webhook delivery failed (attempt {self.request.retries + 1}): {e}")
        log.response_sent = f"Failed: {str(e)}"
        log.save()
        
        # Calculate retry countdown
        if self.request.retries < len(RETRY_INTERVALS) - 1:
            countdown = RETRY_INTERVALS[self.request.retries + 1]
            raise self.retry(exc=e, countdown=countdown)
        else:
            logger.error(f"Max retries reached for deposit order {order.platform_order_id} webhook delivery")
            return "FAILED"


def forward_deposit_webhook_sync(deposit_order_id):
    """
    Synchronous fallback runner for quick local non-celery testing.
    """
    logger.info(f"[SYNC FALLBACK] Executing deposit webhook for {deposit_order_id}")
    try:
        order = DepositOrder.objects.get(id=deposit_order_id)
        merchant = order.merchant
        if not order.notify_url:
            return
            
        payload = {
            "merchant_order_id": order.merchant_order_id,
            "platform_order_id": order.platform_order_id,
            "amount": float(order.amount),
            "actual_amount": float(order.actual_amount),
            "currency": order.currency,
            "status": order.status,
            "utr": order.utr or '',
            "ext": order.ext or '',
            "timestamp": int(timezone.now().timestamp() * 1000)
        }
        payload['sign'] = generate_signature(payload, merchant.api_secret)
        
        WebhookLog.objects.create(direction='OUTBOUND', order_type='DEPOSIT', payload=payload, response_sent="[SYNC RUNNER] Sent")
        requests.post(order.notify_url, json=payload, timeout=8)
    except Exception as e:
        logger.error(f"[SYNC FALLBACK] Failed deposit webhook: {e}")


# =====================================================================
# PAYOUT WEBHOOK Delivery
# =====================================================================

@shared_task(bind=True, max_retries=4)
def forward_payout_webhook(self, withdrawal_order_id):
    """
    Celery task to send payout/withdrawal status notification callback to the merchant's notify_url.
    Retries up to 5 times at 0, 5m, 10m, 15m, 20m intervals on failure.
    """
    try:
        order = WithdrawalOrder.objects.get(id=withdrawal_order_id)
    except WithdrawalOrder.DoesNotExist:
        logger.error(f"Withdrawal order {withdrawal_order_id} not found for webhook forwarding")
        return
        
    merchant = order.merchant
    
    # Payout notify url comes from the order or falls back to merchant configuration
    notify_url = order.notify_url or merchant.notify_url
    if not notify_url:
        logger.warning(f"No notify_url configured for withdrawal order {order.platform_order_id}")
        return
        
    payload = {
        "merchant_order_id": order.merchant_order_id,
        "platform_order_id": order.platform_order_id,
        "amount": float(order.amount),
        "currency": order.currency,
        "status": order.status,
        "utr": order.utr or '',
        "fail_reason": order.fail_reason or '',
        "ext": order.ext or '',
        "timestamp": int(timezone.now().timestamp() * 1000)
    }
    
    payload['sign'] = generate_signature(payload, merchant.api_secret)
    
    log = WebhookLog.objects.create(
        direction='OUTBOUND',
        order_type='WITHDRAWAL',
        payload=payload
    )
    
    headers = {'Content-Type': 'application/json'}
    try:
        logger.info(f"Forwarding payout webhook to {notify_url}: {payload}")
        response = requests.post(notify_url, json=payload, headers=headers, timeout=10)
        
        log.response_sent = f"HTTP {response.status_code}: {response.text[:200]}"
        log.save()
        
        if response.status_code == 200 and response.text.strip().lower() == 'success':
            logger.info(f"Payout webhook successfully delivered to {notify_url}")
            return "SUCCESS"
        else:
            raise Exception(f"Invalid merchant response: HTTP {response.status_code}")
            
    except Exception as e:
        logger.warning(f"Payout webhook delivery failed (attempt {self.request.retries + 1}): {e}")
        log.response_sent = f"Failed: {str(e)}"
        log.save()
        
        if self.request.retries < len(RETRY_INTERVALS) - 1:
            countdown = RETRY_INTERVALS[self.request.retries + 1]
            raise self.retry(exc=e, countdown=countdown)
        else:
            logger.error(f"Max retries reached for payout order {order.platform_order_id} webhook delivery")
            return "FAILED"


def forward_payout_webhook_sync(withdrawal_order_id):
    """
    Synchronous fallback runner for quick local non-celery testing.
    """
    logger.info(f"[SYNC FALLBACK] Executing payout webhook for {withdrawal_order_id}")
    try:
        order = WithdrawalOrder.objects.get(id=withdrawal_order_id)
        merchant = order.merchant
        notify_url = order.notify_url or merchant.notify_url
        if not notify_url:
            return
            
        payload = {
            "merchant_order_id": order.merchant_order_id,
            "platform_order_id": order.platform_order_id,
            "amount": float(order.amount),
            "currency": order.currency,
            "status": order.status,
            "utr": order.utr or '',
            "fail_reason": order.fail_reason or '',
            "ext": order.ext or '',
            "timestamp": int(timezone.now().timestamp() * 1000)
        }
        payload['sign'] = generate_signature(payload, merchant.api_secret)
        
        WebhookLog.objects.create(direction='OUTBOUND', order_type='WITHDRAWAL', payload=payload, response_sent="[SYNC RUNNER] Sent")
        requests.post(notify_url, json=payload, timeout=8)
    except Exception as e:
        logger.error(f"[SYNC FALLBACK] Failed payout webhook: {e}")


# =====================================================================
# SCHEDULED TASK: Upstream WatchPay Balance Synchronizer
# =====================================================================

@shared_task
def sync_rspay_balance():
    """
    Runs periodically every 5 minutes to query available/pending amounts
    from the upstream WatchPay gateway and caches it.
    (Task name kept for backwards compatibility with Celery Beat schedule.)
    """
    config = PlatformConfig.get_solo()
    if not config.watchpay_mch_id or not (config.watchpay_payout_key or config.watchpay_payin_key):
        logger.info("Upstream WatchPay sync bypassed: PlatformConfig credentials not set.")
        return

    client = WatchPayClient(
        base_url=config.watchpay_base_url,
        mch_id=config.watchpay_mch_id,
        payin_key=config.watchpay_payin_key,
        payout_key=config.watchpay_payout_key,
        pay_type=config.watchpay_pay_type,
        default_bank_code=config.watchpay_bank_code,
    )

    try:
        res = client.query_balance(timeout=5.0)
        if str(res.get('respCode', '')) == 'SUCCESS':
            available = float(res.get('availableAmount') or res.get('balance') or 0.00)
            pending = float(res.get('frozenAmount') or res.get('pendingAmount') or 0.00)
            balance_cache = {
                "available": available,
                "pending": pending,
                "total": available + pending,
                "mode": "WatchPay Live"
            }
            cache.set('watchpay_balance_cache', balance_cache, 600)
            cache.set('rspay_balance_cache', balance_cache, 600)
            logger.info(f"Successfully synced WatchPay balance: {balance_cache}")
            return "SUCCESS"
        else:
            logger.warning(f"WatchPay balance sync rejected: {res}")
            return "REJECTED"
    except Exception as ex:
        logger.error(f"WatchPay balance sync failed to connect: {ex}")
        return "FAILED"


@shared_task
def auto_expire_pending_deposits():
    """
    Periodic task to check pending deposits older than deposit_expiry_minutes (default 60 min).
    Queries WatchPay /query/pay (in small batches, 2.5s timeout):
    - If WatchPay confirms paid (tradeResult == '1'), atomically approves & credits wallet.
    - Otherwise marks status='FAILED' with admin_note='Expired after 1 hour (unpaid)'.
    """
    from .watchpay_views import approve_watchpay_deposit_atomic
    config = PlatformConfig.get_solo()
    expiry_minutes = max(int(config.deposit_expiry_minutes or 60), 1)
    cutoff = timezone.now() - timezone.timedelta(minutes=expiry_minutes)
    expired_orders = list(
        DepositOrder.objects.filter(
            status='PENDING',
            created_at__lt=cutoff
        ).order_by('created_at')[:20]
    )

    if not expired_orders:
        return "NO_EXPIRED_ORDERS"

    use_live = bool(config.watchpay_enabled and config.watchpay_mch_id and config.watchpay_payin_key)
    client = None
    if use_live:
        client = WatchPayClient(
            base_url=config.watchpay_base_url,
            mch_id=config.watchpay_mch_id,
            payin_key=config.watchpay_payin_key,
            payout_key=config.watchpay_payout_key,
            pay_type=config.watchpay_pay_type,
        )

    approved_count = 0
    expired_count = 0
    for order in expired_orders:
        try:
            if client and order.gateway == 'watchpay':
                res = client.query_payin_order(order.platform_order_id, timeout=2.5)
                if str(res.get('respCode', '')) == 'SUCCESS' and str(res.get('tradeResult', '')) == '1':
                    credited = approve_watchpay_deposit_atomic(
                        platform_order_id=order.platform_order_id,
                        utr=res.get('utr') or res.get('orderNo') or '',
                        gateway_order_no=res.get('orderNo') or order.gateway_order_no or '',
                        actual_amount=res.get('amount') or res.get('trade_amount') or order.amount,
                        raw_payload=res,
                        admin_note='Auto-approved via WatchPay expiry check'
                    )
                    if credited:
                        approved_count += 1
                    continue

            updated = DepositOrder.objects.filter(id=order.id, status='PENDING').update(
                status='FAILED',
                completed_at=timezone.now(),
                admin_note=f'Expired after {expiry_minutes} minutes (unpaid)'
            )
            if updated == 1:
                expired_count += 1
                try:
                    forward_deposit_webhook.delay(order.id)
                except Exception:
                    forward_deposit_webhook_sync(order.id)
                logger.info(f"Expired unpaid deposit order {order.platform_order_id}")
        except Exception as e:
            logger.error(f"Error during auto-expiration of order {order.platform_order_id}: {e}")

    return f"APPROVED_{approved_count}_EXPIRED_{expired_count}"
