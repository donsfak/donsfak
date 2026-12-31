from pathlib import Path
import re
from urllib.parse import unquote, urlsplit
import xml.etree.ElementTree as ET

readme = Path("README.md").read_text(encoding="utf-8")
if not re.search(r"^## .+", readme, re.MULTILINE):
    raise SystemExit("README.md: missing section headings")

references = re.findall(r"\]\(([^)\n]*)\)", readme)
references += re.findall(r"""(?:href|src)=["']([^"']*)["']""", readme)
images = set()
for target in references:
    url = urlsplit(target)
    if url.scheme in ("https", "http", "mailto") or target.startswith("#"):
        continue
    path = Path(unquote(url.path))
    if path.is_absolute() or ".." in path.parts or not path.is_file():
        raise SystemExit(f"Invalid local reference: {target}")
    if path.suffix == ".svg":
        images.add(path)

assets = set(Path("assets").glob("*.svg"))
if not images or assets != images:
    raise SystemExit(f"Check SVG references: {assets ^ images}")
for path in sorted(assets):
    if ET.parse(path).getroot().tag != "{http://www.w3.org/2000/svg}svg":
        raise SystemExit(f"Invalid SVG root: {path}")
print(f"README OK, {len(assets)} SVG files validated")
