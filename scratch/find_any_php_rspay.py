import os

search_dir = r"C:\Users\ASUS\Downloads\bdgwin20.us.cc new"
matches = []

search_words = ["rs-pay", "rspay", "lg-pay", "lgpay", "safepay", "apii", "createOrder"]

for root, dirs, files in os.walk(search_dir):
    for file in files:
        if file.endswith((".php", ".html", ".js", ".txt", ".sql")):
            path = os.path.join(root, file)
            try:
                with open(path, "r", encoding="utf-8", errors="ignore") as f:
                    for line_no, line in enumerate(f, 1):
                        for word in search_words:
                            if word.lower() in line.lower():
                                rel_path = os.path.relpath(path, search_dir)
                                print(f"[FOUND] {rel_path}:{line_no} (Word '{word}'):\n  {line.strip()[:150]}")
                                matches.append((rel_path, line_no, word, line.strip()))
            except Exception as e:
                pass

print(f"\nScan complete. Total matches: {len(matches)}")
