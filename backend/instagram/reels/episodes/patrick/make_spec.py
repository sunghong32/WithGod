"""성 패트릭의 흉갑 기도 릴스 spec(장면·카메라·자막) → spec.json, cover-spec.json. 카메라 [시각, 중심x, 중심y, 폭] 은 원본 픽셀(1600×1200).
사용: python3 make_spec.py <작업폴더>   (작업폴더에 picks.json·cams.json·art/ — 이 폴더의 것을 복사해 쓴다)

자막 위치(top/low)는 cams.json 의 "pos" — 얼굴이 위쪽이면 low. 금색은 이사야 52:12 하나뿐(REVIEW T1), 기도문·고백록 인용은 흰 자막에 출처 없이(캡션에).
그림 컷은 compose.py 의 마디 머리(2.25초 간격)에 맞춘다 — 언덕 2.25 · 배 13.5 · 돌아옴 18.0(휘슬 선율이 들어옴) · 언덕 위 27.0 · 문간 40.5.
"""
import json
import sys
from pathlib import Path

W = Path(sys.argv[1])
ART = json.loads((W / 'picks.json').read_text())
CAM = json.loads((W / 'cams.json').read_text())
P = CAM.get('pos', {})


def at(t, key):
    x, y, w = CAM[key]
    return [t, x, y, w]


DUR = 58.5
shots = [
    # 첫 화면: 배에 실린 소년의 겁에 질린 얼굴 — 0~1.3초에 1.2배로 밀고 들어가 2.25초에 언덕으로 컷
    {'img': ART['a_boat'], 't0': 0.0, 't1': 2.25, 'cam': [at(0, 'face0'), at(1.3, 'face1'), at(2.25, 'face1')]},
    {'img': ART['b_hill'], 't0': 2.25, 't1': 13.5, 'fade': 0.25, 'cam': [at(2.25, 'hill0'), at(13.7, 'hill1')]},
    {'img': ART['c_ship'], 't0': 13.5, 't1': 18.0, 'fade': 0.5, 'cam': [at(13.5, 'ship0'), at(18.2, 'ship1')]},
    # 밝아지는 순간 — 틴 휘슬 선율이 들어오는 줄 머리(18.0)
    {'img': ART['d_return'], 't0': 18.0, 't1': 27.0, 'fade': 0.6, 'cam': [at(18.0, 'ret0'), at(27.2, 'ret1')]},
    {'img': ART['e_walk'], 't0': 27.0, 't1': 40.5, 'fade': 0.6, 'cam': [at(27.0, 'walk0'), at(40.7, 'walk1')]},
    {'img': ART['f_enter'], 't0': 40.5, 't1': DUR, 'fade': 0.8, 'cam': [at(40.5, 'door0'), at(DUR, 'door1')]},
]


def t(text, cls='t'):
    return f"<p class='{cls}'>{text}</p>" if cls == 't' else f"<div class='{cls}'>{text}</div>"


# 0초에 무슨 이야기인지 제목(REVIEW H3), 훅과 같이 3초
TITLE = ("<div class='b' style='top:230px'><div class='h1'>St. Patrick’s Breastplate</div>"
         "<div class='sub'>an old Irish prayer named for Ireland’s patron saint</div></div>")
HOOK = "<div class='hook'>At about sixteen,<br>raiders carried him off<br>to Ireland as a slave.</div>"
texts = [
    {'t0': 0.0, 't1': 3.0, 'fi': 0, 'raw': True, 'html': TITLE},
    {'t0': 0.0, 't1': 3.0, 'fi': 0, 'pos': P.get('a', 'low'), 'html': HOOK},
    {'t0': 2.95, 't1': 7.2, 'fi': 0.3, 'pos': P.get('b', 'low'),
     'html': t("For six years, Patrick<br>tended flocks<br>on a cold mountainside.")},
    {'t0': 7.15, 't1': 12.9, 'fi': 0.3, 'pos': P.get('b', 'low'),
     'html': t("He wrote that he prayed up to<br>a hundred times a day —<br>“in snow, in frost, in rain.”")},
    {'t0': 13.7, 't1': 17.6, 'pos': P.get('c', 'low'),
     'html': t("Then he escaped,<br>and in time made it home<br>to his family in Britain.")},
    {'t0': 18.3, 't1': 21.2, 'pos': P.get('d', 'low'),
     'html': t("Years later, after a dream<br>of the Irish calling him back,")},
    {'t0': 21.15, 't1': 23.9, 'fi': 0.3, 'pos': P.get('d', 'low'),
     'html': t("he came back — to the land<br>where he had been a slave.")},
    {'t0': 23.85, 't1': 26.9, 'fi': 0.3, 'pos': P.get('d', 'low'),
     'html': t("An old Irish prayer<br>carries his name.<br>It’s prayed like armor:")},
    {'t0': 27.2, 't1': 31.3, 'pos': P.get('e', 'low'),
     'html': t("“Christ with me,<br>Christ before me,<br>Christ behind me,", 'h1 it')},
    {'t0': 31.4, 't1': 35.5, 'fi': 0.3, 'pos': P.get('e', 'low'),
     'html': t("Christ in me,<br>Christ beneath me,<br>Christ above me,", 'h1 it')},
    {'t0': 35.6, 't1': 40.3, 'fi': 0.3, 'pos': P.get('e', 'low'),
     'html': t("Christ on my right,<br>Christ on my left.”", 'h1 it')},
    {'t0': 40.7, 't1': 48.6, 'pos': P.get('f', 'low'),
     'html': "<div class='v'>“…the LORD will go before you, and the God of Israel will be your rear guard.”</div>"
             "<div class='r'>Isaiah 52:12</div>"},
    {'t0': 48.8, 't1': DUR + 0.4, 'fi': 0.4, 'pos': P.get('f', 'low'),
     'html': t("He spent the rest of his life<br>in Ireland — with Christ<br>before him, and behind him.")},
    {'t0': 48.8, 't1': DUR + 0.4, 'raw': True,
     'html': f"<div class='hd' style='{CAM.get('hd', 'bottom:300px')}'>@withgod.app · find your verse, link in bio</div>"},
]

spec = {'out': str(W / 'reel-silent.mp4'), 'dur': DUR, 'bg': '#10141A',
        'snaps': [0.5, 2.0, 4.5, 9.0, 12.0, 15.5, 20.0, 24.5, 29.0, 33.0, 36.5, 40.5, 46.0, 52.0, 57.5],
        'shots': shots, 'texts': texts}
(W / 'spec.json').write_text(json.dumps(spec, ensure_ascii=False, indent=1))
x, y, w = CAM['cover']
cover = {'out': str(W / 'cover.mp4'), 'dur': 0.2, 'bg': '#10141A', 'snaps': [0.0],
         'shots': [{'img': ART['a_boat'], 't0': 0, 't1': 0.2, 'cam': [[0, x, y, w]]}],
         'texts': [{'t0': 0, 't1': 1, 'fi': 0, 'raw': True, 'html': TITLE},
                   {'t0': 0, 't1': 1, 'fi': 0, 'pos': P.get('a', 'low'), 'html': HOOK}]}
(W / 'cover-spec.json').write_text(json.dumps(cover, ensure_ascii=False, indent=1))
print('spec ok')
