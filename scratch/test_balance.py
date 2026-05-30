import hashlib
import requests
import json
import logging
import time

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("BALANCE_TEST")

def generate_balance_signature(merchant_id: str, timestamp: str, secret_key: str) -> str:
    # ASCII sorted order for /apii/bal is:
    # merchantId=<val>&timestamp=<val>&key=<key>
    string_to_sign = f"merchantId={merchant_id}&timestamp={timestamp}&key={secret_key}"
    logger.info(f"String to sign (balance): {string_to_sign}")
    # Signature result MUST be UPPERCASE for balance API!
    return hashlib.sha256(string_to_sign.encode('utf-8')).hexdigest().upper()

def test_balance():
    merchant_id = "INR999888"
    secret_key = "1717758441418"
    timestamp = str(int(time.time() * 1000))
    
    payload = {
        "merchantId": merchant_id,
        "timestamp": timestamp,
        "sign": generate_balance_signature(merchant_id, timestamp, secret_key)
    }
    
    headers = {"Content-Type": "application/json"}
    try:
        r = requests.post("https://api.rs-pay.cc/apii/bal", json=payload, headers=headers, verify=False, timeout=10)
        logger.info(f"Status Code: {r.status_code}")
        logger.info(f"Response: {r.text}")
    except Exception as e:
        logger.error(f"Error: {e}")

if __name__ == '__main__':
    test_balance()
