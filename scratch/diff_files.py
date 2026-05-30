import difflib
import sys
import os

files_to_diff = [
    "docker-compose.yml",
    "test_gateway.py",
    "test_gateway_extension.py",
    "backend/gateway/utils.py",
    "frontend/Dockerfile",
    "frontend/src/App.jsx",
    "frontend/src/utils/api.js"
]

local_dir = r"c:\Users\ASUS\OneDrive\Desktop\Payment Gateway"
remote_dir = r"C:\Users\ASUS\Downloads\winpay"

for f in files_to_diff:
    local_path = os.path.join(local_dir, f.replace('/', os.sep))
    remote_path = os.path.join(remote_dir, f.replace('/', os.sep))
    
    if not os.path.exists(local_path) or not os.path.exists(remote_path):
        print(f"Skipping {f} (does not exist in both)")
        continue
        
    with open(local_path, 'r', encoding='utf-8', errors='ignore') as lf:
        local_lines = lf.readlines()
    with open(remote_path, 'r', encoding='utf-8', errors='ignore') as rf:
        remote_lines = rf.readlines()
        
    diff = list(difflib.unified_diff(
        local_lines, remote_lines,
        fromfile=f"local/{f}", tofile=f"remote/{f}"
    ))
    
    if diff:
        print("="*60)
        print(f"DIFF FOR: {f}")
        print("="*60)
        sys.stdout.writelines(diff)
        print("\n\n")
