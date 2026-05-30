import os

search_dir = r"C:\Users\ASUS\Downloads\bdgwin20.us.cc new"
matches = []

for root, dirs, files in os.walk(search_dir):
    for file in files:
        if file.endswith((".php", ".html", ".js")):
            path = os.path.join(root, file)
            try:
                with open(path, "r", encoding="utf-8", errors="ignore") as f:
                    for line_no, line in enumerate(f, 1):
                        if "DEP" in line:
                            # Print matching line
                            rel_path = os.path.relpath(path, search_dir)
                            print(f"[FOUND] {rel_path}:{line_no} -> {line.strip()[:150]}")
                            matches.append((rel_path, line_no, line.strip()))
            except Exception as e:
                pass

print(f"\nScan complete. Total matches: {len(matches)}")
