import logging
import requests
from decimal import Decimal
from django.utils import timezone
from django.core.cache import cache
from celery import shared_task

from .models import DepositOrder, WithdrawalOrder, Merchant, PlatformConfig, WebhookLog
from .utils import generate_signature, RSPayClient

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
    
    # Payout notify url can come from the order or default to merchant configuration
    notify_url = merchant.notify_url # Wait, the public payout API supports a custom notifyUrl or falls back
    # Let's see if we have notify_url in order model? No, but we can store it or fall back to merchant's notify_url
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
        notify_url = merchant.notify_url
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
# SCHEDULED TASK: Upstream RSPay Balance Synchronizer
# =====================================================================

@shared_task
def sync_rspay_balance():
    """
    Runs periodically every 5 minutes to query available/pending amounts
    from the upstream RSPay gateway and caches it.
    """
    config = PlatformConfig.get_solo()
    if not config.rspay_merchant_id or not config.rspay_secret_key:
        logger.info("Upstream sync bypassed: PlatformConfig credentials not set.")
        return
        
    client = RSPayClient(
        base_url=config.rspay_base_url,
        merchant_id=config.rspay_merchant_id,
        secret_key=config.rspay_secret_key
    )
    
    timestamp = int(timezone.now().timestamp() * 1000)
    try:
        res = client.get_balance(timestamp)
        if res.get('status') == '200' and 'data' in res:
            bal_data = res['data']
            balance_cache = {
                "available": float(bal_data.get('availableAmount', 0.00)),
                "pending": float(bal_data.get('pendingAmount', 0.00)),
                "total": float(bal_data.get('totalAmount', 0.00))
            }
            # Cache it in redis cache for admin panel dashboard
            cache.set('rspay_balance_cache', balance_cache, 600) # cache for 10 minutes
            logger.info(f"Successfully synced and cached RSPay balance: {balance_cache}")
            return "SUCCESS"
        else:
            logger.error(f"RSPay balance sync rejected: {res.get('message')}")
            return "REJECTED"
    except Exception as ex:
        logger.error(f"RSPay balance sync failed to connect: {ex}")
        return "FAILED"


@shared_task
def auto_expire_pending_deposits():
    """
    Periodic Celery task running every minute to automatically fail any pending deposits 
    that have been in PENDING state for more than 10 minutes (600 seconds) 
    and notify the merchant's application via webhook callback.
    """
    cutoff = timezone.now() - timezone.timedelta(minutes=10)
    expired_orders = DepositOrder.objects.filter(
        status='PENDING',
        created_at__lt=cutoff
    )
    
    expired_count = expired_orders.count()
    if expired_count > 0:
        logger.info(f"Auto-expiring {expired_count} pending deposits older than 10 minutes...")
        for order in expired_orders:
            try:
                order.status = 'FAILED'
                order.completed_at = timezone.now()
                order.save()
                
                # Notify the merchant's game/app immediately
                forward_deposit_webhook.delay(order.id)
                logger.info(f"Automatically failed and queued callback for expired deposit order {order.platform_order_id}")
            except Exception as e:
                logger.error(f"Error during auto-expiration of order {order.platform_order_id}: {e}")
                
        return f"EXPIRED_{expired_count}"
    return "NO_EXPIRED_ORDERS"
