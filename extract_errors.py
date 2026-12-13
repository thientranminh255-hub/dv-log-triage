import re
import sys
from pathlib import Path

# Các mẫu dòng lỗi thường gặp trong log mô phỏng
PATTERNS = [
    r"UVM_ERROR", r"UVM_FATAL",
    r"Assertion .*failed", r"\bERROR\b", r"\bFATAL\b",
    r"Mismatch", r"mismatch",
]
regex = re.compile("|".join(PATTERNS))

def extract_errors(path):
    errors = []
    for n, line in enumerate(Path(path).read_text(errors="ignore").splitlines(), 1):
        if regex.search(line):
            errors.append((n, line.strip()))
    return errors

if __name__ == "__main__":
    log_file = sys.argv[1]
    found = extract_errors(log_file)
    print(f"{log_file}: {len(found)} dòng lỗi")
    for n, line in found:
        print(f"  [{n}] {line}")