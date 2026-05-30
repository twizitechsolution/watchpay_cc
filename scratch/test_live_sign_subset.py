import hashlib
import requests
import json
import logging
import uuid
import time

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("LIVE_SUBSET")

def generate_signature_subset(params: dict, secret_key: str) -> str:
    # ONLY sign the specific 7 parameters that are signed in the RSPay documentation example!
    sign_keys = ["amount", "ext", "merchantId", "merchantOrderId", "notifyUrl", "type", "userName"]
    
    valid_params = {}
    for k in sign_keys:
        v = params.get(k)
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
    logger.info(f"String to sign (SUBSET): {string_to_sign}")
    return hashlib.sha256(string_to_sign.encode('utf-8')).hexdigest().lower()

def test_deposit():
    merchant_id = "INR999888"
    secret_key = "1717758441418"
    
    order_id = f"DEP{int(time.time())}{uuid.uuid4().hex[:6].upper()}"
    
    payload = {
        "merchantId": merchant_id,
        "amount": "100.00",
        "merchantOrderId": order_id,
        "notifyUrl": "http://winpey.com/webhook/rspay/deposit/",
        "redirectUrl": "http://winpey.com/payment/success/",
        "userName": "Sparsh",
        "type": 2,
        "paymentCurrency": "INR",
        "ext": "live_test"
    }
    
    # Generate signature using ONLY the 7 subset parameters!
    payload['sign'] = generate_signature_subset(payload, secret_key)
    
    logger.info(f"Payload to send: {json.dumps(payload)}")
    
    headers = {
        "Content-Type": "application/json"
    }
    
    r = requests.post("https://api.rs-pay.cc/apii/in/createOrder", json=payload, headers=headers, verify=False)
    logger.info(f"Status Code: {r.status_code}")
    logger.info(f"Response: {r.text}")

if __name__ == '__main__':
    test_deposit()
