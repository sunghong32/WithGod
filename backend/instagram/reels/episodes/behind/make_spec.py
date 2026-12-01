"""Mia 3화 「Behind」 spec → spec.json, cover-spec.json (수요일 시리즈 Mia, 형식은 mia.py).
사용: python3 make_spec.py <작업폴더>   (작업폴더에 picks.json·cams.json·art/·app.mp4 — app 은 build_app.py 로)

이야기: 밤 11:48 소파에서 피드를 넘김(약혼·승진·새 집) → 나는 그대로 → 올리지 않고 WithGod 앱에 적음 →
실제 앱 화면(입력 → 시편 71:5 → 71:17 풀이 「You are not behind in God's eyes…」에 멈춤) → 그 말을 듣고 하나님께 말함 →
다음 날 아침 햇살 · 화분 새잎 · 금색 시 31:15 → 보는 사람에게 한 줄.

app.mp4(1080×2410, build_app.py 로 타자를 1.5배) 시각: 0–1.2 홈 · 1.3 입력창 탭(키보드) · 1.4–7.0 타자 · 7.5 보내기 · 7.6 결과 화면 ·
9–14 시편 71:5 가 흘러나와 장절까지 · 51.4 멈출 장면(71:17 카드와 풀이 전체 + 73:28 카드가 다 나온 뒤 — 반쯤 쓰다 만 카드가
보이지 않게, 「You are not behind in God's eyes」 줄이 원본 y 약 1265).
"""
import json
import sys
from pathlib import Path

W = Path(sys.argv[1])
ART = json.loads((W / 'picks.json').read_text())
CAM = json.loads((W / 'cams.json').read_text())
APP = str(W / 'app.mp4')
FPS = 30
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from mia import CSS  # noqa: E402


def at(t, key, dw=0):
    x, y, w = CAM[key]
    return [t, x, y, w + dw]


TOP, BOTTOM = [540, 960, 1080], [540, 1450, 1080]  # 앱 화면 위쪽 / 아래쪽 맞춤(전체 폭)
LINE = [540, 1250, 900]  # 멈춘 장면에서 「You are not behind in God's eyes…」 줄 쪽으로 1.2배


def app(t, pos):
    return [t] + pos


DUR = 57.8
A0 = 19.8  # 앱 시작
S1 = 8.6  # 홈 → 타자 → 보내기 → 결과 화면 첫머리
S2 = 3.4   # 시편 71:5 가 흘러나오는 구간
S3 = 3.5   # 71:17 에 멈춰 다가감
A1 = A0 + S1 + S2 + S3  # 35.3 — 동틀 녘 첫 햇빛(전환점, 61%)
E0 = 44.6  # 아침
shots = [
    {'img': ART['a_couch'], 't0': 0.0, 't1': 4.7, 'cam': [at(0, 'a0'), at(1.3, 'a1'), at(5.2, 'a2')]},
    {'img': ART['b_scroll'], 't0': 4.7, 't1': 13.5, 'fade': 0.5, 'cam': [at(4.7, 'b0'), at(13.9, 'b1')]},
    {'img': ART['c_phone'], 't0': 13.5, 't1': A0, 'fade': 0.8, 'cam': [at(13.5, 'c0'), at(A0 + 0.6, 'c1')]},
    {'video': APP, 'src_fps': FPS, 't0': A0, 't1': A0 + S1, 'fade': 0.6,
     'cam': [app(A0, TOP), app(A0 + 1.0, TOP), app(A0 + 1.5, BOTTOM), app(A0 + 7.3, BOTTOM), app(A0 + 7.8, TOP)]},
    {'video': APP, 'src_fps': FPS, 'start_frame': int(10.6 * FPS), 't0': A0 + S1, 't1': A0 + S1 + S2, 'fade': 0.3,
     'cam': [app(0, TOP)]},
    {'video': APP, 'src_fps': FPS, 'speed': 0, 'start_frame': int(51.4 * FPS), 't0': A0 + S1 + S2, 't1': A1, 'fade': 0.35,
     'cam': [app(A0 + S1 + S2, TOP), app(A1, LINE)]},
    {'img': ART['d_calm'], 't0': A1, 't1': E0, 'fade': 0.9, 'cam': [at(A1, 'd0'), at(E0 + 0.6, 'd1')]},
    {'img': ART['e_morning'], 't0': E0, 't1': DUR, 'fade': 1.2, 'cam': [at(E0, 'e0'), at(DUR, 'e1')]},
]


def m(text, cls='m'):
    return f"<p class='{cls}'>{text}</p>"


