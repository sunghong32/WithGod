"""「Silent Night」 릴스 spec(장면·카메라·자막) → spec.json, cover-spec.json. 카메라 [시각, 중심x, 중심y, 폭] 은 원본(1600×1200) 픽셀.
사용: python3 make_spec.py <작업폴더>   (작업폴더에 picks.json·cams.json·art/ — 이 폴더의 것을 복사해 쓴다)

음악(compose.py)이 6/8 점4분음표 = 48 — 한 마디 2.5초, 한 줄(가사 한 행) 5초라 장면 바꿈을 줄·마디 경계(L(n) = 5n)에 둔다.
가사 자막 둘은 그 가사의 선율이 나오는 줄에: 2절 첫 줄 「Silent night, holy night,」 = L(6), 「Son of God, love’s pure light…」 = L(7).
어두운 장면(굶주린 해·밤의 촛불 하나)은 2.4~15초 한 덩어리 12.6초, L(3)=15초에 햇빛으로 밝아지고 끝까지 밝다(REVIEW S4).
금색은 요한복음 1:5 하나뿐(REVIEW T1), 끝 틀은 V(말씀이 마지막 말, REVIEW M6). 찬송 가사는 흰 기울임, 출처는 캡션에.
"""
import json
import sys
from pathlib import Path

W = Path(sys.argv[1])
ART = json.loads((W / 'picks.json').read_text())
CAM = json.loads((W / 'cams.json').read_text())
P = CAM.get('pos', {})


def L(n):
    return 5.0 * n


def at(t, key, dw=0):
    x, y, w = CAM[key]
    return [t, x, y, w + dw]


DUR = 64.5  # 마지막 화음(57.5초~) 6.5초 + 잔향
shots = [
    # 첫 화면: 기타를 치며 노래하는 모어 — 0~1.3초에 1.2배로 밀고 2.4초에 1816년 밀밭으로 컷
    {'img': ART['a_sing'], 't0': 0.0, 't1': 2.4, 'cam': [at(0, 'face0'), at(1.3, 'face1'), at(2.4, 'face1', -10)]},
    {'img': ART['b_hunger'], 't0': 2.4, 't1': L(2), 'fade': 0.25, 'cam': [at(2.4, 'hunger0'), at(L(2) + 0.4, 'hunger1')]},
    {'img': ART['c_write'], 't0': L(2), 't1': L(3), 'fade': 0.6, 'cam': [at(L(2), 'write0'), at(L(3) + 0.4, 'write1')]},
    # 밝아지는 순간(REVIEW S4) — 밤의 촛불에서 눈부신 겨울 햇빛으로, 음악도 기타·플루트가 돌아온다
    {'img': ART['d_ask'], 't0': L(3), 't1': L(5), 'fade': 1.0, 'cam': [at(L(3), 'ask0'), at(L(4), 'ask1'), at(L(5) + 0.4, 'ask2')]},
    {'img': ART['e_church'], 't0': L(5), 't1': L(8), 'fade': 0.8,
     'cam': [at(L(5), 'church0'), at(L(6), 'church1'), at(L(8) + 0.4, 'church2')]},
    {'img': ART['g_snow'], 't0': L(8), 't1': DUR, 'fade': 0.9, 'cam': [at(L(8), 'snow0'), at(L(10), 'snow1'), at(DUR, 'snow2')]},
]


def t(text, cls='t'):
    return f"<p class='{cls}'>{text}</p>" if cls in ('t', 't it') else f"<div class='{cls}'>{text}</div>"


TITLE = ("<div class='b' style='top:230px'><div class='h1'>The story behind<br>“Silent Night”</div>"
         "<div class='sub'>Joseph Mohr &amp; Franz Gruber · Austria, 1818</div></div>")
