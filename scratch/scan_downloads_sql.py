import os

search_dir = r"C:\Users\ASUS\Downloads"
search_words = ["INR999888", "1717758441418", "rs-pay", "rspay", "apii/in", "safepay"]
matches = []

for root, dirs, files in os.walk(search_dir):
    for file in files:
        if file.endswith((".php", ".sql", ".txt", ".json", ".env")):
            path = os.path.join(root, file)
            # Skip extremely large SQL files if we don't have to read them fully, but let's check size
            size = os.path.getsize(path)
            if size > 100 * 1024 * 1024: # Skip files larger than 100MB to avoid slowdown
                print(f"Skipping too large file: {file} ({size / 1024 / 1024:.1f} MB)")
                continue
            try:
                with open(path, "r", encoding="utf-8", errors="ignore") as f:
                    for line_no, line in enumerate(f, 1):
                        for word in search_words:
                            if word.lower() in line.lower():
                                rel_path = os.path.relpath(path, search_dir)
                                print(f"[FOUND] {rel_path}:{line_no} (Word '{word}'):\n  {line.strip()[:200]}")
                                matches.append((rel_path, line_no, word))
            except Exception as e:
                pass

print(f"\nScan complete. Total matches: {len(matches)}")
