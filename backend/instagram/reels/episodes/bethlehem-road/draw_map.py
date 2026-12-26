"""나사렛 → 베들레헴 지도(AI 아님 — 실제 위경도로 직접 그림). 그 시절 생활 편의 핵심인 거리·날수를 보여 준다.

    python3 draw_map.py <작업폴더>      → art/map_end.png(2160×3840, 다 그려진 길 + 베들레헴 별빛) · map.mp4(1080×1920, 30fps, 길이 그려지는 움직임)

투영: 등장방형(경도는 cos 32.2° 로 줄임). 나사렛(32.70N)이 y 650, 베들레헴(31.705N)이 y 1450(1080×1920 기준)에 오게 했다 —
위쪽 250~600 은 자막 카드 자리. 해안선·갈릴리 호수·요단강·사해는 주요 지점의 좌표를 이은 단순한 선이다(축척 감만 주는 그림 지도).
두 길: 산길(사마리아 중앙 산지 — 엔간님·세겜·벧엘·예루살렘) 약 130km = 금색 실선, 요단 골짜기(벧산·여리고) 약 150km = 점선.
누가는 어느 길인지 말하지 않는다(대본 그대로). 하루 점 4개 + 닷새째 베들레헴, 산길 위 약 26km 간격(대본 「15 to 20 miles a day: about four or five days」).
"""
import math
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W0, H0 = 1080, 1920
S = 2                     # 2배로 그린다(정지 그림은 그대로, 영상은 줄여서)
W, H = W0 * S, H0 * S
FONTS = Path(__file__).resolve().parents[3] / 'fonts'
LAT0, Y0 = 32.70, 650     # 나사렛 위도 → y
PXDEG = 800 / (32.70 - 31.705)
LON0 = 35.30
KX = PXDEG * math.cos(math.radians(32.2))


def xy(lat, lon):
    return ((540 + (lon - LON0) * KX) * S, (Y0 + (LAT0 - lat) * PXDEG) * S)


def pts(seq):
    return [xy(a, b) for a, b in seq]


COAST = [(33.62, 35.40), (33.56, 35.37), (33.40, 35.25), (33.27, 35.19), (33.09, 35.10), (32.92, 35.07), (32.84, 35.03),
         (32.82, 34.96), (32.74, 34.95), (32.62, 34.92), (32.50, 34.89), (32.32, 34.85), (32.16, 34.80), (32.05, 34.75),
         (31.90, 34.68), (31.80, 34.63), (31.67, 34.55), (31.52, 34.44), (31.40, 34.36), (31.25, 34.25), (31.0, 34.1)]
GALILEE = [(32.88, 35.59), (32.86, 35.64), (32.80, 35.65), (32.75, 35.645), (32.71, 35.62), (32.70, 35.58), (32.73, 35.55),
           (32.80, 35.52), (32.85, 35.54)]
JORDAN = [(32.70, 35.575), (32.62, 35.57), (32.55, 35.56), (32.47, 35.565), (32.38, 35.55), (32.28, 35.555), (32.18, 35.54),
          (32.08, 35.53), (31.98, 35.51), (31.90, 35.53), (31.82, 35.54), (31.77, 35.555)]
DEAD = [(31.77, 35.53), (31.75, 35.58), (31.65, 35.575), (31.55, 35.56), (31.45, 35.575), (31.35, 35.58), (31.0, 35.58),
        (31.0, 35.40), (31.30, 35.395), (31.45, 35.40), (31.55, 35.42), (31.65, 35.45), (31.72, 35.48)]
CITY = {'Nazareth': (32.699, 35.303), 'Jerusalem': (31.778, 35.235), 'Bethlehem': (31.705, 35.202), 'Jericho': (31.857, 35.444)}
HILL = [(32.699, 35.303), (32.62, 35.30), (32.461, 35.300), (32.35, 35.24), (32.213, 35.281), (32.07, 35.25), (31.929, 35.222),
        (31.85, 35.23), (31.778, 35.235), (31.74, 35.215), (31.705, 35.202)]
VALLEY = [(32.699, 35.303), (32.64, 35.37), (32.56, 35.45), (32.497, 35.497), (32.35, 35.53), (32.20, 35.52), (32.05, 35.50),
          (31.95, 35.47), (31.857, 35.444), (31.82, 35.36), (31.79, 35.29), (31.778, 35.235), (31.74, 35.215), (31.705, 35.202)]

INK, LAND, HIGH, VAL, SEA = (74, 52, 36), (238, 225, 196), (222, 203, 166), (226, 222, 186), (168, 196, 200)
GOLD, DASH = (196, 120, 30), (122, 104, 84)


def font(size, italic=False, weight=500):
    """글꼴 — 지명·거리표는 Inter(굵게 읽히게), 물 이름·지방 이름은 Fraunces."""
    if not italic and weight >= 600:
        return ImageFont.truetype(str(FONTS / ('inter_bold.ttf' if weight >= 700 else 'inter_semibold.ttf')), size * S)
    return ImageFont.truetype(str(FONTS / ('Fraunces-Italic-Variable.ttf' if italic else 'Fraunces-Variable.ttf')), size * S)


