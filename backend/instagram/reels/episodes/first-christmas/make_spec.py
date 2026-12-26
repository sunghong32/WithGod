"""Mia 5화 「Her recipe」 spec → spec.json, cover-spec.json (수요일 시리즈 Mia, 형식은 mia.py).
사용: python3 make_spec.py <작업폴더>   (작업폴더에 picks.json·cams.json·art/·app.mp4 — app 은 build_app.py 로)

이야기: 밤 부엌에서 할머니 손글씨 레시피 카드 → 반쯤 꾸민 트리 옆, 엄마는 「평소처럼」, 나는 「괜찮아요」만 → WithGod 앱에 적음 →
실제 앱 화면(입력 → 고린도전서 13:13 → 풀이 「Your grief … near to you in your tears.」에 멈춤) →
아침 햇빛: 하나님께 사실대로(d_pray) → 엄마에게 전화(d_call) → 쿠키·카드 · 금색 시 34:18 → 식탁에서 함께 웃는 Mia 와 엄마, 끝 한 줄(R).

app.mp4(1080×2410, build_app.py) 시각: 0–1.3 홈·키보드 · 1.3–8.83 타자 · 8.83–10.68 보내기·결과 화면 · 11.1~ 고전 13:13 이 흘러나옴 ·
26.74(프레임 802) 멈출 장면(풀이 전체가 나오고 다음 카드 전 — 「Your grief over your grandmother」 줄 y≈1450, 「in your tears.」 줄 y≈1785).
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
LINE = [540, 1560, 900]  # 멈춘 장면에서 「Your grief … in your tears.」 쪽으로 1.2배


def app(t, pos):
    return [t] + pos


DUR = 63.2
A0 = 19.8   # 앱 시작
S1 = 10.7   # 홈 → 타자 → 보내기 → 결과 화면 (app 0–10.7)
S2 = 3.9    # 고전 13:13 이 흘러나오는 구간 (app 11.0–14.9 — render.py 로 읽으면 늦게 나올 수 있어 렌더 결과를 보고 맞춤)
S3 = 3.0    # 풀이에 멈춰 다가감
A1 = A0 + S1 + S2 + S3  # 37.4 — 아침 햇빛(전환점, 59%)
D2, E0, F0 = 41.5, 45.6, 54.2
SRC2 = float(CAM.get('src2', 11.0))
FREEZE = int(float(CAM.get('freeze', 26.74)) * FPS)
shots = [
    {'img': ART['a_recipe'], 't0': 0.0, 't1': 4.7, 'cam': [at(0, 'a0'), at(1.3, 'a1'), at(5.2, 'a2')]},
    {'img': ART['b_tree'], 't0': 4.7, 't1': 13.5, 'fade': 0.5, 'cam': [at(4.7, 'b0'), at(13.9, 'b1')]},
    {'img': ART['c_phone'], 't0': 13.5, 't1': A0, 'fade': 0.8, 'cam': [at(13.5, 'c0'), at(A0 + 0.6, 'c1')]},
    {'video': APP, 'src_fps': FPS, 't0': A0, 't1': A0 + S1, 'fade': 0.6,
     'cam': [app(A0, TOP), app(A0 + 0.6, TOP), app(A0 + 1.1, BOTTOM), app(A0 + 9.0, BOTTOM), app(A0 + 9.6, TOP)]},
    {'video': APP, 'src_fps': FPS, 'start_frame': int(SRC2 * FPS), 't0': A0 + S1, 't1': A0 + S1 + S2, 'fade': 0.3,
     'cam': [app(0, TOP)]},
    {'video': APP, 'src_fps': FPS, 'speed': 0, 'start_frame': FREEZE, 't0': A0 + S1 + S2, 't1': A1, 'fade': 0.35,
     'cam': [app(A0 + S1 + S2, TOP), app(A1, LINE)]},
    {'img': ART['d_pray'], 't0': A1, 't1': D2, 'fade': 0.9, 'cam': [at(A1, 'd0'), at(D2 + 0.5, 'd1')]},
    {'img': ART['d_call'], 't0': D2, 't1': E0, 'fade': 0.6, 'cam': [at(D2, 'g0'), at(E0 + 0.5, 'g1')]},
    {'img': ART['e_cookies'], 't0': E0, 't1': F0, 'fade': 0.8, 'cam': [at(E0, 'e0'), at(F0 + 0.5, 'e1')]},
    {'img': ART['f_table'], 't0': F0, 't1': DUR, 'fade': 1.0, 'cam': [at(F0, 'f0'), at(DUR, 'f1')]},
]


def m(text, cls='m'):
    return f"<p class='{cls}'>{text}</p>"


P = CAM.get('pos', {})
# 장면 시각 표시(.stamp)는 넣지 않는다 — 12/7 사용자 지적
HOOK = 'I found Grandma’s cookie recipe.<br>In her handwriting.<br>She died in April.'
texts = [
    {'t0': 0.0, 't1': 4.75, 'fi': 0, 'pos': P.get('a', 'low'), 'html': m(HOOK, 'm hook')},
    {'t0': 4.7, 't1': 9.0, 'fi': 0.3, 'pos': P.get('b', 'top'), 'html': m('Mom says we’ll do Christmas<br>like always this year.')},
    {'t0': 8.95, 't1': 13.4, 'fi': 0.3, 'pos': P.get('b', 'top'), 'html': m('Nothing feels like always.<br>I keep saying “I’m fine.”')},
    {'t0': 13.8, 't1': A0 - 0.1, 'pos': P.get('c', 'top'), 'fo': 0.4,
     'html': m('I couldn’t tell Mom<br>I’m not okay. So I typed it<br>into the WithGod app.')},
    {'t0': A1 + 0.3, 't1': D2 - 0.1, 'pos': P.get('d', 'top'),
     'html': m('So in the morning,<br>I told God the truth:<br><span class="dim">I’m not fine. I miss her.</span>')},
    {'t0': D2 + 0.1, 't1': E0 - 0.1, 'pos': P.get('g', 'top'), 'html': m('Then I called Mom<br>and told her the truth, too.')},
    {'t0': E0 + 0.2, 't1': 49.6, 'pos': P.get('e', 'top'),
     'html': m('Mom came over. We baked<br>Grandma’s cookies together.<br>We cried. We laughed.')},
    {'t0': 49.7, 't1': F0 - 0.2, 'pos': P.get('e', 'top'),
     'html': "<div class='v'>“The LORD is near to those who have a broken heart, and saves those who have a crushed spirit.”</div>"
             "<div class='r'>Psalm 34:18</div>"},
    {'t0': F0 + 0.4, 't1': DUR + 0.4, 'pos': P.get('f', 'low'),
     'html': m('<span class="dim">Her recipe is on our table again.</span>')
             + m('If someone’s missing<br>from yours, God isn’t.', 'm big')},
    {'t0': F0 + 1.0, 't1': DUR + 0.4, 'raw': True,
     'html': f"<div class='hd' style='font-family:I;{CAM.get('hd', 'bottom:400px')}'>Mia · every Wednesday · @withgod.app</div>"},
]

spec = {'out': str(W / 'reel-silent.mp4'), 'dur': DUR, 'bg': '#0B0E1A', 'css': CSS, 'lofi': True,
        'snaps': [0.5, 2.3, 6.0, 11.0, 16.0, 21.0, 25.0, 29.5, 32.0, 36.0, 39.0, 43.5, 47.5, 52.0, 56.0, 62.5],
        'shots': shots, 'texts': texts}
(W / 'spec.json').write_text(json.dumps(spec, ensure_ascii=False, indent=1))
cover = {'out': str(W / 'cover.mp4'), 'dur': 0.2, 'bg': '#0B0E1A', 'css': CSS, 'snaps': [0.0],
         'shots': [{'img': ART['a_recipe'], 't0': 0, 't1': 0.2, 'cam': [at(0, 'a0')]}],
         'texts': [{'t0': 0, 't1': 1, 'fi': 0, 'raw': True, 'html': "<div class='stamp'>MIA · HER RECIPE</div>"},
                   {'t0': 0, 't1': 1, 'fi': 0, 'pos': P.get('a', 'low'), 'html': m(HOOK, 'm big')}]}
(W / 'cover-spec.json').write_text(json.dumps(cover, ensure_ascii=False, indent=1))
print('spec ok')
