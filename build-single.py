#!/usr/bin/env python3
"""Make ONE self-contained .html file (photos + music embedded) to send by Telegram.

Usage:  python3 build-single.py
Output: dist/Happy Birthday RATHA 🎂🎄.html
"""
import base64, mimetypes, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
src = (ROOT / "index.html").read_text(encoding="utf-8")

name = re.search(r'name:\s*"([^"]+)"', src)
name = name.group(1) if name else "You"

MEDIA = r'\.(?:jpe?g|png|webp|gif|mp3|m4a|ogg)'

def inline(m):
    rel = m.group(2)
    f = ROOT / rel
    if not f.is_file():
        return m.group(0)
    mime = mimetypes.guess_type(f.name)[0] or "application/octet-stream"
    data = base64.b64encode(f.read_bytes()).decode()
    print(f"  embedded {rel} ({f.stat().st_size // 1024} KB)")
    return f'{m.group(1)}data:{mime};base64,{data}{m.group(1)}'

out = re.sub(r'(["\'])([^"\'\s]+' + MEDIA + r')\1', inline, src, flags=re.I)

dist = ROOT / "dist"
dist.mkdir(exist_ok=True)
target = dist / f"Happy Birthday {name} 🎂🎄.html"
target.write_text(out, encoding="utf-8")
print(f"\n✅ {target.relative_to(ROOT)}  ({target.stat().st_size / 1024 / 1024:.1f} MB)")
