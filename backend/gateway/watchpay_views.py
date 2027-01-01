import uuid
import logging
import html
from decimal import Decimal
from django.db import transaction
from django.http import HttpResponse, JsonResponse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.clickjacking import xframe_options_exempt
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny

from .models import PlatformConfig, Merchant, DepositOrder, WithdrawalOrder, WebhookLog
from .utils import (
    WatchPayClient,
    watchpay_sign,
    watchpay_verify,
    get_public_base_url,
    format_watchpay_amount,
)

logger = logging.getLogger(__name__)

SANDBOX_PAYIN_KEY = "SANDBOX_WATCHPAY_PAYIN_KEY"
SANDBOX_PAYOUT_KEY = "SANDBOX_WATCHPAY_PAYOUT_KEY"
SANDBOX_MCH_ID = "SANDBOX_MCH"


def get_watchpay_client(request, config: PlatformConfig):
    """
    Returns (WatchPayClient, is_sandbox).
    Zero hardcoded live merchant credentials — uses Admin Panel PlatformConfig.
    If WatchPay credentials are not yet configured, uses the built-in local mock sandbox.
    """
    if config.watchpay_mch_id and config.watchpay_payin_key:
        client = WatchPayClient(
            base_url=config.watchpay_base_url or "https://api.wataiglobal.com",
            mch_id=config.watchpay_mch_id,
            payin_key=config.watchpay_payin_key,
            payout_key=config.watchpay_payout_key or config.watchpay_payin_key,
            pay_type=config.watchpay_pay_type or "101",
            default_bank_code=config.watchpay_bank_code or "IDPT0001",
        )
        return client, False

    host = request.get_host() if request else "127.0.0.1:8000"
    mock_base = f"http://{host}/mock/watchpay"
    client = WatchPayClient(
        base_url=mock_base,
        mch_id=SANDBOX_MCH_ID,
        payin_key=SANDBOX_PAYIN_KEY,
        payout_key=SANDBOX_PAYOUT_KEY,
        pay_type=config.watchpay_pay_type or "101",
        default_bank_code=config.watchpay_bank_code or "IDPT0001",
    )
    return client, True


def check_deposit_anti_spam_limits(merchant: Merchant, user_name: str = None):
    """
    Enforces Anti-Spam limits in the last 60 minutes:
    - Max 5 PENDING orders per user/merchant
    - Max 8 non-approved (status != 'SUCCESS') orders per user/merchant
    Returns (allowed: bool, error_message: str | None)
    """
    cutoff = timezone.now() - timezone.timedelta(minutes=60)
    qs = DepositOrder.objects.filter(merchant=merchant, created_at__gte=cutoff)
    if user_name:
        qs_user = qs.filter(user_name=user_name)
    else:
        qs_user = qs

    pending_count = qs_user.filter(status='PENDING').count()
    if pending_count >= 5:
        return False, "Too many pending deposit orders (max 5 active pending orders per hour). Please complete or wait for existing orders to expire."

    unpaid_count = qs_user.exclude(status='SUCCESS').count()
    if unpaid_count >= 8:
        return False, "Too many unpaid deposit attempts (max 8 unpaid attempts per hour). Please try again later."

    return True, None


def approve_watchpay_deposit_atomic(
    platform_order_id: str,
    utr: str = "",
    gateway_order_no: str = "",
    actual_amount=None,
    raw_payload: dict = None,
    admin_note: str = "Auto-approved via WatchPay",
) -> bool:
    """
    Atomically approves a PENDING DepositOrder and credits the Merchant wallet exactly once.
    Returns True if this call credited the order, False if it was already processed.
    """
    with transaction.atomic():
        order = DepositOrder.objects.select_for_update().get(platform_order_id=platform_order_id)
        if order.status != 'PENDING':
            return False

        amt = Decimal(str(actual_amount)) if actual_amount not in (None, '', 0, '0') else order.amount
        merchant = Merchant.objects.select_for_update().get(id=order.merchant_id)

        fee_rate = merchant.deposit_fee_percent if merchant.deposit_fee_percent is not None else Decimal('7.50')
        fee = amt * (fee_rate / Decimal('100.0'))
        net_amount = amt - fee

        updated = DepositOrder.objects.filter(id=order.id, status='PENDING').update(
            status='SUCCESS',
            actual_amount=amt,
            fee_charged=fee,
            net_amount=net_amount,
            utr=str(utr or order.utr or ''),
            gateway_order_no=str(gateway_order_no or order.gateway_order_no or ''),
            rspay_order_id=str(gateway_order_no or order.rspay_order_id or ''),
            admin_note=admin_note,
            rspay_callback_raw=raw_payload or order.rspay_callback_raw,
            completed_at=timezone.now(),
        )
        if updated != 1:
            return False

        merchant.wallet_balance += net_amount
        merchant.save(update_fields=['wallet_balance', 'updated_at'])

    # Trigger outbound webhook to merchant's notify_url
    try:
        from .tasks import forward_deposit_webhook
        forward_deposit_webhook.delay(order.id)
    except Exception:
        from .tasks import forward_deposit_webhook_sync
        forward_deposit_webhook_sync(order.id)

    return True


