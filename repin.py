"""Refresh the inline CSP and the desktop asset's Subresource Integrity pin."""
from pathlib import Path
import base64
import hashlib
import re

public = Path(__file__).resolve().parent / "public"
page = public / "index.html"
source = page.read_text(encoding="utf-8")
asset = (public / "assets" / "sf26.js").read_bytes()
asset_digest = "sha256-" + base64.b64encode(hashlib.sha256(asset).digest()).decode()
revision = hashlib.sha256(asset).hexdigest()[:12]
source = re.sub(r"const SF26_INTEGRITY = '[^']+';", f"const SF26_INTEGRITY = '{asset_digest}';", source)
source = re.sub(r"const SF26_REVISION = '[^']+';", f"const SF26_REVISION = '{revision}';", source)
for directive, tag in [("style-src", "style"), ("script-src", "script")]:
    payload = re.search(rf"<{tag}>(.*?)</{tag}>", source, re.S).group(1)
    value = base64.b64encode(hashlib.sha256(payload.encode()).digest()).decode()
    asset_pin = f" '{asset_digest}'" if tag == "script" else ""
    source = re.sub(rf"{directive} 'sha256-[^']+'(?: 'sha256-[^']+')?", f"{directive} 'sha256-{value}'{asset_pin}", source)
page.write_text(source, encoding="utf-8")
