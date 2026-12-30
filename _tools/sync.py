"""Keep the static PPI alias identical to the canonical page."""
import argparse
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--check", action="store_true")
root = Path(__file__).resolve().parents[1]
check = parser.parse_args().check
for folder in (root, root / "en"):
    source = (folder / "index.html").read_text(encoding="utf-8")
    alias = folder / "ppi/index.html"
    # Keep the canonical URL, but pair each alias with its exact translation.
    target = "/ppi/" if folder != root else "/en/ppi/"
    original = "/" if folder != root else "/en/"
    link = f'class="language" href="{original}"'
    if source.count(link) != 1:
        raise SystemExit(f"Selector de idioma inesperado en {folder}")
    expected = source.replace(link, f'class="language" href="{target}"')
    if check:
        if not alias.exists() or alias.read_text(encoding="utf-8") != expected:
            raise SystemExit("Actualiza las rutas PPI con python3 _tools/sync.py")
    else:
        alias.parent.mkdir(exist_ok=True)
        alias.write_text(expected, encoding="utf-8")
