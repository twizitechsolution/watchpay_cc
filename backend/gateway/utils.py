import hashlib
import requests
import logging
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

logger = logging.getLogger(__name__)

def generate_signature(params: dict, secret_key: str) -> str:
    """
    Generates a SHA256 signature for parameters using the secret_key.
    1. Removes 'sign' parameter.
    2. Excludes None, empty string, or 'null' values.
    3. Sorts keys alphabetically (ASCII ascending).
    4. Concatenates key=value pairs with '&'.
    5. Appends '&key=<secret_key>'.
    6. Hashes with SHA256 and returns the lowercase hex string.
    """
    # 1. Remove 'sign' key
    filtered = {k: v for k, v in params.items() if k != 'sign'}
    
    # 2. Filter out None, empty strings, and 'null' text
    valid_params = {}
    for k, v in filtered.items():
        if v is None:
            continue
        v_str = str(v).strip()
        if v_str == '' or v_str.lower() == 'none' or v_str.lower() == 'null':
            continue
        # Format booleans as lowercase
        if isinstance(v, bool):
            v_str = 'true' if v else 'false'
        valid_params[k] = v_str
        
    # 3. Sort keys by ASCII ascending
    sorted_keys = sorted(valid_params.keys())
    
    # 4. Join as key=value&key=value
    kv_pairs = []
    for k in sorted_keys:
        kv_pairs.append(f"{k}={valid_params[k]}")
    joined = "&".join(kv_pairs)
    
    # 5. Append key
    string_to_sign = f"{joined}&key={secret_key}"
    
    # 6. Hash using SHA256
    return hashlib.sha256(string_to_sign.encode('utf-8')).hexdigest().lower()


