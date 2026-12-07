"""Daily Verse 카드(1080×1350 JPEG) 렌더러 — 이 맥에서만 돈다 (이슈 #62).

**성경 지면 한 장(12/7 사용자 결정).** 성경책 한 페이지를 잘라 온 모양이다 — 맨 위에 책·장 머리말
(「JAMES 1」), 가운데 오늘의 절을 진하게, 그 앞뒤 절은 같은 크기로 흐리게 깔았다가 위아래로 사라지게,
절 번호는 성경처럼 위첨자, 아래에 장절과 아주 작은 @withgod.app. 종이 바탕 한 가지, 사진·그림·라벨·형광펜·
배경 단어·화살표는 없다.
12/7 사용자: 그 전 카드(감정 팔레트 + 라벨 스티커 + 형광펜 + 큰 배경 단어 + 앱 풀이 장)는 "예쁜 카드·광고
카드 같아서 성경 말씀으로 처음에 와닿지 않는다". 그 무렵 피드 31개의 저장이 0, 도달 평균 7이었다.
앱 풀이는 카드에서 빼고 캡션에 싣는다(caption.build_caption).

본문은 WEB 원문 그대로 절마다 싣는다(`posts.page_context`) — 앱 변환(card_text)의 말줄임표·따옴표 맞춤은
캡션에만 쓴다. 지면이라 앞뒤 절이 이어지기 때문이다.

HTML 을 Chrome 헤드리스로 찍고 Pillow 로 JPEG 로 바꾼다(API 는 JPEG 만 받는다). 운영 서버(1GB)는 렌더하지
않는다 — 미리 찍어 S3 에 올려 두고 서버는 게시만 한다.
"""
from __future__ import annotations

import html
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
FONTS = HERE / "fonts"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
W, H = 1080, 1350
JPEG_QUALITY = 92

# 오늘의 절 글자 크기 — 이 높이에 들어갈 때까지 줄인다. 앞뒤 절도 같은 크기(지면이라).
MAIN_MAX_PX, MAIN_MIN_PX, MAIN_LIMIT_H = 58, 36, 640

CSS = """
@font-face{font-family:"WGBook";src:url(FONTS/NotoSerif-Regular.ttf)}
@font-face{font-family:"WGSans";src:url(FONTS/inter_medium.ttf);font-weight:500}
@font-face{font-family:"WGSans";src:url(FONTS/inter_semibold.ttf);font-weight:600}
*{box-sizing:border-box;margin:0}
html,body{width:1080px;height:1350px;overflow:hidden}
body{-webkit-font-smoothing:antialiased;text-rendering:optimizeLegibility}
.s{position:relative;width:1080px;height:1350px;overflow:hidden;background:#f4eee2}
/* 종이 가장자리가 살짝 어둡게 */
.s::before{content:"";position:absolute;inset:0;
  background:radial-gradient(1200px 900px at 50% 45%,transparent 55%,rgba(120,95,60,.10))}
/* 종이 결 */
.s::after{content:"";position:absolute;inset:0;pointer-events:none;opacity:.07;mix-blend-mode:multiply;
  background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='300' height='300'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='3' stitchTiles='stitch'/><feColorMatrix values='0 0 0 0 .5 0 0 0 0 .45 0 0 0 0 .4 0 0 0 .9 0'/></filter><rect width='300' height='300' filter='url(%23n)'/></svg>")}
.head{position:absolute;top:96px;left:120px;right:120px;display:flex;align-items:center;gap:28px;
  font:500 24px "WGSans";letter-spacing:.32em;color:#9a8e7a;white-space:nowrap}
.head i{flex:1;height:1px;background:#d8cdb9}
.col{position:absolute;top:190px;bottom:230px;left:120px;right:120px;display:flex;flex-direction:column;
  font-family:"WGBook";line-height:1.52;color:#2a231c}
.prev,.next{flex:1;min-height:0;overflow:hidden;display:flex;flex-direction:column;gap:.35em}
.prev{justify-content:flex-end;-webkit-mask-image:linear-gradient(to bottom,transparent 12%,#000 92%)}
.next{justify-content:flex-start;-webkit-mask-image:linear-gradient(to top,transparent 12%,#000 92%)}
.nb{color:#b8ad99;flex:none}
.main{padding:.55em 0;flex:none;text-wrap:pretty}
sup{font:600 .5em "WGSans";vertical-align:.75em;margin-right:.35em;letter-spacing:0}
.nb sup{color:#c9bfae}
.main sup{color:#a0763f}
.ref{position:absolute;left:0;right:0;bottom:128px;text-align:center;font:500 26px "WGSans";
  letter-spacing:.06em;color:#8a7e6a}
.handle{position:absolute;left:0;right:0;bottom:56px;text-align:center;font:500 22px "WGSans";
  letter-spacing:.04em;color:#c2b8a5}
"""

FIT_JS = f"""<script>
document.fonts.ready.then(function(){{
  var m = document.querySelector('.main'), s = {MAIN_MAX_PX};
  m.style.fontSize = s + 'px';
  while (s > {MAIN_MIN_PX} && m.scrollHeight > {MAIN_LIMIT_H}) {{ s -= 1; m.style.fontSize = s + 'px'; }}
  document.querySelectorAll('.nb').forEach(function(e){{ e.style.fontSize = s + 'px'; }});
  document.body.setAttribute('data-ready', '1');
}});
</script>
"""


