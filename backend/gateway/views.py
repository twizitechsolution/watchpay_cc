import uuid
import logging
from decimal import Decimal
from django.utils import timezone
from django.db import transaction
from django.db.models import Sum, Q, F
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.http import HttpResponse, JsonResponse, HttpResponseForbidden
from django.shortcuts import render, get_object_or_404
from django.views.decorators.csrf import csrf_exempt

from rest_framework import status, viewsets, generics
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser, AllowAny
from rest_framework.decorators import api_view, permission_classes, authentication_classes, action
from rest_framework_simplejwt.tokens import RefreshToken

from .models import PlatformConfig, Merchant, DepositOrder, WithdrawalOrder, WebhookLog
from .serializers import (
    PlatformConfigSerializer, MerchantSerializer, 
    DepositOrderSerializer, WithdrawalOrderSerializer, WebhookLogSerializer
)
from .utils import generate_signature, RSPayClient
from .authentication import MerchantAPIAuthentication

logger = logging.getLogger(__name__)


# =====================================================================
# SIGNATURE VERIFICATION DECORATOR/HELPER
# =====================================================================
def verify_request_signature(data: dict, secret_key: str) -> bool:
    """
    Checks if the 'sign' parameter in the request data matches the calculated signature.
    """
    received_sign = data.get('sign')
    if not received_sign:
        return False
    calculated_sign = generate_signature(data, secret_key)
    return received_sign == calculated_sign


def check_and_expire_pending_orders():
    """
    Utility function to run a JIT check and fail any pending deposits older than
    PlatformConfig.deposit_expiry_minutes (default 60 minutes).
    Queries WatchPay /query/pay before failing when live credentials are configured.
    """
    try:
        from .tasks import auto_expire_pending_deposits
        auto_expire_pending_deposits()
    except Exception as e:
        logger.error(f"Error in JIT check_and_expire_pending_orders: {e}")


# =====================================================================
# 1. PUBLIC MERCHANT APIS (Protected by custom API Authentication)
# =====================================================================

class PublicDepositCreateView(APIView):
    authentication_classes = [MerchantAPIAuthentication]
    permission_classes = [AllowAny] # Authenticated via Custom Auth, not token

    def post(self, request):
        merchant = request.auth # Attached by MerchantAPIAuthentication
        data = request.data
        
        # 1. Verify Signature
        if not verify_request_signature(data, merchant.api_secret):
            return Response({
                "status": "0",
                "message": "requests not correct, not correct sign"
            }, status=status.HTTP_400_BAD_REQUEST)
            
        merchant_order_id = data.get('merchant_order_id')
        amount_str = data.get('amount')
        user_name = data.get('user_name')
        notify_url = data.get('notify_url', merchant.notify_url)
        redirect_url = data.get('redirect_url', merchant.redirect_url)
        ext = data.get('ext', '')
        currency = data.get('currency', 'INR')
        
        if not all([merchant_order_id, amount_str, user_name, notify_url]):
            return Response({
                "status": "0",
                "message": "requests not correct"
            }, status=status.HTTP_400_BAD_REQUEST)
            
        try:
            amount = Decimal(str(amount_str))
            if amount <= 0:
                raise ValueError()
        except Exception:
            return Response({
                "status": "0",
                "message": "requests amount range is not correct"
            }, status=status.HTTP_400_BAD_REQUEST)
            
        # 2. Check Idempotency (Duplicate Order ID)
        if DepositOrder.objects.filter(merchant=merchant, merchant_order_id=merchant_order_id).exists():
            return Response({
                "status": "0",
                "message": "merchantOrderId repeated error"
            }, status=status.HTTP_400_BAD_REQUEST)

        # 2b. Anti-Spam Limits (max 5 pending / max 8 unpaid attempts per 60 minutes)
        from .watchpay_views import check_deposit_anti_spam_limits, get_watchpay_client
        from .utils import get_public_base_url, watchpay_verify
        allowed, spam_err = check_deposit_anti_spam_limits(merchant, user_name=user_name)
        if not allowed:
            return Response({
                "status": "0",
                "message": spam_err
            }, status=status.HTTP_429_TOO_MANY_REQUESTS)

        # 3. Check Platform WatchPay Configuration
        config = PlatformConfig.get_solo()
        if not config.watchpay_enabled:
            return Response({
                "status": "0",
                "message": "WatchPay payment gateway is currently disabled by administrator."
            }, status=status.HTTP_503_SERVICE_UNAVAILABLE)

        # Create unique platform order number (e.g. ORD_<10-char-hex>)
        platform_order_id = f"ORD_{uuid.uuid4().hex[:10].upper()}"
        wp_client, is_sandbox = get_watchpay_client(request, config)

        base_public_url = get_public_base_url(request, config)
        wp_notify_url = f"{base_public_url}/api/watchpay_notify.php"
        wp_page_url = f"{base_public_url}/pay_return.php?order={platform_order_id}"

        wp_res = wp_client.create_payin_order(
            mch_order_no=platform_order_id,
            amount=amount,
            notify_url=wp_notify_url,
            page_url=wp_page_url,
            goods_name='Wallet Recharge',
            pay_type=config.watchpay_pay_type or '101',
        )

        # Verify WatchPay response & signature (if returned)
        resp_ok = (
            str(wp_res.get('respCode', '')) == 'SUCCESS'
            and str(wp_res.get('tradeResult', '')) == '1'
            and bool(wp_res.get('payInfo'))
        )
        if resp_ok and wp_res.get('sign'):
            if not watchpay_verify(wp_res, wp_client.payin_key):
                logger.warning(f"[WATCHPAY] Payin response signature mismatch for {platform_order_id}")
                resp_ok = False

        if resp_ok:
            gateway_order_no = wp_res.get('orderNo') or ''
            pay_url = wp_res.get('payInfo')

            order = DepositOrder.objects.create(
                merchant=merchant,
                merchant_order_id=merchant_order_id,
                platform_order_id=platform_order_id,
                gateway='watchpay',
                gateway_order_no=gateway_order_no,
                rspay_order_id=gateway_order_no,
                amount=amount,
                currency=currency,
                status='PENDING',
                pay_url=pay_url,
                ext=ext,
                user_name=user_name,
                notify_url=notify_url,
                admin_note='Sandbox mode' if is_sandbox else '',
            )

            return Response({
                "order_id": order.platform_order_id,
                "gateway": order.gateway,
                "gateway_order_no": order.gateway_order_no,
                "pay_url": order.pay_url,
                "amount": float(order.amount),
                "status": order.status
            }, status=status.HTTP_201_CREATED)
        else:
            msg = wp_res.get('tradeMsg') or wp_res.get('message') or 'WatchPay order creation failed'
            logger.warning(f"[WATCHPAY] Deposit creation failed for {platform_order_id}: {msg}")
            order = DepositOrder.objects.create(
                merchant=merchant,
                merchant_order_id=merchant_order_id,
                platform_order_id=platform_order_id,
                gateway='watchpay',
                amount=amount,
                currency=currency,
                status='FAILED',
                pay_url=f"{base_public_url}/pay_return.php?order={platform_order_id}",
                ext=ext,
                user_name=user_name,
                notify_url=notify_url,
                admin_note=f"Create failed: {msg}",
            )
            return Response({
                "status": "0",
                "order_id": order.platform_order_id,
                "message": f"Upstream WatchPay error: {msg}"
            }, status=status.HTTP_502_BAD_GATEWAY)