class RSPayClient:
    """
    HTTP client for calling upstream RSPay endpoints.
    Uses platform credentials stored in PlatformConfig.
    """
    def __init__(self, base_url, merchant_id, secret_key):
        self.base_url = base_url.rstrip('/')
        self.merchant_id = merchant_id
        self.secret_key = secret_key

    def _post(self, path, data):
        url = f"{self.base_url}{path}"
        # Inject merchantId into data
        data['merchantId'] = self.merchant_id
        
        # Build signing string and log for debug
        filtered = {k: v for k, v in data.items() if k != 'sign'}
        valid_params = {}
        for k, v in filtered.items():
            if v is not None:
                v_str = str(v).strip()
                if v_str != '' and v_str.lower() != 'none' and v_str.lower() != 'null':
                    valid_params[k] = v_str
        sorted_keys = sorted(valid_params.keys())
        joined = "&".join([f"{k}={valid_params[k]}" for k in sorted_keys])
        string_to_sign = f"{joined}&key={self.secret_key}"
        
        # Generate signature
        sign_val = generate_signature(data, self.secret_key)
        
        # Always send lowercase sign
        data['sign'] = sign_val
        
        logger.info(f"[RSPAY DEBUG] Endpoint: {path}")
        logger.info(f"[RSPAY DEBUG] Payload: {data}")
        logger.info(f"[RSPAY DEBUG] Sign String: {string_to_sign}")
        logger.info(f"[RSPAY DEBUG] Generated Sign: {sign_val}")
        
        headers = {
            'Content-Type': 'application/json'
        }
        
        # Parse host and dynamically resolve to IPv4 address (bypassing potentially broken IPv6 routing on VPS hosts)
        target_url = url
        try:
            import urllib.parse
            import socket
            parsed = urllib.parse.urlparse(url)
            hostname = parsed.hostname
            # Only resolve if it's a domain name and not already an IP address
            if hostname and not hostname.replace('.', '').isdigit():
                # Force resolving to IPv4 family
                addr_info = socket.getaddrinfo(hostname, parsed.port or (443 if parsed.scheme == "https" else 80), socket.AF_INET)
                if addr_info:
                    ipv4_addr = addr_info[0][4][0]
                    port_str = f":{parsed.port}" if parsed.port else ""
                    target_url = f"{parsed.scheme}://{ipv4_addr}{port_str}{parsed.path}"
                    headers['Host'] = f"{hostname}{port_str}"
                    logger.info(f"Dynamically resolved {hostname} to IPv4: {ipv4_addr} (bypassed IPv6 virtual routing)")
        except Exception as resolve_err:
            logger.warning(f"Failed IPv4 dynamic DNS resolution: {resolve_err}. Using standard URL.")
            target_url = url
            
        try:
            response = requests.post(target_url, json=data, headers=headers, timeout=5, verify=False)
            response.raise_for_status()
            res_json = response.json()
            logger.info(f"[RSPAY DEBUG] RSPay Response: {res_json}")
            return res_json
        except Exception as e:
            logger.error(f"RSPay Request failed: {e}")
            return {"status": "500", "message": f"Connection error: {str(e)}"}

    def create_deposit_order(self, amount, merchant_order_id, notify_url, userName, redirect_url, ext="test", currency="INR"):
        """
        POST /apii/in/createOrder
        """
        payload = {
            "amount": f"{amount:.2f}" if isinstance(amount, (int, float)) else str(amount),
            "merchantOrderId": str(merchant_order_id),
            "notifyUrl": str(notify_url),
            "userName": str(userName),
            "redirectUrl": str(redirect_url),
            "type": 2, # Fixed at 2 for deposits
            "paymentCurrency": currency,
            "ext": str(ext)
        }
        return self._post('/apii/in/createOrder', payload)

    def create_payout_order(self, amount, merchant_order_id, notify_url, accountName, accountNumber, ifscCode, ext="payment", currency="INR"):
        """
        POST /apii/out/createOrder
        """
        payload = {
            "amount": f"{amount:.2f}" if isinstance(amount, (int, float)) else str(amount),
            "merchantOrderId": str(merchant_order_id),
            "notifyUrl": str(notify_url),
            "accountName": str(accountName),
            "accountNumber": str(accountNumber),
            "ifscCode": str(ifscCode),
            "type": 1, # Hardcoded payout type = 1
            "paymentCurrency": currency,
            "ext": str(ext)
        }
        return self._post('/apii/out/createOrder', payload)

    def query_deposit_order(self, merchant_order_id):
        """
        POST /apii/in/queryOrder
        """
        payload = {
            "merchantOrderId": str(merchant_order_id)
        }
        return self._post('/apii/in/queryOrder', payload)

    def query_payout_order(self, merchant_order_id):
        """
        POST /apii/out/queryOrder
        """
        payload = {
            "merchantOrderId": str(merchant_order_id)
        }
        return self._post('/apii/out/queryOrder', payload)

    def get_balance(self, timestamp):
        """
        POST /apii/bal
        """
        payload = {
            "timestamp": str(timestamp)
        }
        return self._post('/apii/bal', payload)

    def bind_deposit_utr(self, merchant_order_id, utr):
        """
        POST /apii/in/utr/bu
        Submits/binds a UTR number for a pending deposit order.
        """
        payload = {
            "merchantOrderId": str(merchant_order_id),
            "utr": str(utr)
        }
        return self._post('/apii/in/utr/bu', payload)

    def check_utr_status(self, utr):
        """
        POST /apii/in/utr/cha
        Query status of a UTR number.
        """
        payload = {
            "utr": str(utr)
        }
        return self._post('/apii/in/utr/cha', payload)

    def get_payout_receipt(self, merchant_order_id):
        """
        POST /apii/dfOuterPZ
        Fetches payment proof slips / vouchers.
        """
        payload = {
            "merchantOrderId": str(merchant_order_id)
        }
        return self._post('/apii/dfOuterPZ', payload)


# =====================================================================
# WATCHPAY (WATAIGLOBAL) MD5 SIGNING & HTTP CLIENT
# =====================================================================

def format_watchpay_amount(amount) -> str:
    """
    Formats amount without trailing .00 (e.g. '300', '1000', '150.5').
    """
    from decimal import Decimal
    d = Decimal(str(amount)).normalize()
    s = format(d, 'f')
    if '.' in s:
        s = s.rstrip('0').rstrip('.')
    return s or '0'