def base():
    im = Image.new('RGB', (W, H), LAND)
    d = ImageDraw.Draw(im)
    # 산지(중앙 산줄기)와 골짜기를 옅게 — 흐린 띠
    hl = Image.new('L', (W, H), 0)
    hd = ImageDraw.Draw(hl)
    for a, b, r in ((32.85, 35.35, 60), (32.75, 35.20, 55), (32.45, 35.22, 60), (32.25, 35.25, 70), (32.05, 35.22, 70),
                    (31.85, 35.18, 75), (31.65, 35.12, 80), (31.45, 35.08, 85), (31.25, 35.05, 90)):
        x, y = xy(a, b)
        hd.ellipse([x - r * S * 1.6, y - r * S * 1.9, x + r * S * 1.6, y + r * S * 1.9], fill=150)
    hl = hl.filter(ImageFilter.GaussianBlur(70 * S))
    im = Image.composite(Image.new('RGB', (W, H), HIGH), im, hl)
    d = ImageDraw.Draw(im)
    vl = Image.new('L', (W, H), 0)
    ImageDraw.Draw(vl).line(pts(JORDAN), fill=180, width=60 * S)
    vl = vl.filter(ImageFilter.GaussianBlur(30 * S))
    im = Image.composite(Image.new('RGB', (W, H), VAL), im, vl)
    d = ImageDraw.Draw(im)
    sea = pts(COAST) + [(-50, H + 50), (-50, -50)]
    d.polygon(sea, fill=SEA)
    d.line(pts(COAST), fill=(120, 150, 156), width=3 * S, joint='curve')
    for poly in (GALILEE, DEAD):
        d.polygon(pts(poly), fill=SEA, outline=(120, 150, 156))
    d.line(pts(JORDAN), fill=(120, 158, 168), width=5 * S, joint='curve')
    # 종이 결
    noise = Image.effect_noise((W // 4, H // 4), 18).resize((W, H)).filter(ImageFilter.GaussianBlur(2))
    im = Image.blend(im, Image.merge('RGB', [noise] * 3), 0.06)
    d = ImageDraw.Draw(im)
    lab = lambda a, b, s, txt, f, fill=(120, 98, 74), anchor='mm': d.text(xy(a, b), txt, font=f, fill=fill, anchor=anchor)
    rf = font(30, weight=500)
    for a, b, t in ((32.93, 35.33, 'G A L I L E E'), (32.47, 35.02, 'S A M A R I A'), (31.47, 35.02, 'J U D E A')):
        lab(a, b, 0, t, rf, (132, 108, 80))
    it = font(28, italic=True)
    lab(32.30, 34.68, 0, 'Mediter-\nranean\nSea', it, (78, 110, 118))
    lab(32.95, 35.70, 0, 'Sea of\nGalilee', it, (78, 110, 118))
    lab(32.20, 35.67, 0, 'Jordan\nRiver', it, (78, 110, 118))
    lab(31.42, 35.70, 0, 'Dead\nSea', it, (78, 110, 118))
    return im


def cities(d, star=0.0):
    f, fs = font(40, weight=700), font(28, weight=600)
    for name, (a, b) in CITY.items():
        x, y = xy(a, b)
        big = name in ('Nazareth', 'Bethlehem')
        r = (13 if big else 8) * S
        d.ellipse([x - r, y - r, x + r, y + r], fill=INK if name != 'Bethlehem' else GOLD, outline=(255, 248, 236), width=3 * S)
        if name == 'Nazareth':
            d.text((x - 24 * S, y), name, font=f, fill=INK, anchor='rm')
        elif name == 'Bethlehem':
            d.text((x - 26 * S, y + 6 * S), name, font=f, fill=INK, anchor='rm')
        elif name == 'Jerusalem':
            d.text((x - 18 * S, y - 4 * S), name, font=fs, fill=INK, anchor='rm')
        else:
            d.text((x + 16 * S, y - 22 * S), name, font=fs, fill=INK, anchor='lm')


def glow(im, a, b, p):
    """베들레헴 별빛 — p(0~1)만큼 번진다."""
    if p <= 0:
        return im
    x, y = xy(a, b)
    lay = Image.new('L', (W, H), 0)
    r = (40 + 90 * p) * S
    ImageDraw.Draw(lay).ellipse([x - r, y - r, x + r, y + r], fill=int(200 * p))
    lay = lay.filter(ImageFilter.GaussianBlur(30 * S))
    im = Image.composite(Image.new('RGB', (W, H), (255, 214, 120)), im, lay)
    d = ImageDraw.Draw(im)
    k = 22 * S * (0.6 + 0.4 * p)
    star = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = k if i % 2 == 0 else k * 0.42
        star.append((x + 44 * S + rr * math.cos(ang), y + 4 * S + rr * math.sin(ang)))
    d.polygon(star, fill=(255, 236, 170), outline=GOLD)
    return im


def length(p):
    return sum(math.dist(p[i], p[i + 1]) for i in range(len(p) - 1))


def part(p, f):
    """선을 처음부터 f(0~1)만큼."""
    if f >= 1:
        return p
    goal, out = length(p) * f, [p[0]]
    for i in range(len(p) - 1):
        seg = math.dist(p[i], p[i + 1])
        if goal <= seg:
            t = goal / seg if seg else 0
            out.append((p[i][0] + (p[i + 1][0] - p[i][0]) * t, p[i][1] + (p[i + 1][1] - p[i][1]) * t))
            return out
        goal -= seg
        out.append(p[i + 1])
    return out


def smooth(p, n=8):
    """꺾인 선을 부드럽게(Catmull-Rom)."""
    out = []
    q = [p[0]] + p + [p[-1]]
    for i in range(1, len(q) - 2):
        p0, p1, p2, p3 = q[i - 1], q[i], q[i + 1], q[i + 2]
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in (0, 1)))
    out.append(p[-1])
    return out


