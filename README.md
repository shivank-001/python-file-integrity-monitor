# Python File Integrity Monitor

A small command-line tool that detects when files in a folder have been changed, deleted, or added, by comparing their SHA-256 hashes against a saved baseline. This is the same idea behind real file integrity monitoring (FIM) tools used in SOCs, and it maps to CIS Control 3 (Data Protection) and NIST's guidance on detecting unauthorized changes to system files.

This was my first real Python project, written while learning the language, so the code is deliberately simple and every line is something I understand and can explain.

## Why this matters

Attackers who get access to a system often modify configuration files, drop new malicious files, or delete logs to hide their tracks. A SOC or blue team needs a way to know a file changed, even if nothing else alerts on it. That's what a hash-based integrity check gives you: a fingerprint of a file's exact contents, so even a one-character change produces a completely different hash.

## What's in this repo

- `hash_checker.py` — the first version. Takes one file path and prints its SHA-256 hash. This was step one, proving I could hash a single file correctly before building anything bigger.
- `fim.py` — the real tool. Can save a baseline of every file's hash in a folder, then later check the folder and report what changed, what was deleted, and what's new.

## How `fim.py` works

1. **Build mode**: walks every file in the target folder, computes its SHA-256 hash, and saves all of them to `baseline.json`.
2. **Check mode**: loads that saved baseline, recomputes every current file's hash, and compares:
   - Same hash as baseline → `[OK]`
   - Different hash → `[CHANGED]`
   - File was in the baseline but isn't in the folder anymore → `[DELETED]`
   - File is in the folder but wasn't in the baseline → `[NEW]`

## Testing it

I created a test folder with three files, built a baseline, then:
- appended text to one file (to simulate tampering)
- deleted another file
- added a new file
- left the third file untouched

Then ran a check. The tool correctly flagged all four outcomes in one run:

```
[OK]      file3.txt
[CHANGED] file1.txt
[DELETED] file2.txt
[NEW]     file4.txt
```

![Building the baseline](screenshots/01-build-baseline.png)

![Checking after tampering](screenshots/02-check-results.png)

The baseline itself is just a JSON file mapping filenames to their hashes:

![baseline.json contents](screenshots/03-baseline-json.png)

## Example proof that hashing works

Before writing `fim.py`, I tested `hash_checker.py` on the same file twice with no changes (identical hash both times), then modified the file and hashed it again (completely different hash). That confirmed the core idea before I built the folder-wide version on top of it.

## How to run it

```
python fim.py
```

It will ask for:
1. The folder path to monitor
2. Either `build` (save a new baseline) or `check` (compare against the saved one)

## Limitations and what I'd improve next

- The baseline only tracks files in the top level of a folder, not subfolders
- No automatic scheduling; it has to be run manually each time
- Doesn't send alerts anywhere, it only prints to the terminal
- A next step would be adding subfolder support and maybe writing results to a log file instead of just printing them

## Tools

Python 3.12, `hashlib`, `os`, `json`
