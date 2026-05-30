import os
import hashlib

def get_file_hash(filepath):
    hasher = hashlib.sha256()
    try:
        with open(filepath, 'rb') as f:
            while chunk := f.read(8192):
                hasher.update(chunk)
        return hasher.hexdigest()
    except Exception as e:
        return None

def compare_dirs(dir_local, dir_remote):
    ignore_dirs = {'.git', 'venv', 'node_modules', 'scratch', '__pycache__', '.idea', '.vscode'}
    ignore_files = {'.env', '.env.example', 'db.sqlite3', '.DS_Store', 'package-lock.json'}

    local_files = {}
    for root, dirs, files in os.walk(dir_local):
        dirs[:] = [d for d in dirs if d not in ignore_dirs]
        for f in files:
            if f in ignore_files:
                continue
            full_path = os.path.join(root, f)
            rel_path = os.path.relpath(full_path, dir_local)
            local_files[rel_path] = get_file_hash(full_path)

    remote_files = {}
    for root, dirs, files in os.walk(dir_remote):
        dirs[:] = [d for d in dirs if d not in ignore_dirs]
        for f in files:
            if f in ignore_files:
                continue
            full_path = os.path.join(root, f)
            rel_path = os.path.relpath(full_path, dir_remote)
            remote_files[rel_path] = get_file_hash(full_path)

    print("--- COMPARISON RESULTS ---")
    
    modified = []
    added_in_remote = []
    removed_in_remote = []

    for rel_path, remote_hash in remote_files.items():
        if rel_path not in local_files:
            added_in_remote.append(rel_path)
        elif local_files[rel_path] != remote_hash:
            modified.append(rel_path)

    for rel_path in local_files:
        if rel_path not in remote_files:
            removed_in_remote.append(rel_path)

    print(f"Modified files ({len(modified)}):")
    for f in modified:
        print(f"  M {f}")

    print(f"\nAdded in Remote/Download ({len(added_in_remote)}):")
    for f in added_in_remote:
        print(f"  A {f}")

    print(f"\nRemoved in Remote/Download ({len(removed_in_remote)}):")
    for f in removed_in_remote:
        print(f"  D {f}")

if __name__ == '__main__':
    local = r"c:\Users\ASUS\OneDrive\Desktop\Payment Gateway"
    remote = r"C:\Users\ASUS\Downloads\winpay"
    compare_dirs(local, remote)
