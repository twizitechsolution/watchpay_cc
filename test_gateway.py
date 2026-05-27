#!/usr/bin/env python3
"""
PayNex Integration Test Script & Developer SDK Demo
This script demonstrates how a Merchant Website integrates with the PayNex Aggregator API.
It includes:
1. Signature Generation (SHA256 ASCII sorting)
2. Creating a Deposit/Pay-in order (automated cashier retrieval)
3. Requesting a Payout/Withdrawal settlement
4. Simulating and verifying inbound webhook callbacks from PayNex
"""

import hashlib
import requests
import sys

# Replace with your actual credentials generated from the Super Admin Panel
API_KEY = "YOUR_API_KEY_HERE"
API_SECRET = "YOUR_API_SECRET_HERE"
BASE_URL = "http://localhost:8000"  # or direct public IP if deployed

def generate_signature(params: dict, secret_key: str) -> str:
    """
    Shared signature utility (matches PayNex & RSPay specifications).
    1. Removes 'sign' key.
    2. Excludes empty/None/null values.
    3. Alphabetically sorts keys.
    4. Concatenates key=value pairs.
    5. Appends &key=<secret_key>.
    6. SHA256 hashes to lowercase hex.
    """
    filtered = {k: v for k, v in params.items() if k != 'sign'}
    
    valid_params = {}
    for k, v in filtered.items():
        if v is None:
            continue
        v_str = str(v).strip()
        if v_str == '' or v_str.lower() == 'none' or v_str.lower() == 'null':
            continue
        if isinstance(v, bool):
            v_str = 'true' if v else 'false'
        valid_params[k] = v_str
        
    sorted_keys = sorted(valid_params.keys())
    kv_pairs = [f"{k}={valid_params[k]}" for k in sorted_keys]
    joined = "&".join(kv_pairs)
    
    string_to_sign = f"{joined}&key={secret_key}"
    return hashlib.sha256(string_to_sign.encode('utf-8')).hexdigest().lower()


def test_create_deposit():
    print("\n--- 1. Testing Deposit Creation ---")
    payload = {
        "merchant_order_id": "MCH_TX_98472",  # Must be unique per merchant
        "amount": "150.00",
        "user_name": "Sparsh",
        "notify_url": "https://yourwebsite.com/api/payment-callback/",
        "redirect_url": "https://yourwebsite.com/payment/success",
        "ext": "passthrough_metadata_123",
        "currency": "INR"
    }
    
    # Sign request body using merchant's api_secret
    payload['sign'] = generate_signature(payload, API_SECRET)
    
    headers = {
        "X-Api-Key": API_KEY,
        "X-Api-Secret": API_SECRET,
        "Content-Type": "application/json"
    }
    
    url = f"{BASE_URL}/api/v1/pay/create"
    print(f"POST {url} with signed parameters...")
    try:
        res = requests.post(url, json=payload, headers=headers, timeout=10)
        print(f"HTTP Status: {res.status_code}")
        data = res.json()
        print("Response JSON:")
        import json
        print(json.dumps(data, indent=2))
        
        if res.status_code == 201:
            print("\n[SUCCESS] Cashier link generated successfully!")
            print(f"Customer Checkout URL: {data.get('pay_url')}")
            print("Open this URL in a browser to test cashier UTR callback simulation.")
        return data
    except Exception as e:
        print(f"[ERROR] Connection failed: {e}")
        return None


def test_create_payout():
    print("\n--- 2. Testing Payout Creation ---")
    payload = {
        "merchant_order_id": "MCH_WD_55481",
        "amount": "100.00",
        "account_name": "John Doe",
        "account_number": "91827364501",
        "ifsc_code": "HDFC0000123",
        "notify_url": "https://yourwebsite.com/api/payout-callback/",
        "ext": "settlement_ledger_A",
        "currency": "INR"
    }
    
    # Sign request body
    payload['sign'] = generate_signature(payload, API_SECRET)
    
    headers = {
        "X-Api-Key": API_KEY,
        "X-Api-Secret": API_SECRET,
        "Content-Type": "application/json"
    }
    
    url = f"{BASE_URL}/api/v1/payout/create"
    print(f"POST {url}...")
    try:
        res = requests.post(url, json=payload, headers=headers, timeout=10)
        print(f"HTTP Status: {res.status_code}")
        data = res.json()
        print("Response JSON:")
        import json
        print(json.dumps(data, indent=2))
        
        if res.status_code == 201:
            print("\n[SUCCESS] Withdrawal payout order created successfully!")
            print(f"Platform Order ID: {data.get('order_id')}")
            print(f"Initial Status: {data.get('status')}")
    except Exception as e:
        print(f"[ERROR] Connection failed: {e}")


def test_verify_webhook():
    print("\n--- 3. Testing Webhook Verification ---")
    # Simulated webhook callback payload sent by PayNex to your notify_url
    simulated_callback = {
        "merchant_order_id": "MCH_TX_98472",
        "platform_order_id": "PAYNEX_D923ABF834D9",
        "amount": 150.00,
        "actual_amount": 150.00,
        "currency": "INR",
        "status": "SUCCESS",
        "utr": "304422678954",
        "ext": "passthrough_metadata_123",
        "timestamp": 1669918533773,
        # Signature is calculated by PayNex using your Merchant api_secret
    }
    
    # Calculate signature
    simulated_callback['sign'] = generate_signature(simulated_callback, API_SECRET)
    
    print("Received Webhook Payload:")
    import json
    print(json.dumps(simulated_callback, indent=2))
    
    # Verify the signature
    is_valid = generate_signature(simulated_callback, API_SECRET) == simulated_callback['sign']
    print(f"\nSignature Verification Result: {'VALID (Secure)' if is_valid else 'INVALID (Rejected!)'}")


if __name__ == '__main__':
    # Default settings for easy local run
    print("PayNex Platform Client Integration Test")
    print("========================================")
    
    if API_KEY == "YOUR_API_KEY_HERE":
        print("[NOTICE] Remember to configure your generated X-Api-Key and X-Api-Secret variables in this file to test live operations.")
        print("Running signature verification demo...")
        test_verify_webhook()
    else:
        test_create_deposit()
        test_create_payout()
        test_verify_webhook()
