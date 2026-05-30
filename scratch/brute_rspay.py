import hashlib
import requests
import json
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("BRUTE_RSPAY")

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
    return hashlib.sha256(string_to_sign.encode('utf-8')).hexdigest().lower()

def call_rspay(payload, secret_key):
    payload['sign'] = generate_signature(payload, secret_key)
    headers = {"Content-Type": "application/json"}
    try:
        r = requests.post("https://api.rs-pay.cc/apii/in/createOrder", json=payload, headers=headers, verify=False, timeout=5)
        return r.status_code, r.json()
    except Exception as e:
        return 500, str(e)

def test_combinations():
    merchant_id = "INR999888"
    secret_key = "1717758441418"
    
    # Let's test with a WRONG secret key to see what it returns!
    logger.info("--- Test: WRONG SECRET KEY ---")
    payload = {
        "merchantId": merchant_id,
        "amount": "200.00",
        "merchantOrderId": "DEP545717799617621279",
        "notifyUrl": "http://winpey.com/webhook/rspay/deposit/",
        "userName": "Sparsh",
        "type": 2,
        "ext": "test_deposit"
    }
    code, res = call_rspay(payload, "WRONG_SECRET_KEY")
    logger.info(f"Result with wrong key: {code} -> {res}")
    
    # Let's test with CORRECT secret key and ONLY standard fields
    logger.info("--- Test: CORRECT SECRET KEY ---")
    code, res = call_rspay(payload, secret_key)
    logger.info(f"Result with correct key: {code} -> {res}")

if __name__ == '__main__':
    test_combinations()
