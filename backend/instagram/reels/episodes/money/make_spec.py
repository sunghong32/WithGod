"""Mia 4화 「$38」 spec → spec.json, cover-spec.json (수요일 시리즈 Mia, 형식은 mia.py).
사용: python3 make_spec.py <작업폴더>   (작업폴더에 picks.json·cams.json·art/·app.mp4 — app 은 build_app.py 로)

이야기: 밤 9:14 마트에서 카드 거절 → 식탁의 청구서, 같은 계산을 되풀이 → 누구에게도 못 하고 WithGod 앱에 적음 →
실제 앱 화면(입력 → 이사야 33:6 → 풀이 「does not promise that your numbers will suddenly balance … next faithful step」에 멈춤) →
아침 햇빛: 통장은 그대로, 오늘 것만 적음 → 쪽지(집주인 전화·출근·파스타) · 금색 마 6:34 → 계단에 앉아 집주인과 통화하는 Mia, 끝 한 줄.

app.mp4(1080×2410, build_app.py) 시각: 0–0.6 홈 · 0.7–9.5 타자(키보드) · 9.7 보내기 · 10.2 결과 화면(찾는 중) · 15.0~ 이사야 33:6 이 흘러나옴 ·
47.73 멈출 장면(풀이 전체가 나오고 다음 카드 전 — 「This verse does not promise」 줄 y≈1630, 「next faithful step」 줄 y≈1960).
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
LINE = [540, 1640, 900]  # 멈춘 장면에서 「does not promise … next faithful step」 쪽으로 1.2배


def app(t, pos):
    return [t] + pos


DUR = 62.5
A0 = 19.8   # 앱 시작
S1 = 10.4   # 홈 → 타자 → 보내기 (app 0–10.4, 보내기 뒤 홈이 잠깐 비치는 데서 자름)
S2 = 3.6    # 이사야 33:6 이 흘러나오는 구간 (app 15.6–19.2 — 찾는 중은 건너뜀. render.py 로 읽으면 ffprobe 보다 약 1.1초 늦게 나와 렌더 결과를 보고 맞춤)
S3 = 3.0    # 풀이에 멈춰 다가감
A1 = A0 + S1 + S2 + S3  # 36.8 — 아침 햇빛(전환점, 59%)
E0, F0 = 45.3, 54.0
shots = [
    {'img': ART['a_store'], 't0': 0.0, 't1': 4.7, 'cam': [at(0, 'a0'), at(1.3, 'a1'), at(5.2, 'a2')]},
    {'img': ART['b_table'], 't0': 4.7, 't1': 13.5, 'fade': 0.5, 'cam': [at(4.7, 'b0'), at(13.9, 'b1')]},
    {'img': ART['c_phone'], 't0': 13.5, 't1': A0, 'fade': 0.8, 'cam': [at(13.5, 'c0'), at(A0 + 0.6, 'c1')]},
    {'video': APP, 'src_fps': FPS, 't0': A0, 't1': A0 + S1, 'fade': 0.6,
     'cam': [app(A0, TOP), app(A0 + 0.6, TOP), app(A0 + 1.1, BOTTOM), app(A0 + 10.4, BOTTOM)]},
    {'video': APP, 'src_fps': FPS, 'start_frame': int(15.6 * FPS), 't0': A0 + S1, 't1': A0 + S1 + S2, 'fade': 0.3,
     'cam': [app(0, TOP)]},
    {'video': APP, 'src_fps': FPS, 'speed': 0, 'start_frame': 1432, 't0': A0 + S1 + S2, 't1': A1, 'fade': 0.35,
     'cam': [app(A0 + S1 + S2, TOP), app(A1, LINE)]},
    {'img': ART['d_morning'], 't0': A1, 't1': E0, 'fade': 0.9, 'cam': [at(A1, 'd0'), at(E0 + 0.6, 'd1')]},
    {'img': ART['e_list'], 't0': E0, 't1': F0, 'fade': 0.8, 'cam': [at(E0, 'e0'), at(F0 + 0.5, 'e1')]},
    {'img': ART['f_call'], 't0': F0, 't1': DUR, 'fade': 1.0, 'cam': [at(F0, 'f0'), at(DUR, 'f1')]},
]


def m(text, cls='m'):
    return f"<p class='{cls}'>{text}</p>"


P = CAM.get('pos', {})
HOOK = 'My card got declined.<br>$38 of groceries.<br>Five people behind me.'
texts = [
    {'t0': 0.0, 't1': 4.75, 'fi': 0, 'raw': True, 'html': "<div class='stamp'>9:14 P.M.</div>"},
    {'t0': 0.0, 't1': 4.75, 'fi': 0, 'pos': P.get('a', 'low'), 'html': m(HOOK, 'm hook')},
    {'t0': 4.7, 't1': 9.0, 'fi': 0.3, 'pos': P.get('b', 'top'), 'html': m('Christmas is in two weeks.<br>Rent is due on the 1st.<br>Then the car.')},
    {'t0': 8.95, 't1': 13.4, 'fi': 0.3, 'pos': P.get('b', 'top'), 'html': m('I did the math again.<br>And again.<br>Same answer.')},
    {'t0': 13.8, 't1': A0 - 0.1, 'pos': P.get('c', 'top'), 'fo': 0.4,
     'html': m('I couldn’t say it to anyone.<br>So I typed it<br>into the WithGod app.')},
    {'t0': A1 + 0.1, 't1': E0 - 0.1, 'fi': 0.8, 'raw': True, 'html': "<div class='stamp' style='text-shadow:0 1px 16px rgba(0,0,0,.9),0 0 4px rgba(0,0,0,.6)'>7:40 A.M.</div>"},
    {'t0': A1 + 0.3, 't1': 40.8, 'pos': P.get('d', 'top'), 'html': m('Nothing in my bank account<br>changed overnight.')},
    {'t0': 40.9, 't1': E0 - 0.1, 'pos': P.get('d', 'top'),
     'html': m('But I stopped doing<br>tomorrow’s math.<br><span class="dim">I wrote down just today.</span>')},
    {'t0': E0 + 0.2, 't1': 49.1, 'pos': P.get('e', 'top'), 'html': m('Call the landlord.<br>Go to work.<br>Pasta for dinner.')},
    {'t0': 49.3, 't1': F0 - 0.2, 'pos': P.get('e', 'top'),
     'html': "<div class='v'>“Therefore don’t be anxious for tomorrow, for tomorrow will be anxious for itself.”</div>"
             "<div class='r'>Matthew 6:34</div>"},
    {'t0': F0 + 0.2, 't1': DUR + 0.4, 'fi': 0.8, 'raw': True, 'html': "<div class='stamp'>10:05 A.M.</div>"},
    {'t0': F0 + 0.4, 't1': DUR + 0.4, 'pos': P.get('f', 'low'),
     'html': m('Give God tomorrow’s math.<br>Write down just today.', 'm big')},
    {'t0': F0 + 1.0, 't1': DUR + 0.4, 'raw': True,
     'html': f"<div class='hd' style='font-family:I;{CAM.get('hd', 'bottom:400px')}'>Mia · every Wednesday · @withgod.app</div>"},
]

spec = {'out': str(W / 'reel-silent.mp4'), 'dur': DUR, 'bg': '#0B0E1A', 'css': CSS, 'lofi': True,
        'snaps': [0.5, 2.3, 6.0, 11.0, 16.0, 21.0, 25.0, 30.0, 32.5, 35.5, 38.5, 43.0, 47.0, 51.5, 56.0, 61.5],
        'shots': shots, 'texts': texts}
(W / 'spec.json').write_text(json.dumps(spec, ensure_ascii=False, indent=1))
cover = {'out': str(W / 'cover.mp4'), 'dur': 0.2, 'bg': '#0B0E1A', 'css': CSS, 'snaps': [0.0],
         'shots': [{'img': ART['a_store'], 't0': 0, 't1': 0.2, 'cam': [at(0, 'a0')]}],
         'texts': [{'t0': 0, 't1': 1, 'fi': 0, 'raw': True, 'html': "<div class='stamp'>MIA · $38</div>"},
                   {'t0': 0, 't1': 1, 'fi': 0, 'pos': P.get('a', 'low'), 'html': m(HOOK, 'm big')}]}
(W / 'cover-spec.json').write_text(json.dumps(cover, ensure_ascii=False, indent=1))
print('spec ok')
