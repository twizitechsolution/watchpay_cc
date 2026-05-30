import hashlib
import requests
import json
import logging
import uuid
import time

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("LIVE_COMBOS")

def sign_subset(params: dict, secret_key: str) -> str:
    sign_keys = ["amount", "ext", "merchantId", "merchantOrderId", "notifyUrl", "type", "userName"]
    valid_params = {}
    for k in sign_keys:
        v = params.get(k)
        if v is not None:
            valid_params[k] = str(v).strip()
    sorted_keys = sorted(valid_params.keys())
    joined = "&".join([f"{k}={valid_params[k]}" for k in sorted_keys])
    string_to_sign = f"{joined}&key={secret_key}"
    return hashlib.sha256(string_to_sign.encode('utf-8')).hexdigest().lower()

def sign_all(params: dict, secret_key: str) -> str:
    filtered = {k: v for k, v in params.items() if k != 'sign'}
    valid_params = {}
    for k, v in filtered.items():
        if v is not None:
            valid_params[k] = str(v).strip()
    sorted_keys = sorted(valid_params.keys())
    joined = "&".join([f"{k}={valid_params[k]}" for k in sorted_keys])
    string_to_sign = f"{joined}&key={secret_key}"
    return hashlib.sha256(string_to_sign.encode('utf-8')).hexdigest().lower()

def run_test(secret_key: str, use_subset_sign: bool, label: str):
    logger.info(f"\n--- TEST: {label} ---")
    merchant_id = "INR999888"
    order_id = f"DEP{int(time.time())}{uuid.uuid4().hex[:6].upper()}"
    
    payload = {
        "merchantId": merchant_id,
        "amount": "200.00",
        "merchantOrderId": order_id,
        "notifyUrl": "http://winpey.com/webhook/rspay/deposit/",
        "redirectUrl": "http://winpey.com/payment/success/",
        "userName": "Sparsh",
        "type": 2,
        "paymentCurrency": "INR",
        "ext": "live_test"
    }
    
    if use_subset_sign:
        payload['sign'] = sign_subset(payload, secret_key)
    else:
        payload['sign'] = sign_all(payload, secret_key)
        
    headers = {"Content-Type": "application/json"}
    try:
        r = requests.post("https://api.rs-pay.cc/apii/in/createOrder", json=payload, headers=headers, verify=False, timeout=10)
        logger.info(f"Status: {r.status_code} | Response: {r.text}")
    except Exception as e:
        logger.error(f"Error: {e}")

if __name__ == '__main__':
    # 1. Sign subset, correct key
    run_test("1717758441418", True, "Subset signing, Correct Key (1717758441418)")
    
    # 2. Sign subset, wrong key
    run_test("WRONG_SECRET_KEY", True, "Subset signing, Wrong Key")
    
    # 3. Sign all, correct key
    run_test("1717758441418", False, "All parameters signing, Correct Key (1717758441418)")
    
    # 4. Sign all, wrong key
    run_test("WRONG_SECRET_KEY", False, "All parameters signing, Wrong Key")