def get_ist_now_str() -> str:
    """
    Returns current timestamp string in Asia/Kolkata (Y-m-d H:i:s).
    """
    from datetime import datetime, timezone, timedelta
    ist = timezone(timedelta(hours=5, minutes=30))
    return datetime.now(ist).strftime('%Y-%m-%d %H:%M:%S')


def watchpay_sign(params: dict, merchant_key: str) -> str:
    """
    Exact WatchPay MD5 signing specification:
    1. Filter out 'sign', 'sign_type', 'signType', and any None or empty-string '' values.
    2. Sort remaining keys in ASCII ascending order.
    3. Build raw query string without URL-encoding values: k1=v1&k2=v2...&key=<merchant_key>.
    4. Return lowercase MD5 hex digest.
    """
    excluded = {'sign', 'sign_type', 'signType'}
    filtered = {}
    for k, v in (params or {}).items():
        if k in excluded or v is None:
            continue
        v_str = str(v)
        if v_str == '':
            continue
        filtered[str(k)] = v_str

    sorted_keys = sorted(filtered.keys())
    sign_source = '&'.join(f"{k}={filtered[k]}" for k in sorted_keys)
    sign_source = f"{sign_source}&key={merchant_key}"
    return hashlib.md5(sign_source.encode('utf-8')).hexdigest().lower()


def watchpay_verify(params: dict, merchant_key: str) -> bool:
    """
    Verifies a WatchPay MD5 signature using constant-time comparison.
    """
    import hmac
    if not params or not merchant_key:
        return False
    received = str(params.get('sign') or '').strip().lower()
    if not received:
        return False
    expected = watchpay_sign(params, merchant_key)
    return hmac.compare_digest(expected, received)


def get_public_base_url(request, config) -> str:
    """
    Returns the base URL for WatchPay notify_url & page_url.
    Uses PlatformConfig.site_base_url override if set, otherwise request scheme + host.
    """
    if config and getattr(config, 'site_base_url', None):
        return config.site_base_url.strip().rstrip('/')
    scheme = request.META.get('HTTP_X_FORWARDED_PROTO') or request.scheme or 'http'
    return f"{scheme}://{request.get_host()}"