HOOK = "<div class='hook'>It was first sung<br>by two friends —<br>with one guitar.</div>"
texts = [
    {'t0': 0.0, 't1': 3.2, 'fi': 0, 'raw': True, 'html': TITLE},
    {'t0': 0.0, 't1': 3.2, 'fi': 0, 'pos': P.get('a', 'low'), 'html': HOOK},
    {'t0': 3.15, 't1': 6.6, 'fi': 0.3, 'pos': P.get('b', 'top'),
     'html': t("In 1816, after years of war,<br>the Alps had a year<br>with no summer.")},
    {'t0': 6.55, 't1': L(2) - 0.1, 'fi': 0.3, 'pos': P.get('b', 'top'), 'html': t("Crops failed,<br>and families went hungry.", 'h1')},
    {'t0': L(2) + 0.1, 't1': L(3) - 0.1, 'pos': P.get('c', 'top'),
     'html': t("A young priest, Joseph Mohr,<br>wrote a poem about the night<br>God came as a baby.")},
    {'t0': L(3) + 0.2, 't1': L(4) - 0.05, 'pos': P.get('d', 'top'),
     'html': t("On Christmas Eve 1818,<br>he asked his friend<br>Franz Gruber, a village teacher,")},
    {'t0': L(4), 't1': L(5) - 0.15, 'pos': P.get('d', 'top'),
     'html': t("for a tune for two voices<br>and a guitar.<br>By that evening, it was ready.")},
    {'t0': L(5) + 0.15, 't1': L(6) - 0.1, 'pos': P.get('e', 'top'),
     'html': t("That night, in Oberndorf’s<br>small church, they sang it<br>for the first time.")},
    # 가사 — 2절이 시작되는 바로 그 선율(L(6))과 다음 줄(L(7))
    {'t0': L(6), 't1': L(7) - 0.15, 'pos': P.get('e', 'top'), 'html': t("“Silent night,<br>holy night,", 'h1 it')},
    {'t0': L(7), 't1': L(8) - 0.15, 'pos': P.get('e', 'top'), 'html': t("Son of God,<br>love’s pure light…”", 'h1 it')},
    {'t0': L(8) + 0.2, 't1': L(9) - 0.1, 'pos': P.get('g', 'top'), 'html': t("Today it’s sung in<br>hundreds of languages.", 'h1')},
    {'t0': L(9), 't1': L(10) - 0.15, 'pos': P.get('g', 'top'),
     'html': t("God didn’t wait<br>for better times then.<br>If your year has been dark:")},
    # 끝(틀 V) — 금색 말씀이 마지막 말, 끝까지 머문다
    {'t0': L(10), 't1': DUR + 0.4, 'pos': P.get('g', 'top'),
     'html': "<div class='v'>“The light shines in the darkness, and the darkness hasn’t overcome it.”</div>"
             "<div class='r'>John 1:5</div>"},
    {'t0': L(10) + 1.5, 't1': DUR + 0.4, 'raw': True,
     'html': f"<div class='hd' style='{CAM.get('hd', 'bottom:400px')}'>@withgod.app · find your verse, link in bio</div>"},
]

spec = {'out': str(W / 'reel-silent.mp4'), 'dur': DUR, 'bg': '#14110E',
        'snaps': [0.5, 2.2, 4.5, 8.0, 12.5, 16.0, 22.0, 27.0, 32.0, 37.0, 42.0, 47.0, 52.0, 58.0, 63.5],
        'shots': shots, 'texts': texts}
(W / 'spec.json').write_text(json.dumps(spec, ensure_ascii=False, indent=1))
x, y, w = CAM['cover']
cover = {'out': str(W / 'cover.mp4'), 'dur': 0.2, 'bg': '#14110E', 'snaps': [0.0],
         'shots': [{'img': ART['a_sing'], 't0': 0, 't1': 0.2, 'cam': [[0, x, y, w]]}],
         'texts': [{'t0': 0, 't1': 1, 'fi': 0, 'raw': True, 'html': TITLE},
                   {'t0': 0, 't1': 1, 'fi': 0, 'pos': P.get('a', 'low'), 'html': HOOK}]}
(W / 'cover-spec.json').write_text(json.dumps(cover, ensure_ascii=False, indent=1))
print('spec ok', DUR)
