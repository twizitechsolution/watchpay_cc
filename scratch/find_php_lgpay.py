import os

search_dir = r"C:\Users\ASUS\Downloads\bdgwin20.us.cc new"
matches = []

for root, dirs, files in os.walk(search_dir):
    for file in files:
        if "lgpay" in file.lower():
            path = os.path.join(root, file)
            rel_path = os.path.relpath(path, search_dir)
            print(f"[FOUND FILE] {rel_path} (size: {os.path.getsize(path)} bytes)")
            matches.append(path)

print(f"\nScan complete. Total files containing 'lgpay' in name: {len(matches)}")
