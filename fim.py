import hashlib
import os
import json

BASELINE_FILE = "baseline.json"

def get_file_hash(filepath):
    sha256 = hashlib.sha256()
    with open(filepath, "rb") as f:
        sha256.update(f.read())
    return sha256.hexdigest()

def build_baseline(folder):
    baseline = {}
    for filename in os.listdir(folder):
        full_path = os.path.join(folder, filename)
        if os.path.isfile(full_path):
            baseline[filename] = get_file_hash(full_path)
    with open(BASELINE_FILE, "w") as f:
        json.dump(baseline, f, indent=2)
    print(f"Baseline saved for {len(baseline)} files.")

def check_folder(folder):
    if not os.path.exists(BASELINE_FILE):
        print("No baseline found. Run build first.")
        return
    with open(BASELINE_FILE, "r") as f:
        baseline = json.load(f)
    current_files = set(os.listdir(folder))
    baseline_files = set(baseline.keys())
    for filename in current_files & baseline_files:
        full_path = os.path.join(folder, filename)
        current_hash = get_file_hash(full_path)
        if current_hash != baseline[filename]:
            print(f"[CHANGED] {filename}")
        else:
            print(f"[OK]      {filename}")
    for filename in baseline_files - current_files:
        print(f"[DELETED] {filename}")
    for filename in current_files - baseline_files:
        print(f"[NEW]     {filename}")

folder_to_watch = input("Enter the folder to monitor: ")
action = input("Type 'build' to save a baseline, or 'check' to compare: ")

if action == "build":
    build_baseline(folder_to_watch)
elif action == "check":
    check_folder(folder_to_watch)
else:
    print("Unknown action.")