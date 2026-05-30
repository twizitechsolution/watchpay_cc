import os
import zipfile

downloads_dir = r"C:\Users\ASUS\Downloads"
zip_files = [f for f in os.listdir(downloads_dir) if f.endswith(".zip")]

print("Searching zip files in Downloads for 'rspay'...")
for zname in zip_files:
    zpath = os.path.join(downloads_dir, zname)
    try:
        with zipfile.ZipFile(zpath, 'r') as zf:
            for name in zf.namelist():
                if "rspay" in name.lower() or "pay" in name.lower() and ("rs" in name.lower() or "lg" in name.lower()):
                    print(f"  [FOUND IN ZIP] {zname} -> {name}")
    except Exception as e:
        print(f"  Error reading {zname}: {e}")