class WatchPayClient:
    """
    HTTP client for WatchPay (Wataiglobal) Pay-in & Pay-out APIs.
    All requests use application/x-www-form-urlencoded with MD5 signatures.
    Zero hardcoded merchant credentials.
    """
    def __init__(self, base_url: str, mch_id: str, payin_key: str = '', payout_key: str = '', pay_type: str = '101', default_bank_code: str = 'IDPT0001'):
        self.base_url = (base_url or '').strip().rstrip('/')
        self.mch_id = (mch_id or '').strip()
        self.payin_key = (payin_key or '').strip()
        self.payout_key = (payout_key or '').strip()
        self.pay_type = (pay_type or '101').strip()
        self.default_bank_code = (default_bank_code or 'IDPT0001').strip()

    def _post_form(self, path: str, payload: dict, secret_key: str, timeout: float = 10.0) -> dict:
        url = f"{self.base_url}{path}"
        signed = dict(payload)
        signed['sign_type'] = 'MD5'
        signed['sign'] = watchpay_sign(signed, secret_key)

        logger.info(f"[WATCHPAY] POST {url} mch_id={signed.get('mch_id')} mch_order_no={signed.get('mch_order_no') or signed.get('mch_transferId')}")
        try:
            res = requests.post(
                url,
                data=signed,
                headers={'Content-Type': 'application/x-www-form-urlencoded'},
                timeout=timeout,
                verify=True,
            )
            data = res.json()
            logger.info(f"[WATCHPAY] Response {res.status_code} from {path}: {data}")
            return data
        except Exception as e:
            logger.error(f"[WATCHPAY] Request failed for {path}: {e}")
            return {'respCode': 'FAIL', 'tradeMsg': f'Connection error: {str(e)}', 'error': str(e)}

    def create_payin_order(self, mch_order_no: str, amount, notify_url: str, page_url: str, goods_name: str = 'Wallet Recharge', pay_type: str = None) -> dict:
        """
        POST <base_url>/pay/web
        """
        payload = {
            'version': '1.0',
            'mch_id': self.mch_id,
            'notify_url': str(notify_url),
            'page_url': str(page_url),
            'mch_order_no': str(mch_order_no),
            'pay_type': str(pay_type or self.pay_type or '101'),
            'trade_amount': format_watchpay_amount(amount),
            'order_date': get_ist_now_str(),
            'goods_name': str(goods_name or 'Wallet Recharge')[:50],
        }
        return self._post_form('/pay/web', payload, self.payin_key, timeout=10.0)

    def query_payin_order(self, mch_order_no: str, timeout: float = 2.5) -> dict:
        """
        POST <base_url>/query/pay
        """
        payload = {
            'mch_id': self.mch_id,
            'mch_order_no': str(mch_order_no),
        }
        return self._post_form('/query/pay', payload, self.payin_key, timeout=timeout)

    def create_payout_order(self, mch_transfer_id: str, amount, account_name: str, account_number: str, ifsc_code: str = '', bank_code: str = '', notify_url: str = '', remark: str = 'Payout') -> dict:
        """
        POST <base_url>/pay/transfer
        """
        payload = {
            'mch_id': self.mch_id,
            'mch_transferId': str(mch_transfer_id),
            'transfer_amount': format_watchpay_amount(amount),
            'apply_date': get_ist_now_str(),
            'bank_code': str(bank_code or self.default_bank_code or 'IDPT0001'),
            'receive_name': str(account_name),
            'receive_account': str(account_number),
            'remark': str(ifsc_code or remark),
        }
        if notify_url:
            payload['back_url'] = str(notify_url)
        return self._post_form('/pay/transfer', payload, self.payout_key or self.payin_key, timeout=10.0)

    def query_payout_order(self, mch_transfer_id: str, timeout: float = 5.0) -> dict:
        """
        POST <base_url>/query/transfer
        """
        payload = {
            'mch_id': self.mch_id,
            'mch_transferId': str(mch_transfer_id),
        }
        return self._post_form('/query/transfer', payload, self.payout_key or self.payin_key, timeout=timeout)

    def query_balance(self, timeout: float = 5.0) -> dict:
        """
        POST <base_url>/query/balance
        """
        payload = {
            'mch_id': self.mch_id,
        }
        return self._post_form('/query/balance', payload, self.payout_key or self.payin_key, timeout=timeout)


def get_fernet():
    import base64
    from django.conf import settings
    from cryptography.fernet import Fernet
    import hashlib
    key = hashlib.sha256(settings.SECRET_KEY.encode()).digest()
    key_b64 = base64.urlsafe_b64encode(key)
    return Fernet(key_b64)

def encrypt_totp_secret(plain_text: str) -> str:
    f = get_fernet()
    return f.encrypt(plain_text.encode()).decode()

def decrypt_totp_secret(cipher_text: str) -> str:
    f = get_fernet()
    return f.decrypt(cipher_text.encode()).decode()

def get_client_ip(request):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        return x_forwarded_for.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR')

def log_security_action(user, action, request=None, details=None):
    from .models import SecurityAuditLog
    ip = get_client_ip(request) if request else None
    ua = request.META.get('HTTP_USER_AGENT') if request else None
    SecurityAuditLog.objects.create(
        user=user,
        action=action,
        ip_address=ip,
        user_agent=ua,
        details=details
    )

def check_rate_limit(key, max_attempts=5, duration=300):
    from django.core.cache import cache
    attempts = cache.get(key, 0)
    if attempts >= max_attempts:
        return True, 0
    return False, max_attempts - attempts

def increment_rate_limit(key, duration=300):
    from django.core.cache import cache
    attempts = cache.get(key, 0)
    cache.set(key, attempts + 1, duration)

def clear_rate_limit(key):
    from django.core.cache import cache
    cache.delete(key)

