#!/usr/bin/env python3
"""Put new photos into photos/ and run:  python3 prepare-photos.py

- Every image in photos/ (jpg, jpeg, png, webp — any name) is resized to 800px wide
  and saved as photos/1.jpg, photos/2.jpg, ... (sorted by name).
- The originals are moved to photos-original/ (not uploaded, ignored by git).
- CONFIG.photos in index.html is rewritten, and the photos are spread over the
  messages (2 per message).
"""
import re, shutil
from pathlib import Path
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent
PHOTOS, ORIG = ROOT / "photos", ROOT / "photos-original"
EXT = {".jpg", ".jpeg", ".png", ".webp"}

def natural(p):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", p.name)]

files = sorted((f for f in PHOTOS.iterdir() if f.suffix.lower() in EXT), key=natural)
if not files:
    raise SystemExit("No images found in photos/ — put your pictures there first.")

# 1. load everything first, then move originals away (so 1.jpg can be reused safely)
images = []
for f in files:
    im = ImageOps.exif_transpose(Image.open(f)).convert("RGB")
    if im.width > 800:
        im = im.resize((800, round(im.height * 800 / im.width)), Image.LANCZOS)
    images.append(im)
ORIG.mkdir(exist_ok=True)
for f in files:
    target = ORIG / f.name
    n = 1
    while target.exists():
        target = ORIG / f"{f.stem}-{n}{f.suffix}"; n += 1
    shutil.move(str(f), target)

# 2. save as 1.jpg, 2.jpg, ...
for i, im in enumerate(images, 1):
    im.save(PHOTOS / f"{i}.jpg", quality=80, optimize=True, progressive=True)
N = len(images)
print(f"✅ {N} photos → photos/1.jpg … photos/{N}.jpg  (originals in photos-original/)")

# 3. update CONFIG in index.html
html_path = ROOT / "index.html"
html = html_path.read_text(encoding="utf-8")
listing = "".join(f'    "photos/{i}.jpg",\n' for i in range(1, N + 1))
html, ok = re.subn(r"(  photos: \[[^\n]*\n)(?:\s*\"[^\"]*\",\n)*(\s*\],)", lambda m: m.group(1) + listing + m.group(2), html, count=1)
if not ok:
    raise SystemExit("Could not find CONFIG.photos in index.html")
k = iter(range(1000))
def spread(_):
    j = next(k)
    return f"pics: [{(2 * j) % N}, {(2 * j + 1) % N}]"
html = re.sub(r"pics: \[\d+, \d+\]", spread, html)
html_path.write_text(html, encoding="utf-8")
print("✅ index.html updated (CONFIG.photos + 2 photos per message)")
