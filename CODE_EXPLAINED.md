# Code Explained, Line by Line

This file explains exactly what every line in both scripts does, in plain English. I wrote this so I can explain my own project confidently, including in an interview.

---

## hash_checker.py

```python
import hashlib
```
This brings in Python's built-in `hashlib` library. A library is a collection of ready-made tools someone else wrote, so I don't have to build hashing math myself. `hashlib` can do several types of hashing; I use SHA-256.

```python
def get_file_hash(filepath):
```
This starts a **function**, a named, reusable block of code. `filepath` is a **parameter**, a placeholder for whatever file path gets passed in when the function is called. Nothing runs yet, this just defines what the function will do.

```python
    sha256 = hashlib.sha256()
```
This creates a new, empty SHA-256 "calculator" object and stores it in a variable called `sha256`. Think of it as a blank running total that we're about to feed data into.

```python
    with open(filepath, "rb") as f:
```
This opens the file at `filepath`. `"rb"` means **r**ead in **b**inary mode, i.e. read the raw bytes of the file exactly as they are, not as text. This matters because a file could be an image, a PDF, or anything, not just readable text, and hashing needs the exact raw bytes.

`with ... as f:` is a safety pattern: it automatically closes the file when we're done with it, even if something goes wrong, so I don't have to remember to close it manually.

```python
        data = f.read()
```
This reads the entire contents of the file into memory, into a variable called `data`.

```python
        sha256.update(data)
```
This feeds those bytes into the hash calculator. `update()` can be called multiple times to feed data in chunks, but here I feed it all in one go since this is a small file.

```python
    return sha256.hexdigest()
```
`hexdigest()` converts the internal hash calculation into a readable string of letters and numbers (hexadecimal). `return` sends that string back out of the function to wherever the function was called from. This line is indented at the same level as `sha256 = ...`, meaning it's still part of the function, but it's outside the `with` block, so it runs after the file is closed.

```python
file_path = input("Enter the full path of the file to check: ")
```
This is where the actual program starts running (everything above was just *defining* the function, not running it). `input()` pauses the program, shows that message, and waits for the person to type something and press Enter. Whatever they type gets stored in `file_path`.

```python
hash_value = get_file_hash(file_path)
```
This **calls** the function I defined earlier, passing in the path the person typed. The function runs through all its steps and sends back the hash string, which gets stored here in `hash_value`.

```python
print("SHA-256 hash of the file is:")
print(hash_value)
```
These two lines just display the result on screen.

---

## fim.py

```python
import hashlib
import os
import json
```
Three libraries: `hashlib` for hashing (same as before), `os` for working with files and folders (listing files, building paths, checking if something exists), and `json` for saving and loading structured data to a file in a simple, readable format.

```python
BASELINE_FILE = "baseline.json"
```
A constant, a value I'm naming once at the top so I don't retype the filename everywhere. Capital letters is just a convention to signal "this doesn't change while the program runs."

```python
def get_file_hash(filepath):
    sha256 = hashlib.sha256()
    with open(filepath, "rb") as f:
        sha256.update(f.read())
    return sha256.hexdigest()
```
Same idea as before, just written slightly more compactly (`f.read()` is passed directly into `update()` instead of using a separate `data` variable first). Both do the same thing.

```python
def build_baseline(folder):
```
A new function. This is the "save a snapshot" mode.

```python
    baseline = {}
```
This creates an empty **dictionary**, a data structure that stores pairs of keys and values, here it'll be `filename → hash`.

```python
    for filename in os.listdir(folder):
```
`os.listdir(folder)` returns a list of every item's name inside that folder. This `for` loop runs the code below once for each item, with `filename` holding the current item's name each time.

```python
        full_path = os.path.join(folder, filename)
```
`os.path.join` safely combines the folder path and filename into one full path (handling slashes correctly, so I don't have to manually glue strings together).

```python
        if os.path.isfile(full_path):
```
This checks: is this actually a file, and not a subfolder? If it's a folder, we skip it (this version doesn't look inside subfolders).

