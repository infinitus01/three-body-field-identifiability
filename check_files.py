from hashlib import sha256
from pathlib import Path
base=Path(__file__).resolve().parent
items=(base/'SHA256SUMS.txt').read_text(encoding='utf8').splitlines()
for row in items:
    digest,name=row.split("  ",1)
    if sha256((base/name).read_bytes()).hexdigest()!=digest:
        raise SystemExit("Mismatch: "+name)
print(f"PASS {len(items)} archived files")
