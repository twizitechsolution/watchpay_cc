#!/usr/bin/env python3
import hashlib
import time
import requests
import sys

BASE_URL = "http://localhost:8000"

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

def run_tests():
    print("==================================================")
    print("PayNex Upstream Extension Connection Verification")
    print("==================================================")
    
    # 1. Test Mock UTR Bind Endpoint
    print("\n1. Testing Upstream UTR Bind (/mock/rspay/apii/in/utr/bu)...")
    payload_bu = {
        "merchantOrderId": "PLATFORM_D_98472",
        "utr": "411061549123"
    }
    payload_bu['sign'] = generate_signature(payload_bu, "MOCK_SECRET_KEY")
    try:
        r = requests.post(f"{BASE_URL}/mock/rspay/apii/in/utr/bu", json=payload_bu, timeout=5)
        print("Status Code:", r.status_code)
        print("Response:", r.json())
        assert r.json().get("status") == "200", "UTR bind status must be 200"
        print("[SUCCESS] Mock UTR Bind validated successfully!")
    except Exception as e:
        print("[ERROR] Mock UTR Bind failed:", e)

    # 2. Test Mock UTR Checking Endpoint
    print("\n2. Testing Upstream UTR Check (/mock/rspay/apii/in/utr/cha)...")
    payload_cha = {
        "utr": "411061549123"
    }
    payload_cha['sign'] = generate_signature(payload_cha, "MOCK_SECRET_KEY")
    try:
        r = requests.post(f"{BASE_URL}/mock/rspay/apii/in/utr/cha", json=payload_cha, timeout=5)
        print("Status Code:", r.status_code)
        print("Response:", r.json())
        assert r.json().get("status") == "200", "UTR check status must be 200"
        print("[SUCCESS] Mock UTR Check validated successfully!")
    except Exception as e:
        print("[ERROR] Mock UTR Check failed:", e)

    # 3. Test Mock Payout Receipt Endpoint
    print("\n3. Testing Upstream Payout Receipt (/mock/rspay/apii/dfOuterPZ)...")
    payload_pz = {
        "merchantOrderId": "PLATFORM_W_55481"
    }
    payload_pz['sign'] = generate_signature(payload_pz, "MOCK_SECRET_KEY")
    try:
        r = requests.post(f"{BASE_URL}/mock/rspay/apii/dfOuterPZ", json=payload_pz, timeout=5)
        print("Status Code:", r.status_code)
        print("Response:", r.json())
        assert r.json().get("code") == 200, "Payout receipt status must be 200"
        print("[SUCCESS] Mock Payout Receipt validated successfully!")
    except Exception as e:
        print("[ERROR] Mock Payout Receipt failed:", e)

    print("\n==================================================")
    print("All RSPay Extension APIs mock tests finished!")
    print("==================================================")

if __name__ == "__main__":
    run_tests()