def _verses(rows: list, cls: str = "") -> str:
    """[(절 번호, 본문)] → 절마다 위첨자 번호. cls 를 주면 절마다 문단(앞뒤 절), 없으면 한 문단 안에 이어 쓴다."""
    parts = [f"<sup>{int(n)}</sup>{html.escape(str(t).strip())}" for n, t in rows]
    if cls:
        return "".join(f'<p class="{cls}">{p}</p>' for p in parts)
    return " ".join(parts)


def slide_html(s: dict) -> str:
    """성경 지면 한 장. s = {"kind": "page", "head": "JAMES 1", "ref": "James 1:5",
    "prev": [[절, 본문], …], "main": [[절, 본문], …], "next": [[절, 본문], …]}."""
    if s.get("kind") != "page":
        raise ValueError(s.get("kind"))
    if not s.get("main"):
        raise ValueError("오늘의 절(main)이 비어 있다")
    e = html.escape
    body = (f'<div class="head"><i></i>{e(s["head"])}<i></i></div>'
            f'<div class="col"><div class="prev">{_verses(s.get("prev") or [], "nb")}</div>'
            f'<p class="main">{_verses(s["main"])}</p>'
            f'<div class="next">{_verses(s.get("next") or [], "nb")}</div></div>'
            f'<div class="ref">{e(s["ref"])}</div><div class="handle">@withgod.app</div>')
    doc = (f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head>"
           f'<body><div class="s">{body}</div>{FIT_JS}</body></html>')
    return doc.replace("FONTS/", FONTS.as_uri() + "/")


def _shoot(html_path: Path, png_path: Path, tries: int = 3) -> None:
    # 헤드리스 창은 가끔 보이는 높이가 창보다 짧게 잡힌다(동시 실행 때). 넉넉한 창으로 찍고 위 1350 만 쓴다.
    # 여러 개를 동시에 띄우면 Chrome 이 가끔 SIGABRT 로 죽는다 — 같은 장을 다시 찍으면 된다.
    for attempt in range(tries):
        with tempfile.TemporaryDirectory() as profile:
            try:
                subprocess.run(
                    [CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                     "--force-device-scale-factor=1", f"--window-size={W},{H + 200}",
                     "--virtual-time-budget=5000", f"--user-data-dir={profile}",
                     "--allow-file-access-from-files", f"--screenshot={png_path}", html_path.as_uri()],
                    check=True, capture_output=True, timeout=180,
                )
                return
            except subprocess.CalledProcessError:
                if attempt == tries - 1:
                    raise


def render_slides(jobs: list[tuple[dict, Path]], workers: int = 3) -> list[Path]:
    """jobs: [(슬라이드, 저장할 .jpg 경로)] → 저장한 경로 목록. Chrome 을 6개씩 띄우면 가끔 SIGABRT 로 죽어 3개씩."""
    from PIL import Image

    work = Path(tempfile.mkdtemp(prefix="ig-daily-"))

    def one(i_job: tuple[int, tuple[dict, Path]]) -> Path:
        i, (slide, jpg) = i_job
        html_path, png_path = work / f"{i}.html", work / f"{i}.png"
        html_path.write_text(slide_html(slide), encoding="utf-8")
        _shoot(html_path, png_path)
        im = Image.open(png_path).convert("RGB").crop((0, 0, W, H))
        bottom = [im.getpixel((x, H - 1)) for x in (5, W // 2, W - 5)]
        if any(px == (255, 255, 255) for px in bottom):
            raise RuntimeError(f"{jpg}: 아래가 비어 있다(창 높이)")
        jpg.parent.mkdir(parents=True, exist_ok=True)
        # 4:4:4(subsampling=0) — 4:2:0 이면 가는 글자 가장자리가 번진다.
        im.save(jpg, "JPEG", quality=JPEG_QUALITY, subsampling=0, optimize=True)
        return jpg

    try:
        with ThreadPoolExecutor(workers) as ex:
            return list(ex.map(one, enumerate(jobs)))
    finally:
        for f in work.iterdir():
            f.unlink()
        work.rmdir()


def grid_preview(images: list[Path], dst: Path, cols: int = 3) -> Path:
    """프로필 그리드처럼(4:5 를 가운데 3:4 로 잘라) 붙인 미리보기."""
    from PIL import Image

    tw, th, gap = 360, 480, 6
    rows = (len(images) + cols - 1) // cols
    grid = Image.new("RGB", (tw * cols + gap * (cols - 1), th * rows + gap * (rows - 1)), (255, 255, 255))
    cw = int(H * 3 / 4)
    x0 = (W - cw) // 2
    for i, path in enumerate(images):
        thumb = Image.open(path).crop((x0, 0, x0 + cw, H)).resize((tw, th), Image.LANCZOS)
        r, c = divmod(i, cols)
        grid.paste(thumb, (c * (tw + gap), r * (th + gap)))
    grid.save(dst)
    return dst
