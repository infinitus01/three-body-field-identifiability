"""Compare all JSON outputs with the archived results using only Python 3."""
from pathlib import Path
import sys

reference = Path(__file__).resolve().parent / "results"
candidate = Path(sys.argv[1] if len(sys.argv) > 1 else "replay").resolve()
if not candidate.is_dir() or candidate.samefile(reference):
    raise SystemExit("Choose a separate replay output directory.")
expected = {p.name for p in reference.glob("*.json")}
observed = {p.name for p in candidate.glob("*.json")}
if len(expected) != 15:
    raise SystemExit("Expected 15 archived JSON files. Check the original package.")
changed = [name for name in sorted(expected & observed)
           if (reference / name).read_bytes() != (candidate / name).read_bytes()]
if expected != observed or changed:
    print("Missing:", sorted(expected - observed))
    print("Extra:", sorted(observed - expected))
    print("Changed:", changed)
    raise SystemExit("Byte comparison failed. Check versions and numerical differences.")
print(f"PASS {len(expected)} JSON files match byte for byte")