def stack(lines, show, cls='m'):
    """여러 줄을 한 줄씩 쌓이게 — 모든 줄을 같은 자리에 두고 show 번째 줄만 보이게 한 층을 따로 찍어 겹친다(앞 줄은 앞 층이 계속 보여 줌)."""
    return ''.join(f"<p class='{cls}' style='visibility:{'visible' if i == show else 'hidden'}'>{x}</p>"
                   for i, x in enumerate(lines))


P = CAM.get('pos', {})
POSTS = ['“She said yes!”', '“We’re engaged!!”', '“Excited to share:<br>new role!”', '“Keys to our<br>first home!”']
HOOK = 'Two engagements.<br>A promotion.<br>A new house.<br>All on my feed tonight.'
texts = [
    {'t0': 0.0, 't1': 4.75, 'fi': 0, 'raw': True, 'html': "<div class='stamp'>11:48 P.M.</div>"},
    {'t0': 0.0, 't1': 4.75, 'fi': 0, 'pos': P.get('a', 'low'), 'html': m(HOOK, 'm hook')},
    # 피드 글은 0.9초 간격으로 한 줄씩 쌓여 넷 다 10.2초까지
    *[{'t0': 4.7 + 0.9 * i, 't1': 10.2, 'fi': 0.4, 'pos': P.get('b', 'top'), 'html': stack(POSTS, i)} for i in range(4)],
    {'t0': 10.3, 't1': 13.4, 'pos': P.get('b', 'top'), 'html': m('And me? Same job.<br>Same rent.<br>Still figuring it out.')},
    {'t0': 13.8, 't1': A0 - 0.1, 'pos': P.get('c', 'top'), 'fo': 0.4,
     'html': m('I didn’t want to post<br>how I felt. So I typed it<br>into the WithGod app.')},
    {'t0': A1 + 0.1, 't1': 39.2, 'fi': 0.8, 'raw': True, 'html': "<div class='stamp'>5:52 A.M.</div>"},
    {'t0': A1 + 0.3, 't1': 39.2, 'pos': P.get('d', 'top'),
     'html': m('“You are not behind<br>in God’s eyes…”<br><span class="dim">I kept hearing it.</span>')},
    {'t0': 39.4, 't1': E0 - 0.1, 'pos': P.get('d', 'top'),
     'html': m('So I told God<br>what I couldn’t post:<br><span class="dim">I’m scared I’m running late.</span>')},
    {'t0': E0 + 0.2, 't1': 49.6, 'fi': 0.8, 'raw': True, 'html': "<div class='stamp'>LATER THAT MORNING</div>"},
    {'t0': E0 + 0.4, 't1': 49.6, 'pos': P.get('e', 'top'),
     'html': "<div class='v'>“My times are in your hand.”</div><div class='r'>Psalm 31:15</div>"},
    {'t0': 49.9, 't1': DUR + 0.4, 'pos': P.get('e', 'top'),
     'html': m('Feeling behind tonight?<br>Tell Him.<br>Your times are in His hand,<br>not on their timeline.', 'm big')},
    {'t0': 50.5, 't1': DUR + 0.4, 'raw': True,
     'html': f"<div class='hd' style='font-family:I;{CAM.get('hd', 'bottom:400px')}'>Mia · every Wednesday · @withgod.app</div>"},
]

spec = {'out': str(W / 'reel-silent.mp4'), 'dur': DUR, 'bg': '#0B0E1A', 'css': CSS, 'lofi': True,
        'snaps': [0.5, 2.3, 6.0, 9.5, 12.0, 16.0, 19.0, 21.0, 24.0, 27.5, 30.0, 32.0, 34.5, 37.0, 41.5, 47.0, 53.0, 57.0],
        'shots': shots, 'texts': texts}
(W / 'spec.json').write_text(json.dumps(spec, ensure_ascii=False, indent=1))
cover = {'out': str(W / 'cover.mp4'), 'dur': 0.2, 'bg': '#0B0E1A', 'css': CSS, 'snaps': [0.0],
         'shots': [{'img': ART['a_couch'], 't0': 0, 't1': 0.2, 'cam': [at(0, 'a0')]}],
         'texts': [{'t0': 0, 't1': 1, 'fi': 0, 'raw': True, 'html': "<div class='stamp'>MIA · BEHIND</div>"},
                   {'t0': 0, 't1': 1, 'fi': 0, 'pos': P.get('a', 'low'), 'html': m(HOOK, 'm big')}]}
(W / 'cover-spec.json').write_text(json.dumps(cover, ensure_ascii=False, indent=1))
print('spec ok')