def fail_watchpay_deposit_atomic(
    platform_order_id: str,
    gateway_order_no: str = "",
    raw_payload: dict = None,
    admin_note: str = "Payment failed via WatchPay",
) -> bool:
    with transaction.atomic():
        order = DepositOrder.objects.select_for_update().get(platform_order_id=platform_order_id)
        if order.status != 'PENDING':
            return False

        updated = DepositOrder.objects.filter(id=order.id, status='PENDING').update(
            status='FAILED',
            gateway_order_no=str(gateway_order_no or order.gateway_order_no or ''),
            admin_note=admin_note,
            rspay_callback_raw=raw_payload or order.rspay_callback_raw,
            completed_at=timezone.now(),
        )
        if updated != 1:
            return False

    try:
        from .tasks import forward_deposit_webhook
        forward_deposit_webhook.delay(order.id)
    except Exception:
        from .tasks import forward_deposit_webhook_sync
        forward_deposit_webhook_sync(order.id)

    return True


def process_watchpay_payout_callback_atomic(
    platform_order_id: str,
    trade_result: str,
    utr: str = "",
    gateway_order_no: str = "",
    fail_reason: str = "",
    raw_payload: dict = None,
) -> bool:
    """
    Atomically processes a WatchPay payout callback.
    - tradeResult == '1' -> SUCCESS
    - tradeResult in ('2', '3', '4') or failed -> FAILED (refunds amount + fee_charged once)
    """
    with transaction.atomic():
        order = WithdrawalOrder.objects.select_for_update().get(platform_order_id=platform_order_id)
        if order.status in ('SUCCESS', 'FAILED'):
            return False

        if str(trade_result) == '1':
            updated = WithdrawalOrder.objects.filter(id=order.id, status__in=('PENDING', 'PROCESSING')).update(
                status='SUCCESS',
                utr=str(utr or order.utr or ''),
                gateway_order_no=str(gateway_order_no or order.gateway_order_no or ''),
                rspay_order_id=str(gateway_order_no or order.rspay_order_id or ''),
                admin_note='Auto-completed via WatchPay',
                rspay_callback_raw=raw_payload or order.rspay_callback_raw,
                completed_at=timezone.now(),
            )
            if updated != 1:
                return False
            merchant = Merchant.objects.select_for_update().get(id=order.merchant_id)
            merchant.pending_balance = max(Decimal('0.00'), merchant.pending_balance - order.amount)
            merchant.save(update_fields=['pending_balance', 'updated_at'])
        elif str(trade_result) in ('2', '3', '4'):
            updated = WithdrawalOrder.objects.filter(id=order.id, status__in=('PENDING', 'PROCESSING')).update(
                status='FAILED',
                fail_reason=fail_reason or 'Payout failed at WatchPay',
                gateway_order_no=str(gateway_order_no or order.gateway_order_no or ''),
                admin_note='Auto-failed & refunded via WatchPay',
                rspay_callback_raw=raw_payload or order.rspay_callback_raw,
                completed_at=timezone.now(),
            )
            if updated != 1:
                return False
            merchant = Merchant.objects.select_for_update().get(id=order.merchant_id)
            refund_amount = order.amount + (order.fee_charged or Decimal('0.00'))
            merchant.pending_balance = max(Decimal('0.00'), merchant.pending_balance - order.amount)
            merchant.wallet_balance += refund_amount
            merchant.save(update_fields=['pending_balance', 'wallet_balance', 'updated_at'])
        else:
            return False

    try:
        from .tasks import forward_payout_webhook
        forward_payout_webhook.delay(order.id)
    except Exception:
        from .tasks import forward_payout_webhook_sync
        forward_payout_webhook_sync(order.id)

    return True


