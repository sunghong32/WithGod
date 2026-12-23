"""코레조 〈거룩한 밤(La Notte)〉(약 1528–30, 드레스덴 고전 거장 미술관) — 위키미디어 공용 Google Art Project 사본(3179×4332, 퍼블릭 도메인).

    python3 get_art.py <작업폴더>      # → art/holy-night-3179.jpg(원본) · art/holy-night.jpg(왼쪽 밝은 띠 24px 를 잘라 3155×4332)

https://commons.wikimedia.org/wiki/File:Correggio_-_The_Holy_Night_-_Google_Art_Project.jpg
"""
import sys
import urllib.request
from pathlib import Path

from PIL import Image

URL = 'https://upload.wikimedia.org/wikipedia/commons/2/2a/Correggio_-_The_Holy_Night_-_Google_Art_Project.jpg'
art = Path(sys.argv[1]) / 'art'
art.mkdir(parents=True, exist_ok=True)
src = art / 'holy-night-3179.jpg'
if not src.exists():
    req = urllib.request.Request(URL, headers={'User-Agent': 'withgod-reels/1.0 (painting download)'})
    src.write_bytes(urllib.request.urlopen(req, timeout=120).read())
im = Image.open(src).convert('RGB')
im.crop((24, 0, im.width, im.height)).save(art / 'holy-night.jpg', quality=95)
print(art / 'holy-night.jpg')
