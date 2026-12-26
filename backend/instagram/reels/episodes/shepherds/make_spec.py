"""목자들 릴스 spec(장면·카메라·자막) → spec.json, cover-spec.json. 카메라 [시각, 중심x, 중심y, 폭] 은 원본 픽셀
(AI 그림 1600×1200, 성화 art/honthorst.jpg 2400×1739 — 오른쪽 아래 문장(紋章)을 잘라 낸 사본).
사용: python3 make_spec.py <작업폴더>   (작업폴더에 picks.json·cams.json·art/ — 이 폴더의 것을 복사해 쓴다)

그림 컷은 compose.py 의 마디 머리(2.88초 간격)에 맞춘다 — 들판 2.88 · 천사 11.52 · 하늘 군대 28.8("…in excelsis Deo") · 성화 37.44 · 돌아감 43.2.
금색은 누가복음 2:10 하나뿐(REVIEW T1), 천사의 말(2:10–12)·하늘 군대의 찬양(2:14)은 흰 자막에 장절 없이.
"""
import json
import sys
from pathlib import Path

W = Path(sys.argv[1])
ART = json.loads((W / 'picks.json').read_text())
CAM = json.loads((W / 'cams.json').read_text())
P = CAM.get('pos', {})
B = 2.88                     # 한 마디(초)


def at(t, key):
    x, y, w = CAM[key]
    return [t, x, y, w]


DUR = 61.5
shots = [
    # 첫 화면: 밤, 금빛에 놀라 올려다보는 얼굴 — 0~1.3초에 1.2배로 밀고 들어가 2.88초에 들판으로 컷
    {'img': ART['a_face'], 't0': 0.0, 't1': B, 'cam': [at(0, 'face0'), at(1.3, 'face1'), at(B, 'face1')]},
    {'img': ART['b_field'], 't0': B, 't1': 4 * B, 'fade': 0.3, 'cam': [at(B, 'field0'), at(4 * B + 0.2, 'field1')]},
    # 밝아지는 순간 — 천사·주의 영광(5마디 머리)
    {'img': ART['c_angel'], 't0': 4 * B, 't1': 10 * B, 'fade': 0.5,
     'cam': [at(4 * B, 'angel0'), at(6 * B, 'angel1'), at(10 * B + 0.2, 'angel2')]},
    {'img': ART['d_host'], 't0': 10 * B, 't1': 13 * B, 'fade': 0.6, 'cam': [at(10 * B, 'host0'), at(13 * B + 0.2, 'host1')]},
    {'img': 'art/honthorst.jpg', 't0': 13 * B, 't1': 15 * B, 'fade': 0.6, 'cam': [at(13 * B, 'hon0'), at(15 * B + 0.2, 'hon1')]},
    {'img': ART['g_return'], 't0': 15 * B, 't1': DUR, 'fade': 0.6,
     'cam': [at(15 * B, 'ret0'), at(18 * B, 'ret1'), at(DUR, 'ret2')]},
]


def t(text, cls='t'):
    return f"<p class='{cls}'>{text}</p>" if cls == 't' else f"<div class='{cls}'>{text}</div>"


# 0초에 무슨 이야기인지 제목(REVIEW H3), 훅과 같이 첫 마디
TITLE = ("<div class='b' style='top:230px'><div class='h1'>The story of the shepherds</div>"
         "<div class='sub'>Luke 2:8–20</div></div>")