def _extract_payload(request) -> dict:
    """
    Accepts application/x-www-form-urlencoded POST or JSON body.
    """
    if request.POST:
        return {k: v for k, v in request.POST.items()}
    if isinstance(request.data, dict):
        return dict(request.data)
    return {}


# =====================================================================
# 1. WATCHPAY ASYNC WEBHOOK HANDLERS (STRICT MD5 VERIFICATION)
# =====================================================================

@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def watchpay_notify_webhook(request):
    """
    Inbound WatchPay Payin webhook handler.
    Paths: /api/watchpay_notify.php and /webhook/watchpay/deposit/
    """
    payload = _extract_payload(request)
    logger.info(f"[WATCHPAY PAYIN WEBHOOK] Received: {payload}")

    log = WebhookLog.objects.create(
        direction='INBOUND',
        order_type='DEPOSIT',
        payload=payload,
    )

    config = PlatformConfig.get_solo()
    payin_key = config.watchpay_payin_key if (config.watchpay_mch_id and config.watchpay_payin_key) else SANDBOX_PAYIN_KEY

    # STRICT MD5 signature verification — reject forged callbacks
    if not watchpay_verify(payload, payin_key):
        log.response_sent = "HTTP 400: invalid sign"
        log.save(update_fields=['response_sent'])
        logger.warning(f"[WATCHPAY SECURITY] Invalid MD5 sign on payin webhook! Payload: {payload}")
        return HttpResponse("invalid sign", status=400, content_type="text/plain")

    mch_order_no = payload.get('mchOrderNo') or payload.get('mch_order_no') or ''
    gateway_order_no = payload.get('orderNo') or ''
    trade_result = str(payload.get('tradeResult', ''))
    utr = payload.get('utr') or payload.get('merTransferId') or gateway_order_no
    amount = payload.get('amount') or payload.get('oriAmount') or payload.get('trade_amount')

    if not mch_order_no:
        log.response_sent = "HTTP 400: missing mchOrderNo"
        log.save(update_fields=['response_sent'])
        return HttpResponse("missing mchOrderNo", status=400, content_type="text/plain")

    try:
        if trade_result == '1':
            approve_watchpay_deposit_atomic(
                platform_order_id=mch_order_no,
                utr=utr,
                gateway_order_no=gateway_order_no,
                actual_amount=amount,
                raw_payload=payload,
                admin_note='Auto-approved via WatchPay',
            )
        elif trade_result in ('2', '3'):
            fail_watchpay_deposit_atomic(
                platform_order_id=mch_order_no,
                gateway_order_no=gateway_order_no,
                raw_payload=payload,
                admin_note=f'Failed via WatchPay webhook (tradeResult={trade_result})',
            )

        log.response_sent = "HTTP 200: success"
        log.save(update_fields=['response_sent'])
        return HttpResponse("success", status=200, content_type="text/plain")
    except DepositOrder.DoesNotExist:
        log.response_sent = f"HTTP 404: Order {mch_order_no} not found"
        log.save(update_fields=['response_sent'])
        return HttpResponse("order not found", status=404, content_type="text/plain")


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def watchpay_payout_notify_webhook(request):
    """
    Inbound WatchPay Payout webhook handler.
    Paths: /api/watchpay_payout_notify.php and /webhook/watchpay/payout/
    """
    payload = _extract_payload(request)
    logger.info(f"[WATCHPAY PAYOUT WEBHOOK] Received: {payload}")

    log = WebhookLog.objects.create(
        direction='INBOUND',
        order_type='WITHDRAWAL',
        payload=payload,
    )

    config = PlatformConfig.get_solo()
    payout_key = (
        (config.watchpay_payout_key or config.watchpay_payin_key)
        if config.watchpay_mch_id
        else SANDBOX_PAYOUT_KEY
    )

    if not watchpay_verify(payload, payout_key):
        log.response_sent = "HTTP 400: invalid sign"
        log.save(update_fields=['response_sent'])
        logger.warning(f"[WATCHPAY SECURITY] Invalid MD5 sign on payout webhook! Payload: {payload}")
        return HttpResponse("invalid sign", status=400, content_type="text/plain")

    mch_transfer_id = payload.get('merTransferId') or payload.get('mch_transferId') or payload.get('mchOrderNo') or ''
    gateway_order_no = payload.get('tradeNo') or payload.get('orderNo') or ''
    trade_result = str(payload.get('tradeResult', ''))
    utr = payload.get('utr') or gateway_order_no
    fail_reason = payload.get('errorMsg') or payload.get('failReason') or ''

    if not mch_transfer_id:
        log.response_sent = "HTTP 400: missing merTransferId"
        log.save(update_fields=['response_sent'])
        return HttpResponse("missing merTransferId", status=400, content_type="text/plain")

    try:
        process_watchpay_payout_callback_atomic(
            platform_order_id=mch_transfer_id,
            trade_result=trade_result,
            utr=utr,
            gateway_order_no=gateway_order_no,
            fail_reason=fail_reason,
            raw_payload=payload,
        )
        log.response_sent = "HTTP 200: success"
        log.save(update_fields=['response_sent'])
        return HttpResponse("success", status=200, content_type="text/plain")
    except WithdrawalOrder.DoesNotExist:
        log.response_sent = f"HTTP 404: Withdrawal {mch_transfer_id} not found"
        log.save(update_fields=['response_sent'])
        return HttpResponse("order not found", status=404, content_type="text/plain")