```python
            baseline[filename] = get_file_hash(full_path)
```
If it is a file, hash it using the function from before, and store the result in the `baseline` dictionary under that filename.

```python
    with open(BASELINE_FILE, "w") as f:
        json.dump(baseline, f, indent=2)
```
Open (or create) `baseline.json` in `"w"` (**w**rite) mode, and `json.dump` writes the dictionary into that file in JSON format, a standard, human-readable way to store structured data. `indent=2` just makes it nicely formatted instead of one long unreadable line.

```python
    print(f"Baseline saved for {len(baseline)} files.")
```
`len(baseline)` counts how many entries are in the dictionary. The `f"..."` is an **f-string**, a way to insert a variable's value directly into a printed message.

```python
def check_folder(folder):
```
The second mode: compare the current folder against the saved baseline.

```python
    if not os.path.exists(BASELINE_FILE):
        print("No baseline found. Run build first.")
        return
```
Safety check: if `baseline.json` doesn't exist yet, print a message and `return` immediately, stopping the function here, instead of crashing further down trying to open a file that isn't there.

```python
    with open(BASELINE_FILE, "r") as f:
        baseline = json.load(f)
```
Open the baseline file in `"r"` (**r**ead) mode and `json.load` converts its contents back into a Python dictionary.

```python
    current_files = set(os.listdir(folder))
    baseline_files = set(baseline.keys())
```
A **set** is a collection with no duplicates, used here because sets support easy comparisons. `current_files` is every file actually in the folder right now. `baseline_files` is every filename that was saved in the baseline (`.keys()` gets just the filenames, not the hashes, from the dictionary).

```python
    for filename in current_files & baseline_files:
```
`&` between two sets means "intersection", items present in **both**. So this loop only runs for files that existed in the baseline *and* still exist now, meaning we can actually check if their content changed.

```python
        full_path = os.path.join(folder, filename)
        current_hash = get_file_hash(full_path)
```
Rebuild the path and compute that file's hash **right now**.

```python
        if current_hash != baseline[filename]:
            print(f"[CHANGED] {filename}")
        else:
            print(f"[OK]      {filename}")
```
Compare today's hash to the one saved in the baseline. Different → the file's content changed. Same → nothing changed.

```python
    for filename in baseline_files - current_files:
        print(f"[DELETED] {filename}")
```
`-` between sets means "subtract", items in the first set but not the second. So this finds filenames that were in the baseline but are no longer in the folder, meaning the file was deleted.

```python
    for filename in current_files - baseline_files:
        print(f"[NEW]     {filename}")
```
The reverse: files that exist now but weren't in the baseline, meaning they're new since the last build.

```python
folder_to_watch = input("Enter the folder to monitor: ")
action = input("Type 'build' to save a baseline, or 'check' to compare: ")
```
This is where the program actually starts running. Ask the person for the folder, then ask what they want to do.

```python
if action == "build":
    build_baseline(folder_to_watch)
elif action == "check":
    check_folder(folder_to_watch)
else:
    print("Unknown action.")
```
Based on what the person typed, call the matching function. `elif` means "else if", checked only if the first `if` was false. If they typed something else entirely (a typo), print an error instead of guessing.

---

## Key concepts used, summarized

| Concept | What it means |
|---|---|
| Function (`def`) | A reusable, named block of code |
| Parameter | An input a function expects when called |
| Dictionary (`{}`) | Stores data as key → value pairs |
| Set | A collection with no duplicates, good for comparisons |
| `for` loop | Repeats code once per item in a list/set |
| `if` / `elif` / `else` | Runs different code depending on a condition |
| `with ... as` | Opens a file safely and closes it automatically |
| f-string (`f"..."`) | Lets you insert a variable's value into text |
| JSON | A simple text format for saving structured data to a file |