HOOK = "<div class='hook'>An angel announced Jesus’ birth<br>to one group:<br>night-shift shepherds.</div>"
texts = [
    {'t0': 0.0, 't1': B, 'fi': 0, 'raw': True, 'html': TITLE},
    {'t0': 0.0, 't1': B, 'fi': 0, 'pos': P.get('a', 'low'), 'html': HOOK},
    {'t0': B - 0.05, 't1': 7.1, 'fi': 0.3, 'pos': P.get('b', 'low'),
     'html': t("Near Bethlehem,<br>shepherds were staying<br>out in the fields,")},
    {'t0': 7.15, 't1': 11.4, 'fi': 0.3, 'pos': P.get('b', 'low'),
     'html': t("keeping watch over their flock<br>through the night.")},
    {'t0': 11.6, 't1': 14.2, 'pos': P.get('c', 'low'), 'html': t("Suddenly an angel of the Lord<br>stood by them,")},
    {'t0': 14.25, 't1': 18.0, 'fi': 0.3, 'pos': P.get('c', 'low'),
     'html': t("and the glory of the Lord<br>shone around them.<br>They were terrified.")},
    {'t0': 18.1, 't1': 21.9, 'fi': 0.3, 'pos': P.get('c', 'low'),
     'html': t("“Don’t be afraid, for behold,<br>I bring you good news<br>of great joy…")},
    {'t0': 22.0, 't1': 25.3, 'fi': 0.3, 'pos': P.get('c', 'low'),
     'html': t("…there is born to you today…<br>a Savior…")},
    {'t0': 25.4, 't1': 28.7, 'fi': 0.3, 'pos': P.get('c', 'low'),
     'html': t("…you will find a baby…<br>lying in a feeding trough.”")},
    {'t0': 28.9, 't1': 31.9, 'pos': P.get('d', 'low'),
     'html': t("Suddenly, a multitude of angels<br>appeared, praising God:")},
    {'t0': 32.0, 't1': 37.3, 'fi': 0.3, 'pos': P.get('d', 'low'),
     'html': t("“Glory to God in the highest,<br>on earth peace,<br>good will toward men.”")},
    {'t0': 37.5, 't1': 40.3, 'pos': P.get('h', 'low'), 'html': t("In Bethlehem,<br>they found the baby")},
    {'t0': 40.4, 't1': 43.1, 'fi': 0.3, 'pos': P.get('h', 'low'),
     'html': t("lying in a feeding trough,<br>just as they’d been told.")},
    {'t0': 43.3, 't1': 48.8, 'pos': P.get('g', 'low'),
     'html': t("They told everyone what they’d heard,<br>then went back to their sheep,<br>praising God.")},
    {'t0': 49.0, 't1': 53.4, 'fi': 0.4, 'pos': P.get('g', 'low'),
     'html': "<div class='v'>“…good news of great joy<br>which will be to all the people.”</div>"
             "<div class='r'>Luke 2:10</div>"},
    {'t0': 53.5, 't1': 57.4, 'fi': 0.5, 'pos': P.get('g', 'low'),
     'html': t("Think this news isn’t<br>for people like you?")},
    {'t0': 57.35, 't1': DUR + 0.4, 'fi': 0.3, 'pos': P.get('g', 'low'),
     'html': t("God sent it first to men<br>at work in a field,<br>in the middle of the night.")},
    {'t0': 53.5, 't1': DUR + 0.4, 'raw': True,
     'html': f"<div class='hd' style='{CAM.get('hd', 'bottom:300px')}'>@withgod.app · find your verse, link in bio</div>"},
]

spec = {'out': str(W / 'reel-silent.mp4'), 'dur': DUR, 'bg': '#10141A',
        'snaps': [0.5, 2.0, 4.5, 9.0, 13.0, 16.5, 20.0, 23.5, 27.0, 30.5, 34.5, 39.0, 42.0, 45.5, 50.0, 54.5, 59.0],
        'shots': shots, 'texts': texts}
(W / 'spec.json').write_text(json.dumps(spec, ensure_ascii=False, indent=1))
x, y, w = CAM['cover']
cover = {'out': str(W / 'cover.mp4'), 'dur': 0.2, 'bg': '#10141A', 'snaps': [0.0],
         'shots': [{'img': ART['a_face'], 't0': 0, 't1': 0.2, 'cam': [[0, x, y, w]]}],
         'texts': [{'t0': 0, 't1': 1, 'fi': 0, 'raw': True, 'html': TITLE},
                   {'t0': 0, 't1': 1, 'fi': 0, 'pos': P.get('a', 'low'), 'html': HOOK}]}
(W / 'cover-spec.json').write_text(json.dumps(cover, ensure_ascii=False, indent=1))
print('spec ok')
