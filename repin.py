"""Refresh the CSP hashes after editing the inline JS or CSS."""
from pathlib import Path
import base64, hashlib, re

page = Path(__file__).resolve().parent / "public" / "index.html"
source = page.read_text(encoding="utf-8")
for directive, tag in [("style-src", "style"), ("script-src", "script")]:
    payload = re.search(rf"<{tag}>(.*?)</{tag}>", source, re.S).group(1)
    value = base64.b64encode(hashlib.sha256(payload.encode()).digest()).decode()
    source = re.sub(rf"{directive} 'sha256-[^']+'", f"{directive} 'sha256-{value}'", source)
page.write_text(source, encoding="utf-8")
