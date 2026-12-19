import hashlib

def get_file_hash(filepath):
    sha256 = hashlib.sha256()
    with open(filepath, "rb") as f:
        data = f.read()
        sha256.update(data)
    return sha256.hexdigest()

file_path = input("Enter the full path of the file to check: ")
hash_value = get_file_hash(file_path)
print("SHA-256 hash of the file is:")
print(hash_value)