# =====================================================================
# 2. RETURN URL (page_url) — IFRAME BREAKOUT & REAL STATUS CHECK
# =====================================================================

@xframe_options_exempt
def watchpay_pay_return_page(request):
    """
    User return page after WatchPay checkout: /pay_return.php?order=<mch_order_no>
    Exempt from X-Frame-Options so WatchPay's iframe can load it and run the
    iOS Safari iframe-breakout script cleanly.
    """
    order_no = (request.GET.get('order') or '').strip()
    order = DepositOrder.objects.filter(platform_order_id=order_no).first() if order_no else None

    status_state = 'failed'
    title = 'Order Not Found'
    message = 'We could not find this payment order. Please check your transaction history.'
    redirect_url = '/'
    amount_display = ''

    if order:
        amount_display = f"₹{order.amount:.2f}"
        redirect_url = order.merchant.redirect_url or '/#/merchant/deposits'

        # If still pending, perform one quick server-side query to WatchPay (2.5s timeout)
        if order.status == 'PENDING':
            config = PlatformConfig.get_solo()
            client, _ = get_watchpay_client(request, config)
            res = client.query_payin_order(order.platform_order_id, timeout=2.5)
            if str(res.get('respCode', '')) == 'SUCCESS' and str(res.get('tradeResult', '')) == '1':
                approve_watchpay_deposit_atomic(
                    platform_order_id=order.platform_order_id,
                    utr=res.get('utr') or res.get('orderNo') or '',
                    gateway_order_no=res.get('orderNo') or order.gateway_order_no or '',
                    actual_amount=res.get('amount') or res.get('trade_amount') or order.amount,
                    raw_payload=res,
                    admin_note='Auto-approved via WatchPay return check',
                )
                order.refresh_from_db()
            elif str(res.get('respCode', '')) == 'SUCCESS' and str(res.get('tradeResult', '')) in ('2', '3'):
                fail_watchpay_deposit_atomic(
                    platform_order_id=order.platform_order_id,
                    gateway_order_no=res.get('orderNo') or order.gateway_order_no or '',
                    raw_payload=res,
                    admin_note='Failed via WatchPay return check',
                )
                order.refresh_from_db()

        if order.status == 'SUCCESS':
            status_state = 'approved'
            title = 'Payment Successful!'
            message = 'Your payment has been verified by the bank and credited to your wallet.'
        elif order.status == 'PENDING':
            status_state = 'pending'
            title = 'Verification Pending'
            message = 'We have not received bank confirmation yet. Wrong or fake UTR submissions will automatically fail and will not be credited.'
        else:
            status_state = 'failed'
            title = 'Payment Failed'
            message = order.admin_note or 'This payment could not be completed or has expired.'

    if status_state == 'approved':
        accent = '#10b981'
        bg_soft = '#ecfdf5'
        icon_svg = '<svg width="36" height="36" fill="none" stroke="#10b981" stroke-width="2.5" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M5 13l4 4L19 7"/></svg>'
    elif status_state == 'pending':
        accent = '#f59e0b'
        bg_soft = '#fffbeb'
        icon_svg = '<svg width="36" height="36" fill="none" stroke="#f59e0b" stroke-width="2.5" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z"/></svg>'
    else:
        accent = '#ef4444'
        bg_soft = '#fef2f2'
        icon_svg = '<svg width="36" height="36" fill="none" stroke="#ef4444" stroke-width="2.5" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" d="M6 18L18 6M6 6l12 12"/></svg>'

    safe_order = html.escape(order_no)
    safe_title = html.escape(title)
    safe_msg = html.escape(message)
    safe_redirect = html.escape(redirect_url, quote=True)
    safe_amount = html.escape(amount_display)

    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <script>
    if (window.top && window.top !== window.self) {{
      try {{ window.top.location.replace(window.location.href); }}
      catch (e) {{ try {{ window.top.location.href = window.location.href; }} catch (_e) {{}} }}
    }}
  </script>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{safe_title}</title>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: #f8fafc; margin: 0; display: flex; align-items: center; justify-content: center; min-height: 100vh; color: #0f172a; padding: 16px; box-sizing: border-box; }}
    .card {{ background: #fff; border: 1px solid #e2e8f0; border-radius: 16px; max-width: 420px; width: 100%; padding: 32px 24px; text-align: center; box-shadow: 0 10px 25px -5px rgba(15,23,42,0.08); }}
    .icon {{ width: 72px; height: 72px; border-radius: 50%; background: {bg_soft}; display: flex; align-items: center; justify-content: center; margin: 0 auto 20px; }}
    h1 {{ font-size: 22px; margin: 0 0 8px; color: {accent}; }}
    .amount {{ font-size: 28px; font-weight: 700; margin: 8px 0; }}
    .order {{ font-size: 12px; color: #64748b; font-family: monospace; margin-bottom: 16px; }}
    p {{ font-size: 14px; color: #475569; line-height: 1.5; margin: 0 0 24px; }}
    .btn {{ display: inline-block; width: 100%; box-sizing: border-box; background: #0f172a; color: #fff; text-decoration: none; padding: 12px 18px; border-radius: 10px; font-weight: 600; font-size: 14px; }}
    .sub {{ font-size: 12px; color: #94a3b8; margin-top: 14px; }}
  </style>
</head>
<body>
  <div class="card">
    <div class="icon">{icon_svg}</div>
    <h1>{safe_title}</h1>
    {f'<div class="amount">{safe_amount}</div>' if safe_amount else ''}
    {f'<div class="order">Order: {safe_order}</div>' if safe_order else ''}
    <p>{safe_msg}</p>
    <a href="{safe_redirect}" target="_top" class="btn">View Transaction History</a>
    <div class="sub">Redirecting automatically in 2 seconds...</div>
  </div>
  <script>
    setTimeout(function() {{
      try {{ window.top.location.href = "{safe_redirect}"; }}
      catch (e) {{ window.location.href = "{safe_redirect}"; }}
    }}, 2000);
  </script>
</body>
</html>"""
    return HttpResponse(page, content_type="text/html")


# =====================================================================
# 3. WATCHPAY LOCAL SANDBOX SIMULATOR (END-TO-END LOCAL TESTING)
# =====================================================================

@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def mock_watchpay_create_payin(request):
    config = PlatformConfig.get_solo()
    if config.watchpay_mch_id and config.watchpay_payin_key:
        return JsonResponse({'respCode': 'FAIL', 'tradeMsg': 'sandbox disabled in live mode'}, status=403)
    data = _extract_payload(request)
    if not watchpay_verify(data, SANDBOX_PAYIN_KEY):
        return JsonResponse({'respCode': 'FAIL', 'tradeMsg': 'invalid sign'})

    mch_order_no = data.get('mch_order_no')
    gateway_order_no = f"WP{uuid.uuid4().hex[:14].upper()}"
    host = request.get_host()
    pay_info = f"http://{host}/mock/watchpay/cashier/{mch_order_no}/"

    res = {
        'respCode': 'SUCCESS',
        'tradeResult': '1',
        'mchId': SANDBOX_MCH_ID,
        'mchOrderNo': mch_order_no,
        'orderNo': gateway_order_no,
        'payInfo': pay_info,
        'signType': 'MD5',
    }
    res['sign'] = watchpay_sign(res, SANDBOX_PAYIN_KEY)
    return JsonResponse(res)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def mock_watchpay_query_payin(request):
    data = _extract_payload(request)
    if not watchpay_verify(data, SANDBOX_PAYIN_KEY):
        return JsonResponse({'respCode': 'FAIL', 'tradeMsg': 'invalid sign'})

    mch_order_no = data.get('mch_order_no')
    order = DepositOrder.objects.filter(platform_order_id=mch_order_no).first()
    if not order:
        return JsonResponse({'respCode': 'FAIL', 'tradeMsg': 'order not found'})

    trade_result = '1' if order.status == 'SUCCESS' else ('2' if order.status == 'FAILED' else '0')
    res = {
        'respCode': 'SUCCESS',
        'tradeResult': trade_result,
        'mchId': SANDBOX_MCH_ID,
        'mchOrderNo': order.platform_order_id,
        'orderNo': order.gateway_order_no or '',
        'amount': format_watchpay_amount(order.amount),
        'utr': order.utr or '',
        'signType': 'MD5',
    }
    res['sign'] = watchpay_sign(res, SANDBOX_PAYIN_KEY)
    return JsonResponse(res)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def mock_watchpay_create_payout(request):
    data = _extract_payload(request)
    if not watchpay_verify(data, SANDBOX_PAYOUT_KEY):
        return JsonResponse({'respCode': 'FAIL', 'tradeMsg': 'invalid sign'})

    mch_transfer_id = data.get('mch_transferId')
    trade_no = f"WPOUT{uuid.uuid4().hex[:12].upper()}"
    res = {
        'respCode': 'SUCCESS',
        'applyResult': '1',
        'merTransferId': mch_transfer_id,
        'tradeNo': trade_no,
        'signType': 'MD5',
    }
    res['sign'] = watchpay_sign(res, SANDBOX_PAYOUT_KEY)
    return JsonResponse(res)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def mock_watchpay_query_payout(request):
    data = _extract_payload(request)
    if not watchpay_verify(data, SANDBOX_PAYOUT_KEY):
        return JsonResponse({'respCode': 'FAIL', 'tradeMsg': 'invalid sign'})

    mch_transfer_id = data.get('mch_transferId')
    order = WithdrawalOrder.objects.filter(platform_order_id=mch_transfer_id).first()
    if not order:
        return JsonResponse({'respCode': 'FAIL', 'tradeMsg': 'order not found'})

    trade_result = '1' if order.status == 'SUCCESS' else ('2' if order.status == 'FAILED' else '0')
    res = {
        'respCode': 'SUCCESS',
        'tradeResult': trade_result,
        'merTransferId': order.platform_order_id,
        'tradeNo': order.gateway_order_no or '',
        'signType': 'MD5',
    }
    res['sign'] = watchpay_sign(res, SANDBOX_PAYOUT_KEY)
    return JsonResponse(res)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def mock_watchpay_balance(request):
    config = PlatformConfig.get_solo()
    if config.watchpay_mch_id and config.watchpay_payin_key:
        return JsonResponse({'respCode': 'FAIL', 'tradeMsg': 'sandbox disabled in live mode'}, status=403)
    data = _extract_payload(request)
    if not watchpay_verify(data, SANDBOX_PAYOUT_KEY):
        return JsonResponse({'respCode': 'FAIL', 'tradeMsg': 'invalid sign'})

    res = {
        'respCode': 'SUCCESS',
        'availableAmount': '500000.00',
        'frozenAmount': '12000.00',
        'signType': 'MD5',
    }
    res['sign'] = watchpay_sign(res, SANDBOX_PAYOUT_KEY)
    return JsonResponse(res)


@csrf_exempt
def mock_watchpay_cashier_page(request, platform_order_id):
    # CRITICAL SECURITY GUARD: Completely disable mock cashier when live WatchPay credentials are configured!
    config = PlatformConfig.get_solo()
    if config.watchpay_mch_id and config.watchpay_payin_key:
        logger.warning(f"[SECURITY] Blocked unauthorized access to mock_watchpay_cashier_page for {platform_order_id} in LIVE mode!")
        return HttpResponse("Forbidden: Sandbox cashier is disabled in live production mode.", status=403)

    order = DepositOrder.objects.filter(platform_order_id=platform_order_id).first()
    if not order:
        return HttpResponse("<h3>Order not found</h3>", status=404)
    if not order.is_test:
        return HttpResponse("Forbidden: Mock cashier only allows test orders.", status=403)

    if request.method == 'POST':
        action = request.POST.get('action', 'success')
        utr = (request.POST.get('utr') or '123456789012').strip()
        if action == 'success':
            payload = {
                'mchId': SANDBOX_MCH_ID,
                'mchOrderNo': order.platform_order_id,
                'orderNo': order.gateway_order_no or f"WP{uuid.uuid4().hex[:12].upper()}",
                'amount': format_watchpay_amount(order.amount),
                'tradeResult': '1',
                'utr': utr,
                'signType': 'MD5',
            }
            payload['sign'] = watchpay_sign(payload, SANDBOX_PAYIN_KEY)
            WebhookLog.objects.create(direction='INBOUND', order_type='DEPOSIT', payload=payload, response_sent='[SANDBOX CASHIER] Approved')
            approve_watchpay_deposit_atomic(
                platform_order_id=order.platform_order_id,
                utr=utr,
                gateway_order_no=payload['orderNo'],
                actual_amount=order.amount,
                raw_payload=payload,
                admin_note='Auto-approved via WatchPay Sandbox',
            )
        elif action == 'fail':
            fail_watchpay_deposit_atomic(
                platform_order_id=order.platform_order_id,
                gateway_order_no=order.gateway_order_no or '',
                admin_note='Simulated failure via WatchPay Sandbox',
            )
        from django.shortcuts import redirect
        return redirect(f"/pay_return.php?order={order.platform_order_id}")

    safe_id = html.escape(order.platform_order_id)
    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>WatchPay Sandbox Cashier</title>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: #0f172a; margin: 0; min-height: 100vh; display: flex; align-items: center; justify-content: center; padding: 16px; color: #f8fafc; }}
    .card {{ background: #1e293b; border: 1px solid #334155; border-radius: 16px; max-width: 420px; width: 100%; padding: 28px; box-shadow: 0 20px 40px rgba(0,0,0,0.4); }}
    .badge {{ display: inline-block; background: #3b82f6; color: #fff; font-size: 11px; font-weight: 700; padding: 4px 10px; border-radius: 999px; letter-spacing: 0.05em; }}
    .amount {{ font-size: 36px; font-weight: 800; margin: 16px 0 4px; }}
    .meta {{ font-size: 12px; color: #94a3b8; font-family: monospace; margin-bottom: 20px; }}
    input {{ width: 100%; box-sizing: border-box; padding: 12px; border-radius: 10px; border: 1px solid #475569; background: #0f172a; color: #fff; font-size: 14px; margin-bottom: 14px; }}
    .btn {{ width: 100%; padding: 12px; border: none; border-radius: 10px; font-size: 14px; font-weight: 700; cursor: pointer; margin-bottom: 10px; }}
    .btn-ok {{ background: #10b981; color: #052e16; }}
    .btn-fail {{ background: #ef4444; color: #fff; }}
    .btn-pending {{ display: block; text-align: center; text-decoration: none; background: #f59e0b; color: #451a03; box-sizing: border-box; }}
  </style>
</head>
<body>
  <div class="card">
    <span class="badge">WATCHPAY SANDBOX SIMULATOR</span>
    <div class="amount">₹{order.amount:.2f}</div>
    <div class="meta">Order: {safe_id} | Status: {order.status}</div>
    <form method="POST">
      <label style="font-size:12px;color:#cbd5e1;display:block;margin-bottom:6px;">Simulated 12-Digit UTR</label>
      <input type="text" name="utr" value="432198765432" maxlength="32" required />
      <button type="submit" name="action" value="success" class="btn btn-ok">Simulate Payment Success</button>
      <button type="submit" name="action" value="fail" class="btn btn-fail">Simulate Payment Failed</button>
    </form>
    <a href="/pay_return.php?order={safe_id}" class="btn btn-pending">Return Without Paying (Pending)</a>
  </div>
</body>
</html>"""
    return HttpResponse(page, content_type="text/html")
