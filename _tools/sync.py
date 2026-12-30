"""Keep the static PPI alias identical to the canonical page."""
import argparse
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--check", action="store_true")
root = Path(__file__).resolve().parents[1]
source = (root / "index.html").read_bytes()
alias = root / "ppi/index.html"
if parser.parse_args().check:
    if not alias.exists() or alias.read_bytes() != source:
        raise SystemExit("Actualiza /ppi/ con python3 _tools/sync.py")
else:
    alias.parent.mkdir(exist_ok=True)
    alias.write_bytes(source)