HP, VP = smooth(pts(HILL)), smooth(pts(VALLEY))


def dashed(d, p, fill, width, on=22, off=16):
    acc, draw = 0.0, True
    for i in range(len(p) - 1):
        a, b = p[i], p[i + 1]
        seg = math.dist(a, b)
        pos = 0.0
        while pos < seg:
            step = min((on if draw else off) * S - acc, seg - pos)
            t0, t1 = pos / seg, (pos + step) / seg
            if draw:
                d.line([(a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0),
                        (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)], fill=fill, width=width)
            pos += step
            acc += step
            if acc >= (on if draw else off) * S - 1e-6:
                acc, draw = 0.0, not draw


def tag(d, at, text, fill):
    f = font(30, weight=600)
    x, y = at
    box = d.multiline_textbbox((x, y), text, font=f, anchor='mm', align='center')
    pad = 16 * S
    d.rounded_rectangle([box[0] - pad, box[1] - pad * 0.7, box[2] + pad, box[3] + pad * 0.7], radius=14 * S,
                        fill=(255, 250, 238), outline=fill, width=3 * S)
    d.multiline_text((x, y), text, font=f, fill=INK, anchor='mm', align='center', spacing=8 * S)


def day_points():
    total = length(HP)
    km = 130 / 5
    return [part(HP, i / 5)[-1] for i in range(1, 5)]   # 하루 끝 4번 + 닷새째 베들레헴


def frame(bg, t, final=False):
    """t: 지도 장면 안 시각(초). final=True 면 끝 화면(별빛, 거리표·하루 점 없음)."""
    im = bg.copy()
    d = ImageDraw.Draw(im)
    f = 1.0 if final else max(0.0, min(1.0, (t - 0.3) / 3.0))
    f = f * f * (3 - 2 * f)
    if f > 0:
        dashed(d, part(VP, f), DASH, 7 * S)
        d.line(part(HP, f), fill=GOLD, width=10 * S, joint='curve')
    cities(d)
    if not final and t >= 2.6:
        tag(d, xy(32.10, 34.98), 'hill road\n≈ 80 mi · 130 km', GOLD)
        tag(d, xy(31.98, 35.72), 'Jordan valley\n≈ 95 mi · 150 km', DASH)
    if not final and t >= 5.5:
        fd = font(24, weight=700)
        for i, (x, y) in enumerate(day_points()):
            if t >= 5.5 + i * 0.45:
                r = 19 * S
                d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 250, 238), outline=GOLD, width=4 * S)
                d.text((x, y), str(i + 1), font=fd, fill=INK, anchor='mm')
    if not final and t >= 7.4:   # 닷새째 — 베들레헴
        im = glow(im, *CITY['Bethlehem'], 0.6)
    if final:
        im = glow(im, *CITY['Bethlehem'], 1.0)
    return im


def main():
    wd = Path(sys.argv[1])
    (wd / 'art').mkdir(parents=True, exist_ok=True)
    bg = base()
    frame(bg, 0, final=True).save(wd / 'art' / 'map_end.png')
    frame(bg, 9.0).resize((W0, H0), Image.LANCZOS).save(wd / 'map_check.jpg', quality=88)
    if '--still' in sys.argv:
        return
    dur, fps = 9.8, 30
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W0}x{H0}',
                           '-r', str(fps), '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '16',
                           str(wd / 'map.mp4')], stdin=subprocess.PIPE)
    last = None
    for i in range(int(dur * fps)):
        t = i / fps
        key = (round(t, 3) if t < 3.4 else ('tags', t >= 2.6, sum(t >= 5.5 + k * 0.45 for k in range(4)), t >= 7.4))
        if key != (last[0] if last else None):
            last = (key, frame(bg, t).resize((W0, H0), Image.LANCZOS).tobytes())
        ff.stdin.write(last[1])
    ff.stdin.close()
    ff.wait()
    print('map ok')


main()
