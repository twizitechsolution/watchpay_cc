import hashlib
import requests
import json
import logging
import uuid
import time

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("LIVE_SEVEN_ONLY")

def generate_signature(params: dict, secret_key: str) -> str:
    filtered = {k: v for k, v in params.items() if k != 'sign'}
    valid_params = {}
    for k, v in filtered.items():
        if v is None:
            continue
        v_str = str(v).strip()
        if v_str == '' or v_str.lower() == 'none' or v_str.lower() == 'null':
            continue
        valid_params[k] = v_str
        
    sorted_keys = sorted(valid_params.keys())
    kv_pairs = [f"{k}={valid_params[k]}" for k in sorted_keys]
    joined = "&".join(kv_pairs)
    string_to_sign = f"{joined}&key={secret_key}"
    logger.info(f"String to sign: {string_to_sign}")
    return hashlib.sha256(string_to_sign.encode('utf-8')).hexdigest().lower()

def test_deposit(secret_key, test_name):
    logger.info(f"\n=== Running test: {test_name} ===")
    merchant_id = "INR999888"
    
    # Generate unique order ID
    order_id = f"DEP{int(time.time())}{uuid.uuid4().hex[:6].upper()}"
    
    payload = {
        "merchantId": merchant_id,
        "amount": "200.00",
        "merchantOrderId": order_id,
        "notifyUrl": "http://winpey.com/webhook/rspay/deposit/",
        "userName": "Sparsh",
        "type": 2,
        "ext": "live_test"
    }
    
    payload['sign'] = generate_signature(payload, secret_key)
    
    logger.info(f"Payload to send: {json.dumps(payload)}")
    
    headers = {
        "Content-Type": "application/json"
    }
    
    try:
        r = requests.post("https://api.rs-pay.cc/apii/in/createOrder", json=payload, headers=headers, verify=False, timeout=10)
        logger.info(f"Status Code: {r.status_code}")
        logger.info(f"Response: {r.text}")
    except Exception as e:
        logger.error(f"Error: {e}")

if __name__ == '__main__':
    # Test with correct key
    test_deposit("1717758441418", "CORRECT_SECRET_KEY")
    
    # Test with wrong key to see difference
    test_deposit("WRONG_SECRET_KEY", "WRONG_SECRET_KEY")
