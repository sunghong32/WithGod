"""Mia 6화 「Dinner for one」 spec → spec.json, cover-spec.json (수요일 시리즈 Mia, 형식은 mia.py).
사용: python3 make_spec.py <작업폴더>   (작업폴더에 picks.json·cams.json·art/·app.mp4 — app 은 build_app.py 로)

이야기: 성탄 전야 혼자 먹는 저녁 → 친구들은 고향, 길 건너 창마다 가족 → WithGod 앱에 적음 →
실제 앱 화면(입력 → 요한복음 16:32 → 풀이 「On a night like Christmas Eve … someone who can sit with you.」에 멈춤) →
성탄 아침 햇빛: 하나님께 외롭다고(d_morning) → 복도의 리베라 할머니(e_hall) → 쿠키 접시 들고 노크(f_knock) →
문이 열림 · 금색 시 68:6(g_door) → 정오 복도에 마주 열린 두 집 문 · 끝 한 줄(A)(h_doors).

app.mp4(1080×2410, build_app.py) 시각: 0–9.6 홈·타자·보내기·찾는 중 · 9.85~ 요 16:32 가 흘러나옴 ·
31.40(프레임 942) 멈출 장면(풀이 전체가 나오고 다음 카드 전 — 「On a night like Christmas」 줄 y≈1560, 「who can sit with you.」 줄 y≈2004).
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
LINE = [540, 1600, 900]  # 멈춘 장면에서 「On a night like Christmas Eve … sit with you.」 쪽으로 1.2배


def app(t, pos):
    return [t] + pos


DUR = 63.2
A0 = 19.8   # 앱 시작
S1 = 10.7   # 홈 → 타자 → 보내기 → 구절이 나오기 시작 (app 0–10.7)
S2 = 3.9    # 요 16:32 와 풀이 첫 줄이 흘러나오는 구간 (app src2~)
S3 = 2.6    # 풀이에 멈춰 다가감
A1 = A0 + S1 + S2 + S3  # 37.0 — 성탄 아침 햇빛(전환점, 59%)
E0, F0, G0 = 42.3, 46.2, 50.0  # 기도 장면 5.3초(검토 3회째 T3 — 3줄을 읽을 시간)
END0 = 54.2  # 끝 한 줄
SRC2 = float(CAM.get('src2', 11.0))
FREEZE = int(round(float(CAM.get('freeze', 31.40)) * FPS))
shots = [
    {'img': ART['a_alone'], 't0': 0.0, 't1': 4.7, 'cam': [at(0, 'a0'), at(1.3, 'a1'), at(5.2, 'a2')]},
    {'img': ART['b_window'], 't0': 4.7, 't1': 13.5, 'fade': 0.5, 'cam': [at(4.7, 'b0'), at(13.9, 'b1')]},
    {'img': ART['c_phone'], 't0': 13.5, 't1': A0, 'fade': 0.8, 'cam': [at(13.5, 'c0'), at(A0 + 0.6, 'c1')]},
    {'video': APP, 'src_fps': FPS, 't0': A0, 't1': A0 + S1, 'fade': 0.6,
     'cam': [app(A0, TOP), app(A0 + 0.6, TOP), app(A0 + 1.1, BOTTOM), app(A0 + 8.0, BOTTOM), app(A0 + 8.6, TOP)]},
    {'video': APP, 'src_fps': FPS, 'start_frame': int(SRC2 * FPS), 't0': A0 + S1, 't1': A0 + S1 + S2, 'fade': 0.3,
     'cam': [app(0, TOP)]},
    {'video': APP, 'src_fps': FPS, 'speed': 0, 'start_frame': FREEZE, 't0': A0 + S1 + S2, 't1': A1, 'fade': 0,  # 겹치면 스크롤 위치가 달라 글씨가 이중으로 보여 바로 컷
     'cam': [app(A0 + S1 + S2, TOP), app(A1, LINE)]},
    {'img': ART['d_morning'], 't0': A1, 't1': E0, 'fade': 0.9, 'cam': [at(A1, 'd0'), at(E0 + 0.5, 'd1')]},
    {'img': ART['e_hall'], 't0': E0, 't1': F0, 'fade': 0.6, 'cam': [at(E0, 'e0'), at(F0 + 0.5, 'e1')]},
    {'img': ART['f_knock'], 't0': F0, 't1': G0, 'fade': 0.6, 'cam': [at(F0, 'f0'), at(G0 + 0.5, 'f1')]},
    {'img': ART['g_door'], 't0': G0, 't1': END0, 'fade': 0.8, 'cam': [at(G0, 'g0'), at(END0 + 0.6, 'g1')]},
    {'img': ART['h_doors'], 't0': END0, 't1': DUR, 'fade': 0.8, 'cam': [at(END0, 'h0'), at(DUR, 'h1')]},
]


def m(text, cls='m'):
    return f"<p class='{cls}'>{text}</p>"


P = CAM.get('pos', {})
# 장면 시각 표시(.stamp)는 넣지 않는다 — 12/7 사용자 지적
HOOK = 'Christmas Eve.<br>Mom’s on a night shift.<br>Dinner for one.'
texts = [
    {'t0': 0.0, 't1': 4.75, 'fi': 0, 'pos': P.get('a', 'low'), 'html': m(HOOK, 'm hook')},
    {'t0': 4.7, 't1': 9.0, 'fi': 0.3, 'pos': P.get('b', 'top'), 'html': m('My friends all flew home<br>for Christmas.')},
    {'t0': 8.95, 't1': 13.4, 'fi': 0.3, 'pos': P.get('b', 'top'), 'html': m('Every window across the street<br>has a family in it.')},
    {'t0': 13.8, 't1': A0 - 0.1, 'pos': P.get('c', 'top'), 'fo': 0.4,
     'html': m('I didn’t want to text anyone<br>and sound sad. So I typed it<br>into the WithGod app.')},
    {'t0': A1 + 0.3, 't1': E0 - 0.1, 'pos': P.get('d', 'top'),
     'html': m('Mom slept after her shift.<br>So I said it out loud:<br>God, I’m lonely. I don’t like it.')},
    {'t0': E0 + 0.1, 't1': F0 - 0.1, 'pos': P.get('e', 'top'),
     'html': m('Then I saw Mrs. Rivera<br>across the hall,<br>coming home alone.')},
    {'t0': F0 + 0.1, 't1': G0 - 0.1, 'pos': P.get('f', 'top'), 'html': m('So I knocked, with a plate<br>of my grandma’s cookies.')},
    {'t0': G0 + 0.5, 't1': END0 - 0.2, 'pos': P.get('g', 'low'),
     'html': "<div class='v'>“God sets the lonely in families.”</div><div class='r'>Psalm 68:6</div>"},
    {'t0': END0 + 0.4, 't1': DUR + 0.4, 'pos': P.get('h', 'low'),
     'html': m('<span class="dim">She made coffee.<br>We talked until noon.</span>')
             + m('Tell God you’re lonely.<br>Then knock on one door.', 'm big')},
    {'t0': END0 + 1.0, 't1': DUR + 0.4, 'raw': True,
     'html': f"<div class='hd' style='font-family:I;{CAM.get('hd', 'bottom:330px')}'>Mia · every Wednesday · @withgod.app</div>"},
]

spec = {'out': str(W / 'reel-silent.mp4'), 'dur': DUR, 'bg': '#0B0E1A', 'css': CSS, 'lofi': True,
        'snaps': [0.5, 2.3, 6.0, 11.0, 16.0, 21.0, 25.0, 29.5, 32.0, 36.0, 39.0, 43.5, 47.5, 52.0, 56.0, 62.5],
        'shots': shots, 'texts': texts}
(W / 'spec.json').write_text(json.dumps(spec, ensure_ascii=False, indent=1))
cover = {'out': str(W / 'cover.mp4'), 'dur': 0.2, 'bg': '#0B0E1A', 'css': CSS, 'snaps': [0.0],
         'shots': [{'img': ART['a_alone'], 't0': 0, 't1': 0.2, 'cam': [at(0, 'a0')]}],
         'texts': [{'t0': 0, 't1': 1, 'fi': 0, 'raw': True, 'html': "<div class='stamp'>MIA · DINNER FOR ONE</div>"},
                   {'t0': 0, 't1': 1, 'fi': 0, 'pos': P.get('a', 'low'), 'html': m(HOOK, 'm big')}]}
(W / 'cover-spec.json').write_text(json.dumps(cover, ensure_ascii=False, indent=1))
print('spec ok')
