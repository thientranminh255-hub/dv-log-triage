import json
import sys
import time
from pathlib import Path
from classify import classify_log

log_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("logs")
labels_file = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("labels.json")
labels = json.loads(labels_file.read_text())
correct = 0

for name, expected in labels.items():
    result = classify_log(Path(log_dir, name).read_text())
    got = result["category"]
    ok = got == expected
    correct += ok
    print(f"{'PASS' if ok else 'FAIL'} {name}: expected={expected}, bot={got}")
    time.sleep(4)

print(f"\nAccuracy: {correct}/{len(labels)} = {correct/len(labels):.0%}")