class PublicPayoutCreateView(APIView):
    authentication_classes = [MerchantAPIAuthentication]
    permission_classes = [AllowAny]

    def post(self, request):
        merchant = request.auth
        data = request.data
        
        # 1. Verify Signature
        if not verify_request_signature(data, merchant.api_secret):
            return Response({
                "status": "0",
                "message": "requests not correct, not correct sign"
            }, status=status.HTTP_400_BAD_REQUEST)
            
        merchant_order_id = data.get('merchant_order_id')
        amount_str = data.get('amount')
        account_name = data.get('account_name')
        account_number = data.get('account_number')
        ifsc_code = data.get('ifsc_code')
        notify_url = data.get('notify_url', merchant.notify_url)
        ext = data.get('ext', '')
        currency = data.get('currency', 'INR')
        
        if not all([merchant_order_id, amount_str, account_name, account_number, ifsc_code, notify_url]):
            return Response({
                "status": "0",
                "message": "requests not correct"
            }, status=status.HTTP_400_BAD_REQUEST)
            
        try:
            amount = Decimal(str(amount_str))
            if amount <= 0:
                raise ValueError()
        except Exception:
            return Response({
                "status": "0",
                "message": "requests amount range is not correct"
            }, status=status.HTTP_400_BAD_REQUEST)
            
        # 2. Check Idempotency (Duplicate Order ID)
        if WithdrawalOrder.objects.filter(merchant=merchant, merchant_order_id=merchant_order_id).exists():
            return Response({
                "status": "0",
                "message": "merchantOrderId repeated error"
            }, status=status.HTTP_400_BAD_REQUEST)
            
        platform_order_id = f"WINPEY_W{uuid.uuid4().hex[:12].upper()}"
        
        # 3. DB Guard: Atomic check & balance deduction
        try:
            with transaction.atomic():
                # Lock merchant balance row to prevent double spending
                locked_merchant = Merchant.objects.select_for_update().get(id=merchant.id)
                
                # Calculate fee (Surcharge on wallet balance)
                fee_rate = locked_merchant.withdrawal_fee_percent or Decimal('7.50')
                fee_charged = amount * (fee_rate / Decimal('100.0'))
                total_deducted = amount + fee_charged
                
                if locked_merchant.wallet_balance < total_deducted:
                    return Response({
                        "status": "0",
                        "message": f"Insufficient balance to cover withdrawal and transaction fee. Required: {total_deducted} INR (including {fee_charged} INR fee)."
                    }, status=status.HTTP_400_BAD_REQUEST)
                    
                # Deduct balance (amount + fee) and hold amount in pending
                locked_merchant.wallet_balance -= total_deducted
                locked_merchant.pending_balance += amount
                locked_merchant.save()
                
                # Create Order
                config = PlatformConfig.get_solo()
                bank_code = data.get('bank_code') or config.watchpay_bank_code or 'IDPT0001'
                order = WithdrawalOrder.objects.create(
                    merchant=locked_merchant,
                    merchant_order_id=merchant_order_id,
                    platform_order_id=platform_order_id,
                    gateway='watchpay',
                    amount=amount,
                    fee_charged=fee_charged,
                    net_amount=amount,
                    currency=currency,
                    account_name=account_name,
                    account_number=account_number,
                    ifsc_code=ifsc_code,
                    bank_code=bank_code,
                    notify_url=notify_url,
                    status='PENDING',
                    ext=ext
                )
        except Exception as ex:
            logger.error(f"Payout creation transaction failed: {ex}")
            return Response({
                "status": "0",
                "message": "System Error"
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
        # 3b. Red Flag Hold Check: if merchant is red-flagged, do NOT forward to WatchPay automatically
        # Response to merchant stays completely normal (PENDING, no mention of red flag/review).
        if merchant.is_red_flagged:
            order.admin_note = 'Held for Admin review (Red Flagged merchant)'
            order.save(update_fields=['admin_note'])
            return Response({
                "order_id": order.platform_order_id,
                "gateway": order.gateway,
                "gateway_order_no": "",
                "status": order.status,
                "amount": float(order.amount),
            }, status=status.HTTP_201_CREATED)

        # 4. Call Upstream WatchPay Payout (or local mock simulator)
        from .watchpay_views import get_watchpay_client
        from .utils import get_public_base_url
        config = PlatformConfig.get_solo()
        wp_client, is_sandbox = get_watchpay_client(request, config)
        base_public_url = get_public_base_url(request, config)
        wp_notify = f"{base_public_url}/api/watchpay_payout_notify.php"

        wp_res = wp_client.create_payout_order(
            mch_transfer_id=platform_order_id,
            amount=amount,
            account_name=account_name,
            account_number=account_number,
            ifsc_code=ifsc_code,
            bank_code=order.bank_code,
            notify_url=wp_notify,
            remark=ext or ifsc_code or 'Payout',
        )

        if str(wp_res.get('respCode', '')) == 'SUCCESS':
            trade_no = wp_res.get('tradeNo') or wp_res.get('orderNo') or ''
            order.gateway_order_no = trade_no
            order.rspay_order_id = trade_no
            order.status = 'PROCESSING'
            order.admin_note = 'Submitted to WatchPay Sandbox' if is_sandbox else 'Submitted to WatchPay Live'
            order.save()

            return Response({
                "order_id": order.platform_order_id,
                "gateway": order.gateway,
                "gateway_order_no": order.gateway_order_no,
                "status": order.status,
                "amount": float(order.amount)
            }, status=status.HTTP_201_CREATED)
        else:
            # If WatchPay failed immediately, release pending funds back to wallet balance
            with transaction.atomic():
                locked_merchant = Merchant.objects.select_for_update().get(id=merchant.id)
                total_refund = amount + order.fee_charged
                locked_merchant.pending_balance -= amount
                locked_merchant.wallet_balance += total_refund
                locked_merchant.save()

                order.status = 'FAILED'
                order.fail_reason = wp_res.get('tradeMsg') or wp_res.get('errorMsg') or 'WatchPay payout error'
                order.admin_note = f"Auto-refunded: {order.fail_reason}"
                order.save()

            return Response({
                "status": "0",
                "message": f"Upstream WatchPay error: {order.fail_reason}"
            }, status=status.HTTP_502_BAD_GATEWAY)


class PublicDepositQueryView(APIView):
    authentication_classes = [MerchantAPIAuthentication]
    permission_classes = [AllowAny]

    def post(self, request):
        merchant = request.auth
        data = request.data
        
        if not verify_request_signature(data, merchant.api_secret):
            return Response({
                "status": "0",
                "message": "requests not correct, not correct sign"
            }, status=status.HTTP_400_BAD_REQUEST)
            
        merchant_order_id = data.get('merchant_order_id')
        if not merchant_order_id:
            return Response({"status": "0", "message": "requests not correct"}, status=400)
            
        order = get_object_or_404(DepositOrder, merchant=merchant, merchant_order_id=merchant_order_id)
        
        return Response({
            "merchant_order_id": order.merchant_order_id,
            "platform_order_id": order.platform_order_id,
            "amount": float(order.amount),
            "actual_amount": float(order.actual_amount),
            "status": order.status,
            "utr": order.utr,
            "ext": order.ext,
            "completed_at": order.completed_at
        })


class PublicPayoutQueryView(APIView):
    authentication_classes = [MerchantAPIAuthentication]
    permission_classes = [AllowAny]

    def post(self, request):
        merchant = request.auth
        data = request.data
        
        if not verify_request_signature(data, merchant.api_secret):
            return Response({
                "status": "0",
                "message": "requests not correct, not correct sign"
            }, status=status.HTTP_400_BAD_REQUEST)
            
        merchant_order_id = data.get('merchant_order_id')
        if not merchant_order_id:
            return Response({"status": "0", "message": "requests not correct"}, status=400)
            
        order = get_object_or_404(WithdrawalOrder, merchant=merchant, merchant_order_id=merchant_order_id)
        
        return Response({
            "merchant_order_id": order.merchant_order_id,
            "platform_order_id": order.platform_order_id,
            "amount": float(order.amount),
            "status": order.status,
            "utr": order.utr,
            "fail_reason": order.fail_reason,
            "ext": order.ext,
            "completed_at": order.completed_at
        })


# =====================================================================
# 2. UPSTREAM RSPAY WEBHOOK HANDLERS (Verify platform RSPay credentials)
# =====================================================================

def process_deposit_callback_data(payload: dict) -> str:
    """
    Core business logic to process a signed RSPay deposit callback.
    Shared between the real webhook handler and the mock cashier local simulator
    to prevent out-of-band loopback HTTP requests and avoid SQLite database locks.
    """
    platform_order_id = payload.get('merchantOrderId')
    state = int(payload.get('state', 1))
    actual_amount = Decimal(str(payload.get('actualAmount', payload.get('amount', 0.00))))
    utr = payload.get('utr', '')
    
    with transaction.atomic():
        order = DepositOrder.objects.select_for_update().get(platform_order_id=platform_order_id)
        
        # Prevent double crediting or duplicate processing
        if order.status not in ('SUCCESS', 'PARTIAL'):
            merchant = Merchant.objects.select_for_update().get(id=order.merchant.id)
            
            # Update status (1=SUCCESS, 2=PROCESSING, 3=FAILED, 4=PARTIAL)
            if state in (1, 4):
                # Calculate platform deposit fee
                fee_rate = merchant.deposit_fee_percent or Decimal('7.50')
                fee = actual_amount * (fee_rate / Decimal('100.0'))
                net_amount = actual_amount - fee
                
                # Credit Merchant wallet with net amount
                merchant.wallet_balance += net_amount
                merchant.save()
                
                order.fee_charged = fee
                order.net_amount = net_amount
                order.status = 'SUCCESS' if state == 1 else 'PARTIAL'
            elif state == 3:
                order.status = 'FAILED'
            
            order.actual_amount = actual_amount
            order.utr = utr
            order.completed_at = timezone.now()
            order.rspay_callback_raw = payload
            order.save()
            
            # Trigger Async Callback Forwarder to Merchant
            try:
                from .tasks import forward_deposit_webhook
                forward_deposit_webhook.delay(order.id)
            except Exception as task_err:
                logger.error(f"Failed to queue Celery task, executing sync: {task_err}")
                from .tasks import forward_deposit_webhook_sync
                forward_deposit_webhook_sync(order.id)
                
    return "success"


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def rspay_deposit_webhook(request):
    """
    Inbound webhook callback from RSPay when a deposit order succeeds or fails.
    Path: /webhook/rspay/deposit/
    """
    payload = request.data
    logger.info(f"RSPay Deposit Webhook Received: {payload}")
    
    # 1. Log Webhook
    log = WebhookLog.objects.create(
        direction='INBOUND',
        order_type='DEPOSIT',
        payload=payload
    )
    
    # 2. STRICT Upstream Signature Verification (NEVER bypass!)
    config = PlatformConfig.get_solo()
    secret = config.rspay_secret_key
    if not secret:
        log.response_sent = "HTTP 403: Legacy RSPay webhook disabled (no RSPay credentials configured)"
        log.save()
        return HttpResponse("disabled", status=403, content_type="text/plain")

    if not verify_request_signature(payload, secret):
        logger.warning(f"[SECURITY] Blocked forged RSPay Deposit Webhook! Payload: {payload}")
        log.response_sent = "HTTP 400: invalid sign"
        log.save()
        return HttpResponse("invalid sign", status=400, content_type="text/plain")
        
    try:
        res_str = process_deposit_callback_data(payload)
        log.response_sent = res_str
        log.save()
        return HttpResponse(res_str, content_type="text/plain")
        
    except DepositOrder.DoesNotExist:
        platform_order_id = payload.get('merchantOrderId')
        log.response_sent = f"Order {platform_order_id} not found"
        log.save()
        return Response(f"Order not found", status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        logger.error(f"RSPay Webhook crash: {e}")
        log.response_sent = f"System Error: {str(e)}"
        log.save()
        return Response("System Error", status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def rspay_payout_webhook(request):
    """
    Inbound webhook callback from RSPay when a payout/withdrawal succeeds or fails.
    Path: /webhook/rspay/payout/
    """
    payload = request.data
    logger.info(f"RSPay Payout Webhook Received: {payload}")
    
    # 1. Log Webhook
    log = WebhookLog.objects.create(
        direction='INBOUND',
        order_type='WITHDRAWAL',
        payload=payload
    )
    
    # 2. STRICT Upstream Signature Verification (NEVER bypass!)
    config = PlatformConfig.get_solo()
    secret = config.rspay_secret_key
    if not secret:
        log.response_sent = "HTTP 403: Legacy RSPay payout webhook disabled (no RSPay credentials configured)"
        log.save()
        return HttpResponse("disabled", status=403, content_type="text/plain")

    if not verify_request_signature(payload, secret):
        logger.warning(f"[SECURITY] Blocked forged RSPay Payout Webhook! Payload: {payload}")
        log.response_sent = "HTTP 400: invalid sign"
        log.save()
        return HttpResponse("invalid sign", status=400, content_type="text/plain")
        
    platform_order_id = payload.get('merchantOrderId')
    state = int(payload.get('state', 1))
    utr = payload.get('utr', '')
    fail_reason = payload.get('failReason', 'Payout failed')
    
    try:
        # 3. Update DB atomically
        with transaction.atomic():
            order = WithdrawalOrder.objects.select_for_update().get(platform_order_id=platform_order_id)
            
            # Process only if order is PENDING or PROCESSING (to prevent duplicate balance releases)
            if order.status in ('PENDING', 'PROCESSING'):
                merchant = Merchant.objects.select_for_update().get(id=order.merchant.id)
                
                # 1=SUCCESS, 2=PROCESSING, 3=FAILED
                if state == 1:
                    # Deduct from pending (it was already held there)
                    merchant.pending_balance -= order.amount
                    merchant.save()
                    
                    order.status = 'SUCCESS'
                elif state == 3:
                    # Release pending balance and refund both amount and fee back to wallet
                    total_refund = order.amount + order.fee_charged
                    merchant.pending_balance -= order.amount
                    merchant.wallet_balance += total_refund
                    merchant.save()
                    
                    order.status = 'FAILED'
                    order.fail_reason = fail_reason
                
                order.utr = utr
                order.completed_at = timezone.now()
                order.rspay_callback_raw = payload
                order.save()
                
                # 4. Trigger Async Callback Forwarder to Merchant
                try:
                    from .tasks import forward_payout_webhook
                    forward_payout_webhook.delay(order.id)
                except Exception as task_err:
                    logger.error(f"Failed to queue Celery task, executing sync: {task_err}")
                    from .tasks import forward_payout_webhook_sync
                    forward_payout_webhook_sync(order.id)
            
            log.response_sent = "success"
            log.save()
            return HttpResponse("success", content_type="text/plain")
            
    except WithdrawalOrder.DoesNotExist:
        log.response_sent = f"Order {platform_order_id} not found"
        log.save()
        return Response(f"Order not found", status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        logger.error(f"RSPay payout webhook crash: {e}")
        log.response_sent = f"System Error: {str(e)}"
        log.save()
        return Response("System Error", status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# =====================================================================
# 3. MERCHANT DASHBOARD VIEWS (Protected by JWT Bearer token)
# =====================================================================

class MerchantLoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        import pyotp
        from .utils import (
            encrypt_totp_secret, decrypt_totp_secret, log_security_action,
            check_rate_limit, increment_rate_limit, clear_rate_limit
        )
        
        username = request.data.get('username')
        password = request.data.get('password')
        
        if not username or not password:
            return Response({"error": "Username and password are required"}, status=status.HTTP_400_BAD_REQUEST)
            
        # 1. Rate limiting check
        rate_key = f"rate_limit_login_{username}"
        is_limited, remaining = check_rate_limit(rate_key, max_attempts=5, duration=300)
        if is_limited:
            log_security_action(None, "LOGIN_LOCKED_OUT", request, f"Username: {username}. Locked out due to too many failed attempts.")
            return Response({"error": "Too many failed login attempts. Please try again in 5 minutes."}, status=status.HTTP_429_TOO_MANY_REQUESTS)
            
        user = authenticate(username=username, password=password)
        if not user:
            increment_rate_limit(rate_key, duration=300)
            log_security_action(None, "LOGIN_FAILED", request, f"Username: {username}. Invalid credentials.")
            return Response({"error": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)
            
        # Clear login rate limit on success
        clear_rate_limit(rate_key)
        
        # Check if superuser or staff (Super Admin Console)
        is_admin = user.is_superuser or user.is_staff
        
        if not is_admin:
            try:
                merchant = user.merchant_profile
            except Merchant.DoesNotExist:
                log_security_action(user, "LOGIN_FAILED", request, "Not registered as a Merchant")
                return Response({"error": "This account is not registered as a Merchant"}, status=status.HTTP_403_FORBIDDEN)
                
            if not merchant.is_active:
                log_security_action(user, "LOGIN_FAILED", request, "Merchant account deactivated")
                return Response({"error": "Your merchant account is deactivated"}, status=status.HTTP_403_FORBIDDEN)
                
        # Get or create UserSecurity profile
        from .models import UserSecurity
        security, created = UserSecurity.objects.get_or_create(user=user)
        
        # Generate temporary pending JWT token
        refresh = RefreshToken.for_user(user)
        refresh['is_2fa_verified'] = False
        refresh['must_setup_2fa'] = not security.two_factor_enabled
        refresh['is_admin'] = is_admin
        
        # Log Audit Initial Authentication Success
        log_security_action(user, "PASSWORD_VERIFIED", request, "Initial credentials verified. Redirecting to mandatory 2FA stage.")
        
        # If 2FA is not enabled yet, initialize a new TOTP secret key for setup
        if not security.two_factor_enabled:
            # Check if secret already exists, if not generate
            if not security.two_factor_secret:
                raw_secret = pyotp.random_base32()
                security.two_factor_secret = encrypt_totp_secret(raw_secret)
                security.save()
            else:
                raw_secret = decrypt_totp_secret(security.two_factor_secret)
                
            # Create provisioning URI
            totp = pyotp.TOTP(raw_secret)
            config = PlatformConfig.get_solo()
            issuer = config.platform_name or "Winpey"
            provisioning_uri = totp.provisioning_uri(name=user.username, issuer_name=issuer)
            
            return Response({
                "requires_2fa": True,
                "must_setup_2fa": True,
                "two_factor_secret": raw_secret,
                "provisioning_uri": provisioning_uri,
                "pending_token": str(refresh.access_token)
            })
            
        else:
            return Response({
                "requires_2fa": True,
                "must_setup_2fa": False,
                "pending_token": str(refresh.access_token)
            })


class MerchantDashboardSummaryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        check_and_expire_pending_orders()
        merchant = get_object_or_404(Merchant, user=request.user)
        
        today = timezone.now().replace(hour=0, minute=0, second=0, microsecond=0)
        
        deposits_today = DepositOrder.objects.filter(
            merchant=merchant, 
            status='SUCCESS', 
            completed_at__gte=today
        ).aggregate(sum=Sum('actual_amount'))['sum'] or Decimal('0.00')
        
        withdrawals_today = WithdrawalOrder.objects.filter(
            merchant=merchant, 
            status='SUCCESS', 
            completed_at__gte=today
        ).aggregate(sum=Sum('amount'))['sum'] or Decimal('0.00')
        
        # Calculate success rate for last 30 days
        total_deposits_30d = DepositOrder.objects.filter(
            merchant=merchant, 
            created_at__gte=today - timezone.timedelta(days=30)
        ).count()
        
        success_deposits_30d = DepositOrder.objects.filter(
            merchant=merchant, 
            status='SUCCESS', 
            created_at__gte=today - timezone.timedelta(days=30)
        ).count()
        
        success_rate = 100.0 if total_deposits_30d == 0 else round((success_deposits_30d / total_deposits_30d) * 100, 2)
        
        return Response({
            "wallet_balance": float(merchant.wallet_balance),
            "pending_balance": float(merchant.pending_balance),
            "total_deposits_today": float(deposits_today),
            "total_withdrawals_today": float(withdrawals_today),
            "success_rate": success_rate
        })


class MerchantDepositListView(generics.ListAPIView):
    serializer_class = DepositOrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        check_and_expire_pending_orders()
        merchant = get_object_or_404(Merchant, user=self.request.user)
        queryset = DepositOrder.objects.filter(merchant=merchant)
        
        status_param = self.request.query_params.get('status')
        date_from = self.request.query_params.get('date_from')
        date_to = self.request.query_params.get('date_to')
        amount_min = self.request.query_params.get('amount_min')
        amount_max = self.request.query_params.get('amount_max')
        utr = self.request.query_params.get('utr')
        platform_order_id = self.request.query_params.get('platform_order_id')
        merchant_order_id = self.request.query_params.get('merchant_order_id')
        
        if status_param:
            queryset = queryset.filter(status=status_param)
        if date_from:
            queryset = queryset.filter(created_at__gte=date_from)
        if date_to:
            if len(date_to) == 10:
                queryset = queryset.filter(created_at__lte=f"{date_to} 23:59:59")
            else:
                queryset = queryset.filter(created_at__lte=date_to)
        if amount_min:
            queryset = queryset.filter(amount__gte=amount_min)
        if amount_max:
            queryset = queryset.filter(amount__lte=amount_max)
        if utr:
            queryset = queryset.filter(utr__icontains=utr)
        if platform_order_id:
            queryset = queryset.filter(platform_order_id__icontains=platform_order_id)
        if merchant_order_id:
            queryset = queryset.filter(merchant_order_id__icontains=merchant_order_id)
            
        return queryset


class MerchantWithdrawalListView(generics.ListAPIView):
    serializer_class = WithdrawalOrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        merchant = get_object_or_404(Merchant, user=self.request.user)
        queryset = WithdrawalOrder.objects.filter(merchant=merchant)
        
        status_param = self.request.query_params.get('status')
        date_from = self.request.query_params.get('date_from')
        date_to = self.request.query_params.get('date_to')
        amount_min = self.request.query_params.get('amount_min')
        amount_max = self.request.query_params.get('amount_max')
        utr = self.request.query_params.get('utr')
        platform_order_id = self.request.query_params.get('platform_order_id')
        merchant_order_id = self.request.query_params.get('merchant_order_id')
        
        if status_param:
            queryset = queryset.filter(status=status_param)
        if date_from:
            queryset = queryset.filter(created_at__gte=date_from)
        if date_to:
            if len(date_to) == 10:
                queryset = queryset.filter(created_at__lte=f"{date_to} 23:59:59")
            else:
                queryset = queryset.filter(created_at__lte=date_to)
        if amount_min:
            queryset = queryset.filter(amount__gte=amount_min)
        if amount_max:
            queryset = queryset.filter(amount__lte=amount_max)
        if utr:
            queryset = queryset.filter(utr__icontains=utr)
        if platform_order_id:
            queryset = queryset.filter(platform_order_id__icontains=platform_order_id)
        if merchant_order_id:
            queryset = queryset.filter(merchant_order_id__icontains=merchant_order_id)
            
        return queryset


class MerchantWithdrawalRequestView(APIView):
    """
    Allows a Merchant Admin to submit a payout request (internal payout triggers public API flow)
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        merchant = get_object_or_404(Merchant, user=request.user)
        
        amount_val = request.data.get('amount')
        account_name = request.data.get('account_name')
        account_number = request.data.get('account_number')
        ifsc_code = request.data.get('ifsc_code')
        
        if not all([amount_val, account_name, account_number, ifsc_code]):
            return Response({"error": "All fields are required"}, status=400)
            
        try:
            amount = Decimal(str(amount_val))
            if amount <= 0:
                raise ValueError()
        except Exception:
            return Response({"error": "Invalid amount range"}, status=400)
            
        # Calculate fee (Surcharge on wallet balance)
        fee_rate = merchant.withdrawal_fee_percent or Decimal('7.50')
        fee_charged = amount * (fee_rate / Decimal('100.0'))
        total_deducted = amount + fee_charged
        
        if merchant.wallet_balance < total_deducted:
            return Response({"error": f"Insufficient balance to cover withdrawal and transaction fee. Required: {total_deducted} INR (including {fee_charged} INR fee)."}, status=400)
            
        # Auto-create merchant order ID
        merchant_order_id = f"WD_{int(timezone.now().timestamp() * 1000)}"
        platform_order_id = f"WINPEY_W{uuid.uuid4().hex[:12].upper()}"
        
        # 1. DB Lock, Atomic Balance Check & Balance Deduct (prevents race-condition double spend!)
        try:
            with transaction.atomic():
                locked_merchant = Merchant.objects.select_for_update().get(id=merchant.id)
                if not locked_merchant.is_active:
                    return Response({"error": "Your merchant account is deactivated"}, status=403)
                if locked_merchant.wallet_balance < total_deducted:
                    return Response({"error": f"Insufficient balance to cover withdrawal and transaction fee. Required: {total_deducted} INR (including {fee_charged} INR fee)."}, status=400)
                locked_merchant.wallet_balance -= total_deducted
                locked_merchant.pending_balance += amount
                locked_merchant.save()
                
                order = WithdrawalOrder.objects.create(
                    merchant=locked_merchant,
                    merchant_order_id=merchant_order_id,
                    platform_order_id=platform_order_id,
                    gateway='watchpay',
                    amount=amount,
                    fee_charged=fee_charged,
                    net_amount=amount,
                    account_name=account_name,
                    account_number=account_number,
                    ifsc_code=ifsc_code,
                    bank_code=request.data.get('bank_code') or PlatformConfig.get_solo().watchpay_bank_code or 'IDPT0001',
                    notify_url=merchant.notify_url,
                    status='PENDING'
                )
        except Exception as e:
            return Response({"error": f"System Error: {str(e)}"}, status=500)
            
        # 1b. Red Flag Hold Check: if merchant is red-flagged, hold in PENDING for manual Admin PROCEED
        if merchant.is_red_flagged:
            order.admin_note = 'Held for Admin review (Red Flagged merchant)'
            order.save(update_fields=['admin_note'])
            return Response(WithdrawalOrderSerializer(order).data, status=201)

        # 2. Call Upstream WatchPay Payout
        from .watchpay_views import get_watchpay_client
        from .utils import get_public_base_url
        config = PlatformConfig.get_solo()
        wp_client, is_sandbox = get_watchpay_client(request, config)
        base_public_url = get_public_base_url(request, config)
        wp_notify = f"{base_public_url}/api/watchpay_payout_notify.php"

        wp_res = wp_client.create_payout_order(
            mch_transfer_id=platform_order_id,
            amount=amount,
            account_name=account_name,
            account_number=account_number,
            ifsc_code=ifsc_code,
            bank_code=order.bank_code,
            notify_url=wp_notify,
            remark=ifsc_code or 'Merchant Payout',
        )

        if str(wp_res.get('respCode', '')) == 'SUCCESS':
            trade_no = wp_res.get('tradeNo') or wp_res.get('orderNo') or ''
            order.gateway_order_no = trade_no
            order.rspay_order_id = trade_no
            order.status = 'PROCESSING'
            order.admin_note = 'Submitted to WatchPay Sandbox' if is_sandbox else 'Submitted to WatchPay Live'
            order.save()
            return Response(WithdrawalOrderSerializer(order).data, status=201)
        else:
            # Release balance
            with transaction.atomic():
                locked_merchant = Merchant.objects.select_for_update().get(id=merchant.id)
                total_refund = amount + order.fee_charged
                locked_merchant.pending_balance -= amount
                locked_merchant.wallet_balance += total_refund
                locked_merchant.save()

                order.status = 'FAILED'
                order.fail_reason = wp_res.get('tradeMsg') or wp_res.get('errorMsg') or 'WatchPay payout error'
                order.admin_note = f"Auto-refunded: {order.fail_reason}"
                order.save()

            return Response({"error": f"Upstream WatchPay Payout Error: {order.fail_reason}"}, status=502)


class MerchantCredentialsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        merchant = get_object_or_404(Merchant, user=request.user)
        # Mask api_secret
        secret = merchant.api_secret
        masked_secret = secret[:4] + "*" * (len(secret) - 8) + secret[-4:] if len(secret) > 8 else "********"
        
        return Response({
            "api_key": str(merchant.api_key),
            "api_secret": masked_secret,
            "actual_secret": secret # will reveal only on request or in a dedicated secured prompt
        })


class MerchantCredentialsRegenerateView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        merchant = get_object_or_404(Merchant, user=request.user)
        merchant.api_secret = uuid.uuid4().hex
        merchant.save()
        return Response({
            "api_key": str(merchant.api_key),
            "api_secret": merchant.api_secret
        })


class MerchantTestDepositView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        from .watchpay_views import get_watchpay_client
        from .utils import get_public_base_url

        merchant = get_object_or_404(Merchant, user=request.user)
        amount_str = request.data.get('amount', '100.00')
        try:
            amount = Decimal(str(amount_str))
            if amount <= 0:
                raise ValueError()
        except Exception:
            return Response({"status": "0", "message": "Invalid amount"}, status=400)

        merchant_order_id = f"TEST_{uuid.uuid4().hex[:12].upper()}"
        platform_order_id = f"ORD_{uuid.uuid4().hex[:10].upper()}"

        config = PlatformConfig.get_solo()
        wp_client, is_sandbox = get_watchpay_client(request, config)
        base_public_url = get_public_base_url(request, config)
        wp_notify = f"{base_public_url}/api/watchpay_notify.php"
        wp_page = f"{base_public_url}/pay_return.php?order={platform_order_id}"

        wp_res = wp_client.create_payin_order(
            mch_order_no=platform_order_id,
            amount=amount,
            notify_url=wp_notify,
            page_url=wp_page,
            goods_name='Wallet Recharge Test',
            pay_type=config.watchpay_pay_type or '101',
        )

        if str(wp_res.get('respCode', '')) == 'SUCCESS' and str(wp_res.get('tradeResult', '')) == '1' and wp_res.get('payInfo'):
            gateway_order_no = wp_res.get('orderNo') or ''
            pay_url = wp_res.get('payInfo')

            DepositOrder.objects.create(
                merchant=merchant,
                merchant_order_id=merchant_order_id,
                platform_order_id=platform_order_id,
                gateway='watchpay',
                gateway_order_no=gateway_order_no,
                rspay_order_id=gateway_order_no,
                amount=amount,
                currency="INR",
                status='PENDING',
                pay_url=pay_url,
                ext="test_deposit",
                user_name=merchant.name or "Test User",
                notify_url=wp_notify,
                admin_note='Sandbox test deposit' if is_sandbox else 'WatchPay live test deposit',
                is_test=True
            )

            return Response({
                "success": True,
                "payUrl": pay_url,
                "merchantOrderId": merchant_order_id,
                "orderId": platform_order_id,
                "gateway": "watchpay",
                "amount": float(amount)
            }, status=201)
        else:
            return Response({
                "success": False,
                "message": wp_res.get('tradeMsg') or wp_res.get('message') or 'WatchPay test deposit failed'
            }, status=502)


class MerchantDepositStatusView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        merchant = get_object_or_404(Merchant, user=request.user)
        merchant_order_id = request.query_params.get('id')
        if not merchant_order_id:
            return Response({"error": "Missing id parameter"}, status=400)
            
        order = get_object_or_404(DepositOrder, merchant=merchant, merchant_order_id=merchant_order_id)
        return Response({
            "status": order.status,
            "amount": float(order.amount)
        })


# =====================================================================
# 4. SUPER ADMIN PANEL VIEWS (Restricted to is_superuser=True)
# =====================================================================

class AdminDashboardStatsView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        check_and_expire_pending_orders()
        today = timezone.now().replace(hour=0, minute=0, second=0, microsecond=0)
        start_of_month = timezone.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        
        total_merchants = Merchant.objects.count()
        active_merchants = Merchant.objects.filter(is_active=True).count()
        
        volume_today = DepositOrder.objects.filter(
            status='SUCCESS', 
            completed_at__gte=today
        ).aggregate(sum=Sum('actual_amount'))['sum'] or Decimal('0.00')
        
        volume_month = DepositOrder.objects.filter(
            status='SUCCESS', 
            completed_at__gte=start_of_month
        ).aggregate(sum=Sum('actual_amount'))['sum'] or Decimal('0.00')
        
        # Read platform WatchPay balance in real-time
        config = PlatformConfig.get_solo()
        rspay_bal = {"available": 0.00, "pending": 0.00, "total": 0.00, "gateway": "WatchPay"}

        if not config.watchpay_mch_id or not config.watchpay_payin_key:
            rspay_bal = {
                "available": 500000.00,
                "pending": 12000.00,
                "total": 512000.00,
                "mode": "WatchPay Sandbox",
                "gateway": "WatchPay",
            }
        else:
            from .watchpay_views import get_watchpay_client
            wp_client, _ = get_watchpay_client(request, config)
            res = wp_client.query_balance(timeout=4.0)
            if str(res.get('respCode', '')) == 'SUCCESS':
                avail = float(res.get('availableAmount') or res.get('balance') or 0.00)
                pend = float(res.get('frozenAmount') or res.get('pendingAmount') or 0.00)
                rspay_bal = {
                    "available": avail,
                    "pending": pend,
                    "total": avail + pend,
                    "mode": "WatchPay Live",
                    "gateway": "WatchPay",
                }
            else:
                err_detail = res.get('errorMsg') or res.get('tradeMsg') or 'Unable to query WatchPay balance'
                if not config.watchpay_payout_key:
                    err_detail = f"{err_detail} — WatchPay Payout Secret Key (watchpay_payout_key) is not set in Platform Settings. Balance & payout APIs require the separate Payout Key."
                rspay_bal = {
                    "available": 0.00,
                    "pending": 0.00,
                    "total": 0.00,
                    "mode": "WatchPay Live",
                    "gateway": "WatchPay",
                    "error": err_detail,
                }

        return Response({
            "total_merchants": total_merchants,
            "active_merchants": active_merchants,
            "volume_today": float(volume_today),
            "volume_month": float(volume_month),
            "rspay_balance": rspay_bal
        })


class MerchantViewSet(viewsets.ModelViewSet):
    """
    CRUD viewset for managing Merchants
    """
    serializer_class = MerchantSerializer
    permission_classes = [IsAdminUser]
    queryset = Merchant.objects.all().order_by('-created_at')

    def destroy(self, request, *args, **kwargs):
        # Instead of deleting, we can deactivate to prevent cascade deletions of financial records
        merchant = self.get_object()
        merchant.is_active = False
        merchant.save()
        return Response({"message": "Merchant deactivated successfully"})

    @action(detail=True, methods=['post'], url_path='toggle-red-flag')
    def toggle_red_flag(self, request, pk=None):
        """
        Toggles the Red Flag status for a merchant.
        Red-flagged merchants have their withdrawal requests held in PENDING until Admin clicks PROCEED.
        """
        merchant = self.get_object()
        merchant.is_red_flagged = not merchant.is_red_flagged
        merchant.save(update_fields=['is_red_flagged', 'updated_at'])
        state = "RED FLAGGED (withdrawals held for review)" if merchant.is_red_flagged else "CLEARED (withdrawals auto-process)"
        return Response({
            "message": f"{merchant.name} is now {state}.",
            "is_red_flagged": merchant.is_red_flagged,
        })

    @action(detail=True, methods=['post'], url_path='adjust-balance')
    def adjust_balance(self, request, pk=None):
        """
        Atomically CREDIT (+) or DEBIT (-) a merchant's wallet_balance and record
        an immutable MerchantBalanceLog audit entry.
        """
        from .models import MerchantBalanceLog

        action_type = str(request.data.get('action', '')).strip().upper()
        amount_raw = request.data.get('amount')
        note = str(request.data.get('note', '')).strip()

        if action_type not in ('CREDIT', 'DEBIT'):
            return Response({"error": "Action must be CREDIT or DEBIT"}, status=400)

        try:
            amount = Decimal(str(amount_raw))
            if amount <= 0:
                raise ValueError()
        except Exception:
            return Response({"error": "Amount must be a positive number"}, status=400)

        with transaction.atomic():
            merchant = Merchant.objects.select_for_update().get(pk=self.get_object().pk)
            before = merchant.wallet_balance

            if action_type == 'DEBIT':
                if before < amount:
                    return Response(
                        {"error": f"Insufficient wallet balance ({before:.2f} INR) to deduct {amount:.2f} INR"},
                        status=400,
                    )
                after = before - amount
            else:
                after = before + amount

            merchant.wallet_balance = after
            merchant.save(update_fields=['wallet_balance', 'updated_at'])

            log = MerchantBalanceLog.objects.create(
                merchant=merchant,
                admin_user=request.user if request.user.is_authenticated else None,
                action=action_type,
                amount=amount,
                balance_before=before,
                balance_after=after,
                note=note or f"Manual {action_type.lower()} by admin",
            )

        return Response({
            "message": f"Wallet balance updated ({action_type} {amount:.2f} INR)",
            "merchant_id": merchant.merchant_id,
            "wallet_balance": float(after),
            "log": {
                "id": str(log.id),
                "action": log.action,
                "amount": float(log.amount),
                "balance_before": float(log.balance_before),
                "balance_after": float(log.balance_after),
                "note": log.note,
                "admin": log.admin_user.username if log.admin_user else "admin",
                "created_at": log.created_at.isoformat(),
            },
        })

    @action(detail=True, methods=['get'], url_path='balance-logs')
    def balance_logs(self, request, pk=None):
        """
        Returns the full wallet balance adjustment log for a merchant (newest first).
        """
        from .models import MerchantBalanceLog
        merchant = self.get_object()
        logs = MerchantBalanceLog.objects.filter(merchant=merchant).select_related('admin_user')[:100]
        data = [
            {
                "id": str(l.id),
                "action": l.action,
                "amount": float(l.amount),
                "balance_before": float(l.balance_before),
                "balance_after": float(l.balance_after),
                "note": l.note or "",
                "admin": l.admin_user.username if l.admin_user else "admin",
                "created_at": l.created_at.isoformat(),
            }
            for l in logs
        ]
        return Response({"merchant_id": merchant.merchant_id, "merchant_name": merchant.name, "wallet_balance": float(merchant.wallet_balance), "logs": data})


class AdminDepositsListView(generics.ListAPIView):
    serializer_class = DepositOrderSerializer
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        check_and_expire_pending_orders()
        queryset = DepositOrder.objects.all()
        merchant_id = self.request.query_params.get('merchant')
        status_param = self.request.query_params.get('status')
        date_from = self.request.query_params.get('date_from')
        date_to = self.request.query_params.get('date_to')
        amount_min = self.request.query_params.get('amount_min')
        amount_max = self.request.query_params.get('amount_max')
        utr = self.request.query_params.get('utr')
        platform_order_id = self.request.query_params.get('platform_order_id')
        merchant_order_id = self.request.query_params.get('merchant_order_id')
        
        if merchant_id:
            queryset = queryset.filter(merchant__id=merchant_id)
        if status_param:
            queryset = queryset.filter(status=status_param)
        if date_from:
            queryset = queryset.filter(created_at__gte=date_from)
        if date_to:
            if len(date_to) == 10:
                queryset = queryset.filter(created_at__lte=f"{date_to} 23:59:59")
            else:
                queryset = queryset.filter(created_at__lte=date_to)
        if amount_min:
            queryset = queryset.filter(amount__gte=amount_min)
        if amount_max:
            queryset = queryset.filter(amount__lte=amount_max)
        if utr:
            queryset = queryset.filter(utr__icontains=utr)
        if platform_order_id:
            queryset = queryset.filter(platform_order_id__icontains=platform_order_id)
        if merchant_order_id:
            queryset = queryset.filter(merchant_order_id__icontains=merchant_order_id)
            
        return queryset


class AdminWithdrawalsListView(generics.ListAPIView):
    serializer_class = WithdrawalOrderSerializer
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        queryset = WithdrawalOrder.objects.all()
        merchant_id = self.request.query_params.get('merchant')
        status_param = self.request.query_params.get('status')
        date_from = self.request.query_params.get('date_from')
        date_to = self.request.query_params.get('date_to')
        amount_min = self.request.query_params.get('amount_min')
        amount_max = self.request.query_params.get('amount_max')
        utr = self.request.query_params.get('utr')
        platform_order_id = self.request.query_params.get('platform_order_id')
        merchant_order_id = self.request.query_params.get('merchant_order_id')
        
        if merchant_id:
            queryset = queryset.filter(merchant__id=merchant_id)
        if status_param:
            queryset = queryset.filter(status=status_param)
        if date_from:
            queryset = queryset.filter(created_at__gte=date_from)
        if date_to:
            if len(date_to) == 10:
                queryset = queryset.filter(created_at__lte=f"{date_to} 23:59:59")
            else:
                queryset = queryset.filter(created_at__lte=date_to)
        if amount_min:
            queryset = queryset.filter(amount__gte=amount_min)
        if amount_max:
            queryset = queryset.filter(amount__lte=amount_max)
        if utr:
            queryset = queryset.filter(utr__icontains=utr)
        if platform_order_id:
            queryset = queryset.filter(platform_order_id__icontains=platform_order_id)
        if merchant_order_id:
            queryset = queryset.filter(merchant_order_id__icontains=merchant_order_id)
            
        return queryset


class AdminProceedWithdrawalView(APIView):
    """
    Allows Super Admin to manually PROCEED a held PENDING withdrawal order
    and submit the payout request to upstream WatchPay.
    """
    permission_classes = [IsAdminUser]

    def post(self, request, pk):
        from .watchpay_views import get_watchpay_client
        from .utils import get_public_base_url

        with transaction.atomic():
            order = get_object_or_404(WithdrawalOrder.objects.select_for_update(), pk=pk)
            if order.status != 'PENDING':
                return Response(
                    {"error": f"Only PENDING withdrawals can be proceeded (current status: {order.status})."},
                    status=400,
                )

            config = PlatformConfig.get_solo()
            wp_client, is_sandbox = get_watchpay_client(request, config)
            base_public_url = get_public_base_url(request, config)
            wp_notify = f"{base_public_url}/api/watchpay_payout_notify.php"

            wp_res = wp_client.create_payout_order(
                mch_transfer_id=order.platform_order_id,
                amount=order.amount,
                account_name=order.account_name,
                account_number=order.account_number,
                ifsc_code=order.ifsc_code,
                bank_code=order.bank_code or config.watchpay_bank_code or 'IDPT0001',
                notify_url=wp_notify,
                remark=order.ext or order.ifsc_code or 'Admin Approved Payout',
            )

            if str(wp_res.get('respCode', '')) == 'SUCCESS':
                trade_no = wp_res.get('tradeNo') or wp_res.get('orderNo') or ''
                order.gateway_order_no = trade_no
                order.rspay_order_id = trade_no
                order.status = 'PROCESSING'
                order.admin_note = (
                    'Proceeded by admin to WatchPay Sandbox'
                    if is_sandbox
                    else 'Proceeded by admin to WatchPay Live'
                )
                order.save(update_fields=['gateway_order_no', 'rspay_order_id', 'status', 'admin_note'])
                return Response({
                    "message": f"Withdrawal {order.platform_order_id} proceeded to WatchPay successfully.",
                    "order": WithdrawalOrderSerializer(order).data,
                })
            else:
                locked_merchant = Merchant.objects.select_for_update().get(id=order.merchant_id)
                total_refund = order.amount + (order.fee_charged or Decimal('0.00'))
                locked_merchant.pending_balance = max(Decimal('0.00'), locked_merchant.pending_balance - order.amount)
                locked_merchant.wallet_balance += total_refund
                locked_merchant.save(update_fields=['pending_balance', 'wallet_balance', 'updated_at'])

                order.status = 'FAILED'
                order.fail_reason = wp_res.get('tradeMsg') or wp_res.get('errorMsg') or 'WatchPay payout error'
                order.admin_note = f"Admin proceed failed & auto-refunded: {order.fail_reason}"
                order.save(update_fields=['status', 'fail_reason', 'admin_note'])

                return Response(
                    {"error": f"Upstream WatchPay Payout Error: {order.fail_reason} (amount refunded to merchant wallet)"},
                    status=502,
                )


class AdminRSPayBalanceView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        config = PlatformConfig.get_solo()
        if not config.watchpay_mch_id or not config.watchpay_payin_key:
            return Response({
                "availableAmount": 500000.00,
                "pendingAmount": 12000.00,
                "totalAmount": 512000.00,
                "mode": "WatchPay Sandbox",
                "gateway": "WatchPay",
            })

        from .watchpay_views import get_watchpay_client
        wp_client, _ = get_watchpay_client(request, config)
        res = wp_client.query_balance(timeout=5.0)
        if str(res.get('respCode', '')) == 'SUCCESS':
            avail = float(res.get('availableAmount') or res.get('balance') or 0.00)
            pend = float(res.get('frozenAmount') or res.get('pendingAmount') or 0.00)
            return Response({
                "availableAmount": avail,
                "pendingAmount": pend,
                "totalAmount": avail + pend,
                "mode": "WatchPay Live",
                "gateway": "WatchPay",
            })
        err_detail = res.get('errorMsg') or res.get('tradeMsg') or 'WatchPay balance query failed'
        if not config.watchpay_payout_key:
            err_detail = f"{err_detail} — Please set WatchPay Payout Secret Key in Platform Settings."
        return Response({"error": err_detail}, status=400)


import socket
import urllib.parse

class AdminRSPayTestConnectionView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request):
        from .watchpay_views import get_watchpay_client
        config = PlatformConfig.get_solo()
        logs = []

        def log(msg):
            logs.append(f"[{timezone.now().strftime('%H:%M:%S')}] {msg}")

        log("Starting WatchPay Gateway Connectivity Diagnostics...")
        log(f"WatchPay Enabled: {config.watchpay_enabled}")
        log(f"WatchPay Base URL: {config.watchpay_base_url or 'NOT_SET'}")
        log(f"WatchPay Merchant ID: {config.watchpay_mch_id or 'NOT_SET (Sandbox Mode)'}")
        log(f"WatchPay Payin Key: {'SET (****' + config.watchpay_payin_key[-4:] + ')' if config.watchpay_payin_key else 'NOT_SET'}")
        log(f"WatchPay Payout Key: {'SET (****' + config.watchpay_payout_key[-4:] + ')' if config.watchpay_payout_key else 'NOT_SET'}")
        log(f"WatchPay Pay Type: {config.watchpay_pay_type or '101'}")
        log(f"Site Base URL Override: {config.site_base_url or 'AUTO'}")

        wp_client, is_sandbox = get_watchpay_client(request, config)
        if is_sandbox:
            log("Running in WatchPay SANDBOX SIMULATOR mode (no live credentials configured).")

        start_time = timezone.now()
        try:
            res = wp_client.query_balance(timeout=5.0)
            duration = (timezone.now() - start_time).total_seconds()
            log(f"Response received in {duration:.3f}s: {res}")
            if str(res.get('respCode', '')) == 'SUCCESS':
                log("SUCCESS! WatchPay MD5 signature and connectivity verified.")
                return Response({"success": True, "logs": logs})
            log(f"WARNING/ERROR: WatchPay returned {res.get('respCode') or 'FAIL'} - {res.get('errorMsg') or res.get('tradeMsg') or 'Check Merchant ID & Keys'}")
            if not config.watchpay_payout_key:
                log("NOTE: WatchPay Payout Secret Key (watchpay_payout_key) is NOT SET. /query/balance requires the separate Payout Key, not the Payin Key!")
            return Response({"success": False, "logs": logs})
        except Exception as e:
            log(f"ERROR - Connection failed: {str(e)}")
            return Response({"success": False, "logs": logs})


class PlatformConfigView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        config = PlatformConfig.get_solo()
        return Response(PlatformConfigSerializer(config).data)

    def post(self, request):
        config = PlatformConfig.get_solo()
        serializer = PlatformConfigSerializer(config, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=400)


# =====================================================================
# 5. BUILT-IN RSPAY SIMULATOR & CASHIER INTERFACES (DEBUG Sandbox)
# =====================================================================

@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def mock_rspay_create_deposit(request):
    """
    Simulates: POST /apii/in/createOrder
    """
    data = request.data
    logger.info(f"[SIMULATOR] Deposit Request: {data}")
    
    merchant_id = data.get('merchantId')
    merchant_order_id = data.get('merchantOrderId')  # This is PayNex's platform_order_id
    amount = data.get('amount')
    notify_url = data.get('notifyUrl')
    userName = data.get('userName')
    ext = data.get('ext')
    
    # Calculate mock checkout URL
    host = request.get_host()
    pay_url = f"http://{host}/mock/cashier/{merchant_order_id}/"
    rspay_order_id = f"SIM_D{uuid.uuid4().hex[:12].upper()}"
    
    return Response({
        "status": "200",
        "message": "success",
        "data": {
            "merchantId": merchant_id,
            "merchantOrderId": merchant_order_id,
            "orderId": rspay_order_id,
            "payUrl": pay_url,
            "amount": float(amount),
            "ext": ext
        }
    })


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def mock_rspay_create_payout(request):
    """
    Simulates: POST /apii/out/createOrder
    """
    data = request.data
    logger.info(f"[SIMULATOR] Payout Request: {data}")
    
    merchant_id = data.get('merchantId')
    merchant_order_id = data.get('merchantOrderId')
    amount = data.get('amount')
    notify_url = data.get('notifyUrl')
    ext = data.get('ext')
    
    rspay_order_id = f"SIM_W{uuid.uuid4().hex[:12].upper()}"
    
    # Asynchronously trigger payout success webhook after 3 seconds (or just return success for instant test)
    # We can perform a local thread callback to simulate the network delay
    def delayed_webhook():
        import time, requests
        time.sleep(3)
        cb_payload = {
            "merchantId": merchant_id,
            "merchantOrderId": merchant_order_id, # Our platform_order_id
            "orderId": rspay_order_id,
            "amount": float(amount),
            "paymentCurrency": "INR",
            "ext": ext,
            "state": 1, # Success
            "utr": f"30{uuid.uuid4().hex[:10].upper()}"
        }
        # Sign it using MOCK_SECRET_KEY
        cb_payload['sign'] = generate_signature(cb_payload, "MOCK_SECRET_KEY")
        try:
            requests.post(notify_url, json=cb_payload, timeout=5)
            logger.info("[SIMULATOR] Simulated payout webhook executed successfully")
        except Exception as e:
            logger.error(f"[SIMULATOR] Simulated payout callback failure: {e}")

    import threading
    threading.Thread(target=delayed_webhook).start()

    return Response({
        "status": "200",
        "message": "success",
        "data": {
            "state": 2, # Processing
            "failReason": None,
            "merchantId": merchant_id,
            "merchantOrderId": merchant_order_id,
            "orderId": rspay_order_id,
            "amount": float(amount),
            "ext": ext
        }
    })


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def mock_rspay_balance(request):
    """
    Simulates: POST /apii/bal
    """
    return Response({
        "status": "200",
        "message": "success",
        "data": {
            "availableAmount": 8847290.50,
            "pendingAmount": 1420.00,
            "totalAmount": 8848710.50
        }
    })


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def mock_rspay_query_deposit(request):
    """
    Simulates: POST /apii/in/queryOrder
    Reads real state from DB to stay 100% in sync.
    """
    # Call JIT to auto-expire if needed
    check_and_expire_pending_orders()
    
    mch_order = request.data.get('merchantOrderId')
    try:
        order = DepositOrder.objects.get(platform_order_id=mch_order)
        # Map DB status back to RSPay state (1=SUCCESS, 2=PROCESSING, 3=FAILED, 4=PARTIAL)
        state_map = {
            'SUCCESS': 1,
            'PENDING': 2,
            'FAILED': 3,
            'PARTIAL': 4
        }
        state = state_map.get(order.status, 2)
        
        return Response({
            "status": "200",
            "message": "success",
            "data": {
                "state": state,
                "merchantOrderId": mch_order,
                "orderId": order.rspay_order_id or f"SIM_D{uuid.uuid4().hex[:12].upper()}",
                "amount": float(order.amount),
                "factAmount": float(order.actual_amount),
                "utr": order.utr or ""
            }
        })
    except DepositOrder.DoesNotExist:
        return Response({
            "status": "400",
            "message": "Order not found"
        })


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def mock_rspay_query_payout(request):
    """
    Simulates: POST /apii/out/queryOrder
    Reads real state from DB to stay 100% in sync.
    """
    mch_order = request.data.get('merchantOrderId')
    try:
        order = WithdrawalOrder.objects.get(platform_order_id=mch_order)
        # Map DB status back to RSPay state (1=SUCCESS, 2=PROCESSING, 3=FAILED)
        state_map = {
            'SUCCESS': 1,
            'PROCESSING': 2,
            'PENDING': 2,
            'FAILED': 3
        }
        state = state_map.get(order.status, 2)
        
        return Response({
            "status": "200",
            "message": "success",
            "data": {
                "state": state,
                "merchantOrderId": mch_order,
                "orderId": order.rspay_order_id or f"SIM_W{uuid.uuid4().hex[:12].upper()}",
                "amount": float(order.amount),
                "utr": order.utr or ""
            }
        })
    except WithdrawalOrder.DoesNotExist:
        return Response({
            "status": "400",
            "message": "Order not found"
        })


@csrf_exempt
def mock_cashier_page(request, platform_order_id):
    """
    GET /mock/cashier/<platform_order_id>/
    Renders a stunning HTML mock checkout cashier page using TailwindCSS directly.
    """
    # Run the JIT check first to see if this order or other orders have expired!
    check_and_expire_pending_orders()
    
    # Fetch the pending deposit order from the platform DB
    order = get_object_or_404(DepositOrder, platform_order_id=platform_order_id)
    
    # Check if order is already failed/expired
    if order.status == 'FAILED':
        return HttpResponse(f"""
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Transaction Expired - Winpey</title>
            <script src="https://cdn.tailwindcss.com"></script>
            <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
            <style>
                body {{ font-family: 'Inter', sans-serif; }}
            </style>
        </head>
        <body class="bg-slate-950 text-slate-100 min-h-screen flex items-center justify-center p-4">
            <div class="bg-slate-900 border border-slate-800 rounded-2xl p-8 w-full max-w-md shadow-2xl text-center space-y-6">
                <div class="inline-flex items-center justify-center w-16 h-16 rounded-full bg-red-950/40 border border-red-500/20 text-red-400">
                    <svg xmlns="http://www.w3.org/2000/svg" class="h-8 w-8 animate-pulse" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
                        <path stroke-linecap="round" stroke-linejoin="round" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
                    </svg>
                </div>
                <div class="space-y-2">
                    <h2 class="text-xl font-bold text-white">Payment Request Expired</h2>
                    <p class="text-xs text-slate-400 leading-relaxed">
                        The 10-minute payment window for this transaction has closed. For your security, this transaction has been automatically cancelled.
                    </p>
                </div>
                <div class="bg-slate-950/60 p-4 rounded-xl border border-slate-800 space-y-2 text-left text-xs text-slate-400 font-mono">
                    <div><span class="text-slate-500">Order ID:</span> {platform_order_id}</div>
                    <div><span class="text-slate-500">Status:</span> <span class="text-red-400 font-bold">FAILED / EXPIRED</span></div>
                    <div><span class="text-slate-500">Timeout Limit:</span> 10 Minutes</div>
                </div>
                <p class="text-[11px] text-slate-500">
                    Please return to your merchant application or game and initiate a new deposit request.
                </p>
            </div>
        </body>
        </html>
        """, status=400)
    
    # SECURITY GUARD: Block mock cashier if the order is NOT a test order!
    if not order.is_test:
        return HttpResponseForbidden(f"""
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Access Denied - Winpey Security</title>
            <script src="https://cdn.tailwindcss.com"></script>
        </head>
        <body class="bg-slate-950 text-slate-100 min-h-screen flex items-center justify-center p-4">
            <div class="bg-slate-900 border border-slate-800 rounded-2xl p-8 w-full max-w-md shadow-2xl text-center space-y-4">
                <div class="inline-flex items-center justify-center w-16 h-16 rounded-full bg-red-950/50 border border-red-500/30 text-red-500 mb-2">
                    <svg xmlns="http://www.w3.org/2000/svg" class="h-8 w-8" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
                        <path stroke-linecap="round" stroke-linejoin="round" d="M12 15v2m0-6V9m0 12a9 9 0 110-18 9 9 0 010 18z" />
                    </svg>
                </div>
                <h2 class="text-xl font-bold text-white">Security Violation</h2>
                <p class="text-xs text-slate-400 leading-relaxed">
                    Direct sandbox cashier simulation is strictly prohibited for live production transactions.
                </p>
                <div class="bg-slate-950/60 p-3 rounded-lg border border-slate-800 text-[10px] text-slate-500 font-mono break-all">
                    ORDER ID: {platform_order_id}
                </div>
                <p class="text-[11px] text-amber-500 font-semibold">
                    This security event has been logged for administrative audit.
                </p>
            </div>
        </body>
        </html>
        """)
    
    if request.method == 'POST':
        # User entered 12-digit UTR and clicked complete
        utr = request.POST.get('utr', '304422678954')
        actual_amount = Decimal(request.POST.get('actual_amount', str(order.amount)))
        
        # Trigger webhook locally simulating RSPay's callback
        config = PlatformConfig.get_solo()
        secret = config.rspay_secret_key or "MOCK_SECRET_KEY"
        merchant_id = config.rspay_merchant_id or "MOCK_GATEWAY"
        
        cb_payload = {
            "merchantId": merchant_id,
            "merchantOrderId": platform_order_id, # Our unique ID
            "orderId": order.rspay_order_id or f"SIM_D{uuid.uuid4().hex[:12].upper()}",
            "state": 1, # Success
            "amount": float(order.amount),
            "actualAmount": float(actual_amount),
            "paymentCurrency": order.currency,
            "ext": order.ext or '',
            "utr": utr
        }
        
        # Sign payload using Platform Key
        cb_payload['sign'] = generate_signature(cb_payload, secret)
        
        # Execute webhook directly in the same thread and transaction context to avoid SQLite locks/deadlocks!
        success = False
        try:
            # 1. Log Webhook
            WebhookLog.objects.create(
                direction='INBOUND',
                order_type='DEPOSIT',
                payload=cb_payload,
                response_sent='success'
            )
            # 2. Process callback data
            process_deposit_callback_data(cb_payload)
            success = True
        except Exception as e:
            logger.error(f"Failed to process cashier simulated callback directly: {e}")
            
        # Render a success redirection page
        redirect_to = order.notify_url # Standard default or redirectUrl
        # Wait, the customer redirect URL in the DB is not saved directly, but we can fall back to the redirect url or notifyurl
        if order.merchant.redirect_url:
            redirect_to = order.merchant.redirect_url
            
        context = {
            "success": success,
            "redirect_url": redirect_to,
            "platform_order_id": platform_order_id,
            "amount": float(order.amount),
            "actual_amount": float(actual_amount),
            "utr": utr
        }
        return render_mock_success(context)
        
    # Render checkout page
    context = {
        "order": order,
        "merchant_name": order.merchant.name,
        "default_utr": f"30{uuid.uuid4().hex[:10].upper()}"
    }
    return render_mock_cashier(context)


def render_mock_cashier(context):
    html = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Winpey Upstream Simulator - RSPay Cashier</title>
        <script src="https://cdn.tailwindcss.com"></script>
        <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
        <style>
            body {{ font-family: 'Inter', sans-serif; }}
        </style>
    </head>
    <body class="bg-slate-900 text-slate-100 min-h-screen flex items-center justify-center p-4">
        <div class="bg-slate-800 border border-slate-700 rounded-2xl p-6 w-full max-w-md shadow-2xl relative overflow-hidden">
            <div class="absolute top-0 left-0 w-full h-1.5 bg-gradient-to-r from-orange-500 to-amber-500"></div>
            
            <div class="flex justify-between items-center mb-6">
                <span class="text-xs font-semibold tracking-wider text-orange-400 uppercase bg-orange-950/50 px-2.5 py-1 rounded-full border border-orange-900/50">RSPay Sandbox</span>
                <span class="text-xs text-slate-400">Order: {context['order'].platform_order_id}</span>
            </div>
            
            <div class="text-center mb-6">
                <p class="text-sm text-slate-400">Paying to Merchant</p>
                <h2 class="text-xl font-bold text-slate-100">{context['merchant_name']}</h2>
                <div class="mt-4 bg-slate-900/60 rounded-xl py-3 px-4 inline-block border border-slate-700/50">
                    <span class="text-3xl font-extrabold text-white">{context['order'].amount:.2f}</span>
                    <span class="text-sm font-semibold text-orange-400 ml-1">{context['order'].currency}</span>
                </div>
            </div>
            
            <form method="POST" class="space-y-4">
                <div>
                    <label class="block text-xs font-medium uppercase tracking-wider text-slate-400 mb-1.5">Simulated UTR (12-Digit Serial)</label>
                    <input type="text" name="utr" value="{context['default_utr']}" required
                           class="w-full bg-slate-900 border border-slate-700 rounded-xl py-3 px-4 text-white text-center font-mono text-lg focus:outline-none focus:ring-2 focus:ring-orange-500 focus:border-transparent transition" />
                    <p class="text-[11px] text-slate-400 mt-1">Submit this 12-digit UTR to trigger an auto-callback to Winpey.</p>
                </div>
                
                <div>
                    <label class="block text-xs font-medium uppercase tracking-wider text-slate-400 mb-1.5">Actual Received Amount (Inbound Callback)</label>
                    <input type="number" name="actual_amount" step="0.01" value="{context['order'].amount:.2f}" required
                           class="w-full bg-slate-900 border border-slate-700 rounded-xl py-3 px-4 text-white text-center font-bold text-lg focus:outline-none focus:ring-2 focus:ring-orange-500 focus:border-transparent transition" />
                    <p class="text-[11px] text-slate-400 mt-1">Allows simulating partial success cases where amounts differ.</p>
                </div>
                
                <button type="submit" 
                        class="w-full bg-gradient-to-r from-orange-500 to-amber-500 hover:from-orange-600 hover:to-amber-600 text-white font-bold py-3.5 px-4 rounded-xl shadow-lg shadow-orange-950/20 transform active:scale-[0.98] transition">
                    Simulate Payment Completion
                </button>
            </form>
            
            <div class="mt-6 border-t border-slate-700/60 pt-4 flex justify-between items-center text-xs text-slate-400">
                <span>Customer: {context['order'].user_name}</span>
                <span>Type: UPI QR (Type 2)</span>
            </div>
        </div>
    </body>
    </html>
    """
    return HttpResponse(html)


def render_mock_success(context):
    status_label = "Payment Logged & Webhook Dispatched!" if context['success'] else "Payment Simulated, but Webhook Failed"
    status_class = "text-green-400 bg-green-950/30 border-green-900/50" if context['success'] else "text-red-400 bg-red-950/30 border-red-900/50"
    
    html = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Winpey Upstream Simulator - Payment Success</title>
        <script src="https://cdn.tailwindcss.com"></script>
        <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
        <style>
            body {{ font-family: 'Inter', sans-serif; }}
        </style>
    </head>
    <body class="bg-slate-900 text-slate-100 min-h-screen flex items-center justify-center p-4">
        <div class="bg-slate-800 border border-slate-700 rounded-2xl p-6 w-full max-w-md shadow-2xl text-center relative overflow-hidden">
            <div class="absolute top-0 left-0 w-full h-1.5 bg-green-500"></div>
            
            <div class="w-16 h-16 bg-green-950/50 border border-green-500/30 rounded-full flex items-center justify-center mx-auto mb-4 text-green-400">
                <svg xmlns="http://www.w3.org/2000/svg" class="h-8 w-8" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M5 13l4 4L19 7" />
                </svg>
            </div>
            
            <h2 class="text-xl font-bold text-white mb-2">Simulated Payment Success</h2>
            <p class="text-sm text-slate-400 mb-4">Platform Order: {context['platform_order_id']}</p>
            
            <div class="border border-slate-700/60 rounded-xl px-4 py-3 bg-slate-900/40 text-left space-y-2 mb-6">
                <div class="flex justify-between text-xs">
                    <span class="text-slate-400">Amount Paid:</span>
                    <span class="font-bold text-white">{context['actual_amount']:.2f} INR</span>
                </div>
                <div class="flex justify-between text-xs">
                    <span class="text-slate-400">UTR:</span>
                    <span class="font-mono text-amber-400">{context['utr']}</span>
                </div>
            </div>
            
            <div class="border rounded-xl px-4 py-3 text-xs font-semibold mb-6 {status_class}">
                {status_label}
            </div>
            
            <a href="{context['redirect_url']}" 
               class="inline-block bg-slate-700 hover:bg-slate-650 text-white font-medium py-3 px-6 rounded-xl transition w-full text-center">
                Return to Merchant Website
            </a>
        </div>
    </body>
    </html>
    """
    return HttpResponse(html)


def cashier_error_page(request):
    """
    GET /pay/error/
    Renders a stunning HTML error page instructing the client to retry after 1 minute.
    """
    html = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Payment Gateway Busy - Winpey</title>
        <script src="https://cdn.tailwindcss.com"></script>
        <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
        <style>
            body { font-family: 'Inter', sans-serif; }
        </style>
    </head>
    <body class="bg-slate-950 text-slate-100 min-h-screen flex items-center justify-center p-4">
        <div class="bg-slate-900 border border-slate-800 rounded-2xl p-8 w-full max-w-md shadow-2xl relative overflow-hidden text-center space-y-6">
            <div class="absolute top-0 left-0 w-full h-1.5 bg-gradient-to-r from-red-500 to-orange-500"></div>
            
            <div class="inline-flex items-center justify-center w-16 h-16 rounded-full bg-orange-950/50 border border-orange-500/30 text-orange-500">
                <svg xmlns="http://www.w3.org/2000/svg" class="h-8 w-8 animate-pulse" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
                    <path stroke-linecap="round" stroke-linejoin="round" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
            </div>
            
            <div class="space-y-2">
                <h2 class="text-xl font-bold text-white">Please try after 1 minute</h2>
                <p class="text-xs text-slate-400 leading-relaxed">
                    The payment server is currently experiencing high request volume. For your security, please wait a moment before trying again.
                </p>
            </div>

            <div class="bg-slate-950/60 p-4 rounded-xl border border-slate-800 text-[11px] text-slate-400 space-y-2 text-left leading-relaxed">
                <div class="flex justify-between border-b border-slate-900 pb-1.5 font-medium">
                    <span class="text-slate-500">Error Code:</span>
                    <span class="text-red-400 font-mono">RATE_LIMIT_EXCEEDED</span>
                </div>
                <div class="flex justify-between pt-0.5">
                    <span class="text-slate-500">Suggested Action:</span>
                    <span class="text-amber-400 font-semibold">Do not refresh. Wait 60s.</span>
                </div>
            </div>

            <button onclick="window.history.back();"
                    class="w-full bg-slate-800 hover:bg-slate-700 text-white font-bold py-3.5 px-4 rounded-xl text-xs transition duration-200">
                Go Back to Merchant
            </button>
        </div>
    </body>
    </html>
    """
    return HttpResponse(html)


# =====================================================================
# 4. EXTENSION VIEWS (UTR Supplement, UTR Check, Payout Receipt)
# =====================================================================

class PublicDepositBindUtrView(APIView):
    authentication_classes = [MerchantAPIAuthentication]
    permission_classes = [AllowAny]

    def post(self, request):
        merchant = request.auth
        data = request.data

        # 1. Verify Signature
        if not verify_request_signature(data, merchant.api_secret):
            return Response({
                "status": "0",
                "message": "requests not correct, not correct sign"
            }, status=status.HTTP_400_BAD_REQUEST)

        merchant_order_id = data.get('merchant_order_id')
        utr = data.get('utr')

        if not all([merchant_order_id, utr]):
            return Response({
                "status": "0",
                "message": "requests not correct"
            }, status=status.HTTP_400_BAD_REQUEST)

        try:
            order = DepositOrder.objects.get(merchant=merchant, merchant_order_id=merchant_order_id)
        except DepositOrder.DoesNotExist:
            return Response({
                "status": "0",
                "message": "order not found"
            }, status=status.HTTP_404_NOT_FOUND)

        # Determine RSPay endpoint details
        config = PlatformConfig.get_solo()
        rspay_base = config.rspay_base_url or "https://api.rs-pay.cc"

        if not config.rspay_merchant_id or not config.rspay_secret_key:
            host = request.get_host()
            rspay_base = f"http://{host}/mock/rspay"
            rspay_client = RSPayClient(rspay_base, "MOCK_GATEWAY", "MOCK_SECRET_KEY")
        else:
            rspay_client = RSPayClient(rspay_base, config.rspay_merchant_id, config.rspay_secret_key)

        # Call upstream RSPay bind UTR endpoint
        # Pass order.platform_order_id as the merchantOrderId RSPay expects!
        rspay_res = rspay_client.bind_deposit_utr(order.platform_order_id, utr)

        if rspay_res.get('status') == '200' or rspay_res.get('code') == 200:
            order.utr = utr
            order.save()
            return Response({
                "status": "1",
                "message": "UTR bound successfully",
                "upstream_response": rspay_res
            })
        else:
            msg = rspay_res.get('message', 'bind UTR error')
            return Response({
                "status": "0",
                "message": f"Upstream error: {msg}",
                "upstream_response": rspay_res
            }, status=status.HTTP_502_BAD_GATEWAY)


class AdminRSPayCheckUtrView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request):
        utr = request.data.get('utr')
        if not utr:
            return Response({"error": "UTR is required"}, status=400)

        config = PlatformConfig.get_solo()
        rspay_base = config.rspay_base_url or "https://api.rs-pay.cc"

        if not config.rspay_merchant_id or not config.rspay_secret_key:
            host = request.get_host()
            rspay_base = f"http://{host}/mock/rspay"
            rspay_client = RSPayClient(rspay_base, "MOCK_GATEWAY", "MOCK_SECRET_KEY")
        else:
            rspay_client = RSPayClient(rspay_base, config.rspay_merchant_id, config.rspay_secret_key)

        rspay_res = rspay_client.check_utr_status(utr)
        return Response(rspay_res)


class AdminRSPayReceiptView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request, merchant_order_id):
        # Locate the withdrawal order (by our platform order ID)
        order = get_object_or_404(WithdrawalOrder, platform_order_id=merchant_order_id)

        config = PlatformConfig.get_solo()
        rspay_base = config.rspay_base_url or "https://api.rs-pay.cc"

        if not config.rspay_merchant_id or not config.rspay_secret_key:
            host = request.get_host()
            rspay_base = f"http://{host}/mock/rspay"
            rspay_client = RSPayClient(rspay_base, "MOCK_GATEWAY", "MOCK_SECRET_KEY")
        else:
            rspay_client = RSPayClient(rspay_base, config.rspay_merchant_id, config.rspay_secret_key)

        # Call dfOuterPZ with platform_order_id as the merchantOrderId
        rspay_res = rspay_client.get_payout_receipt(order.platform_order_id)
        return Response(rspay_res)


# =====================================================================
# 5. MOCK SIMULATOR ENDPOINTS FOR NEW API EXTENSIONS
# =====================================================================

@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def mock_rspay_bind_utr(request):
    """
    Mock endpoint for POST /apii/in/utr/bu
    """
    data = request.data
    secret = "MOCK_SECRET_KEY"
    if not verify_request_signature(data, secret):
        return JsonResponse({"status": 0, "message": "requests not correct, not correct sign"}, status=200)
    
    merchant_order_id = data.get('merchantOrderId')
    utr = data.get('utr')
    
    if not merchant_order_id or not utr:
        return JsonResponse({"status": 0, "message": "requests not correct"}, status=200)
        
    return JsonResponse({
        "status": "200",
        "message": "success",
        "data": {
            "merchantOrderId": merchant_order_id,
            "utr": utr,
            "state": "bound"
        }
    })


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def mock_rspay_check_utr(request):
    """
    Mock endpoint for POST /apii/in/utr/cha
    """
    data = request.data
    secret = "MOCK_SECRET_KEY"
    if not verify_request_signature(data, secret):
        return JsonResponse({"status": 0, "message": "requests not correct, not correct sign"}, status=200)
        
    utr = data.get('utr')
    if not utr:
        return JsonResponse({"status": 0, "message": "requests not correct"}, status=200)
        
    return JsonResponse({
        "status": "200",
        "message": "success",
        "data": {
            "utr": utr,
            "state": 1,  # 1: successful, 2: processing, 3: failed
            "amount": 200.00,
            "paymentCurrency": "INR"
        }
    })


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def mock_rspay_receipt(request):
    """
    Mock endpoint for POST /apii/dfOuterPZ
    """
    data = request.data
    secret = "MOCK_SECRET_KEY"
    if not verify_request_signature(data, secret):
        return JsonResponse({"code": 0, "msg": "requests not correct, not correct sign"}, status=200)
        
    merchant_order_id = data.get('merchantOrderId')
    if not merchant_order_id:
        return JsonResponse({"code": 0, "msg": "requests not correct"}, status=200)
        
    return JsonResponse({
        "code": 200,
        "msg": "success",
        "data": {
            "merchantOrderId": merchant_order_id,
            "receiptUrl": "https://api.rs-pay.cc/pz/sample_slip.png",
            "state": 1
        }
    })


# =====================================================================
# 6. MANDATORY TOTP-BASED 2FA & PASSWORD MANAGEMENT ENDPOINTS
# =====================================================================

class Merchant2FASetupInitView(APIView):
    """
    Optional/Fallback endpoint to re-initialize 2FA setup if needed.
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        import pyotp
        from .models import UserSecurity
        from .utils import encrypt_totp_secret, decrypt_totp_secret
        
        user = request.user
        security, created = UserSecurity.objects.get_or_create(user=user)
        
        if security.two_factor_enabled:
            return Response({"error": "2FA is already fully configured and active."}, status=status.HTTP_400_BAD_REQUEST)
            
        # Re-generate or pull existing
        if not security.two_factor_secret:
            raw_secret = pyotp.random_base32()
            security.two_factor_secret = encrypt_totp_secret(raw_secret)
            security.save()
        else:
            raw_secret = decrypt_totp_secret(security.two_factor_secret)
            
        totp = pyotp.TOTP(raw_secret)
        config = PlatformConfig.get_solo()
        issuer = config.platform_name or "Winpey"
        provisioning_uri = totp.provisioning_uri(name=user.username, issuer_name=issuer)
        
        return Response({
            "two_factor_secret": raw_secret,
            "provisioning_uri": provisioning_uri
        })


class Merchant2FASetupVerifyView(APIView):
    """
    Confirms first-time Google Authenticator configuration.
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        import pyotp
        from .models import UserSecurity
        from .utils import decrypt_totp_secret, log_security_action
        
        user = request.user
        code = request.data.get('code')
        
        if not code or not str(code).isdigit() or len(str(code)) != 6:
            return Response({"error": "A 6-digit verification code is required"}, status=status.HTTP_400_BAD_REQUEST)
            
        security = get_object_or_404(UserSecurity, user=user)
        
        if security.two_factor_enabled:
            return Response({"error": "2FA is already enabled"}, status=status.HTTP_400_BAD_REQUEST)
            
        if not security.two_factor_secret:
            return Response({"error": "2FA setup has not been initialized. Please log in again."}, status=status.HTTP_400_BAD_REQUEST)
            
        raw_secret = decrypt_totp_secret(security.two_factor_secret)
        totp = pyotp.TOTP(raw_secret)
        
        if not totp.verify(str(code), valid_window=1):
            log_security_action(user, "2FA_SETUP_FAILED", request, "Invalid verification pin code entered.")
            return Response({"error": "Invalid verification code"}, status=status.HTTP_400_BAD_REQUEST)
            
        # Enable 2FA
        security.two_factor_enabled = True
        security.two_factor_confirmed_at = timezone.now()
        security.force_two_factor_setup = False
        security.last_two_factor_verified_at = timezone.now()
        security.save()
        
        log_security_action(user, "2FA_SETUP_COMPLETED", request, "Mandatory Google Authenticator 2FA setup completed.")
        
        # Issue final verified JWT access and refresh token session
        refresh = RefreshToken.for_user(user)
        refresh['is_2fa_verified'] = True
        refresh['is_admin'] = user.is_superuser or user.is_staff
        
        response_data = {
            "access": str(refresh.access_token),
            "refresh": str(refresh),
            "must_change_password": security.must_change_password
        }
        
        if not (user.is_superuser or user.is_staff):
            try:
                response_data["merchant"] = MerchantSerializer(user.merchant_profile).data
            except Merchant.DoesNotExist:
                pass
        else:
            response_data["is_admin"] = True
            
        return Response(response_data)


class Merchant2FAVerifyView(APIView):
    """
    Subsequent Google Authenticator verification endpoint.
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        import pyotp
        from .models import UserSecurity
        from .utils import (
            decrypt_totp_secret, log_security_action,
            check_rate_limit, increment_rate_limit, clear_rate_limit
        )
        
        user = request.user
        code = request.data.get('code')
        
        if not code or not str(code).isdigit() or len(str(code)) != 6:
            return Response({"error": "A 6-digit verification code is required"}, status=status.HTTP_400_BAD_REQUEST)
            
        security = get_object_or_404(UserSecurity, user=user)
        
        if not security.two_factor_enabled:
            return Response({"error": "2FA is not enabled for this user"}, status=status.HTTP_400_BAD_REQUEST)
            
        # Rate limit wrong 2FA verification attempts
        rate_key = f"rate_limit_2fa_{user.username}"
        is_limited, remaining = check_rate_limit(rate_key, max_attempts=5, duration=300)
        if is_limited:
            log_security_action(user, "2FA_VERIFICATION_LOCKED_OUT", request, "Rate limited due to too many failed 2FA verification attempts.")
            return Response({"error": "Too many wrong attempts. Locked out of 2FA verification for 5 minutes."}, status=status.HTTP_429_TOO_MANY_REQUESTS)
            
        raw_secret = decrypt_totp_secret(security.two_factor_secret)
        totp = pyotp.TOTP(raw_secret)
        
        if not totp.verify(str(code), valid_window=1):
            increment_rate_limit(rate_key, duration=300)
            log_security_action(user, "2FA_VERIFICATION_FAILED", request, "Invalid 2FA code entered.")
            return Response({"error": "Invalid verification code"}, status=status.HTTP_400_BAD_REQUEST)
            
        # Success! Clear rate limits
        clear_rate_limit(rate_key)
        
        security.last_two_factor_verified_at = timezone.now()
        security.save()
        
        log_security_action(user, "2FA_VERIFIED_SUCCESS", request, "Google Authenticator 2FA pin verified successfully.")
        
        # Issue final verified JWT access and refresh token session
        refresh = RefreshToken.for_user(user)
        refresh['is_2fa_verified'] = True
        refresh['is_admin'] = user.is_superuser or user.is_staff
        
        response_data = {
            "access": str(refresh.access_token),
            "refresh": str(refresh),
            "must_change_password": security.must_change_password
        }
        
        if not (user.is_superuser or user.is_staff):
            try:
                response_data["merchant"] = MerchantSerializer(user.merchant_profile).data
            except Merchant.DoesNotExist:
                pass
        else:
            response_data["is_admin"] = True
            
        return Response(response_data)


class MerchantPasswordChangeView(APIView):
    """
    Profile password change portal inside the dashboard.
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        import re
        import pyotp
        from .models import UserSecurity
        from .utils import decrypt_totp_secret, log_security_action
        
        user = request.user
        old_password = request.data.get('old_password')
        new_password = request.data.get('new_password')
        confirm_password = request.data.get('confirm_password')
        code = request.data.get('code')
        
        if not all([old_password, new_password, confirm_password]):
            return Response({"error": "All password fields are required"}, status=status.HTTP_400_BAD_REQUEST)
            
        if new_password != confirm_password:
            return Response({"error": "New password and confirmation password do not match"}, status=status.HTTP_400_BAD_REQUEST)
            
        # Validate old password
        if not user.check_password(old_password):
            log_security_action(user, "PASSWORD_CHANGE_FAILED", request, "Incorrect old password entered.")
            return Response({"error": "Incorrect old password"}, status=status.HTTP_400_BAD_REQUEST)
            
        # Strength Check: Minimum 8 chars, 1 uppercase, 1 lowercase, 1 number, 1 special character
        password_regex = r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[!@#$%^&*(),.?\":{}|<>_\-+=\[\]\\/`~';]).{8,}$"
        if not re.match(password_regex, new_password):
            return Response({
                "error": "Password does not meet strength requirements: Minimum 8 characters, at least one uppercase letter, one lowercase letter, one number, and one special character."
            }, status=status.HTTP_400_BAD_REQUEST)
            
        # Verify active 2FA if configured
        security, created = UserSecurity.objects.get_or_create(user=user)
        if security.two_factor_enabled:
            if not code:
                return Response({"error": "Google Authenticator 2FA code is required"}, status=status.HTTP_400_BAD_REQUEST)
            raw_secret = decrypt_totp_secret(security.two_factor_secret)
            totp = pyotp.TOTP(raw_secret)
            if not totp.verify(str(code), valid_window=1):
                log_security_action(user, "PASSWORD_CHANGE_FAILED", request, "Invalid 2FA code entered during password change.")
                return Response({"error": "Invalid Google Authenticator code"}, status=status.HTTP_400_BAD_REQUEST)
                
        # Set new password
        user.set_password(new_password)
        user.save()
        
        security.must_change_password = False
        security.password_changed_at = timezone.now()
        security.save()
        
        log_security_action(user, "PASSWORD_CHANGED", request, "Profile password changed successfully.")
        
        return Response({"success": "Password changed successfully"})


class AdminReset2FAView(APIView):
    """
    Allows Super Admins to reset user's Google 2FA settings.
    """
    permission_classes = [IsAdminUser]

    def post(self, request):
        from .models import UserSecurity
        from .utils import log_security_action
        
        user_id = request.data.get('user_id')
        if not user_id:
            return Response({"error": "Missing user_id parameter"}, status=status.HTTP_400_BAD_REQUEST)
            
        user = get_object_or_404(User, id=user_id)
        security, created = UserSecurity.objects.get_or_create(user=user)
        
        security.two_factor_secret = None
        security.two_factor_enabled = False
        security.two_factor_confirmed_at = None
        security.force_two_factor_setup = True
        security.save()
        
        # Log Audits
        log_security_action(request.user, "ADMIN_RESET_2FA", request, f"Google 2FA security configuration reset for user: {user.username}.")
        log_security_action(user, "2FA_RESET_BY_ADMIN", request, f"Google 2FA security configuration reset by Administrator: {request.user.username}.")
        
        return Response({"success": f"2FA reset successfully for user {user.username}. They will be forced to setup 2FA again on next login."})


class AdminResetPasswordView(APIView):
    """
    Allows Super Admins to reset user passwords and toggle force change options.
    """
    permission_classes = [IsAdminUser]

    def post(self, request):
        import re
        from .models import UserSecurity
        from .utils import log_security_action
        
        user_id = request.data.get('user_id')
        new_password = request.data.get('new_password')
        force_change = request.data.get('force_change', True)
        
        if not user_id or not new_password:
            return Response({"error": "user_id and new_password fields are required"}, status=status.HTTP_400_BAD_REQUEST)
            
        user = get_object_or_404(User, id=user_id)
        
        # Strength check on admin password setting
        password_regex = r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[!@#$%^&*(),.?\":{}|<>_\-+=\[\]\\/`~';]).{8,}$"
        if not re.match(password_regex, new_password):
            return Response({
                "error": "Password does not meet strength requirements: Minimum 8 characters, at least one uppercase letter, one lowercase letter, one number, and one special character."
            }, status=status.HTTP_400_BAD_REQUEST)
            
        user.set_password(new_password)
        user.save()
        
        security, created = UserSecurity.objects.get_or_create(user=user)
        security.must_change_password = force_change
        security.save()
        
        # Log Audits
        log_security_action(request.user, "ADMIN_RESET_PASSWORD", request, f"Reset password for user: {user.username}. Forced password change: {force_change}.")
        log_security_action(user, "PASSWORD_RESET_BY_ADMIN", request, f"Password reset by Administrator: {request.user.username}. Force password change enabled: {force_change}.")
        
        return Response({"success": f"Password reset successfully for user {user.username}."})

