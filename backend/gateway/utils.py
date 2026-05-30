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

