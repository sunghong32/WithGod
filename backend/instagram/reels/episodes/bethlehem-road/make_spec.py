"""나사렛에서 베들레헴까지 릴스 spec(장면·카메라·자막) → spec.json, cover-spec.json. 카메라 [시각, 중심x, 중심y, 폭] 은 원본 픽셀
(그림 1600×1200 · 지도 영상 map.mp4 1080×1920 · 끝 지도 art/map_end.png 2160×3840).
사용: python3 make_spec.py <작업폴더>   (작업폴더에 picks.json·cams.json·art/·map.mp4 — draw_map.py 가 지도를 만든다)

장면 바꿈은 compose.py 의 줄·마디 경계(한 줄 5.714초)에 맞춘다: 지도 11.43 · 오르막 20.71 · 베들레헴 26.43 · 끝 지도 45.71
(오르막·베들레헴은 줄 안 둘째 마디 첫 박 — compose.py PLAN 의 편성 바꿈도 같은 자리).
지도 위 자막은 밝은 양피지 위라 어두운 둥근 상자(.card)에 얹는다. 금색은 시편 121:8 하나뿐(REVIEW T1), 미가·누가 인용은 흰 글씨에 장절 없이.
"""
import json
import sys
from pathlib import Path

W = Path(sys.argv[1])
ART = json.loads((W / 'picks.json').read_text())
CAM = json.loads((W / 'cams.json').read_text())
P = CAM.get('pos', {})
L = 60 / 84 * 8          # 음악 한 줄


def at(t, key):
    x, y, w = CAM[key]
    return [t, x, y, w]


DUR = 60.5
HILL, TOWN = 3 * L + 5 * L / 8, 4 * L + 5 * L / 8   # 줄 4·5 의 둘째 마디 첫 박(20.71 · 26.43) — 마디 경계
MAP_END = str(W / 'art' / 'map_end.png')
shots = [
    # 첫 화면: 숨을 고르는 마리아·요셉 얼굴 — 0~1.3초에 1.2배로 밀고 들어가 2.4초에 칙령으로 컷
    {'img': ART['a_road'], 't0': 0.0, 't1': 2.4, 'cam': [at(0, 'face0'), at(1.3, 'face1'), at(2.4, 'face1')]},
    {'img': ART['b_decree'], 't0': 2.4, 't1': 2 * L, 'fade': 0.25,
     'cam': [at(2.4, 'dec0'), at(6.9, 'dec1'), at(2 * L + 0.4, 'dec2')]},
    # 지도 — 두 길이 그려지고(0.3~3.3초) 거리표(3.4~) · 하루 점(7.0~) · 닷새째 베들레헴(9.4~)
    {'video': str(W / 'map.mp4'), 'src_fps': 30, 't0': 2 * L, 't1': HILL, 'fade': 0.5,
     'cam': [[2 * L, 540, 960, 1080], [HILL, 540, 1000, 1000]]},
    {'img': ART['c_hills'], 't0': HILL, 't1': TOWN, 'fade': 0.5, 'cam': [at(HILL, 'hill0'), at(TOWN + 0.4, 'hill1')]},
    {'img': ART['d_town'], 't0': TOWN, 't1': 8 * L, 'fade': 0.6,
     'cam': [at(TOWN, 'town0'), at(35.8, 'town1'), at(39.7, 'town2'), at(8 * L + 0.4, 'town3')]},
    {'img': MAP_END, 't0': 8 * L, 't1': DUR, 'fade': 0.8,
     'cam': [[8 * L, 1080, 1920, 2160], [DUR, 1060, 1990, 2060]]},   # 나사렛~베들레헴 길 전체가 끝까지 보이게(살짝만 다가감)
]


def t(text, cls='t'):
    return f"<p class='{cls}'>{text}</p>" if cls == 't' else f"<div class='{cls}'>{text}</div>"


def card(text, top=190):
    return f"<div class='card' style='top:{top}px'>{text}</div>"


TITLE = ("<div class='b' style='top:110px;right:60px'><div class='h1'>Nazareth to Bethlehem</div>"
         "<div class='sub'>Luke 2</div></div>")
HOOK = "<div class='hook'>Mary was pregnant.<br>Then a census sent them<br>80 miles south.</div>"
texts = [
    {'t0': 0.0, 't1': 3.2, 'fi': 0, 'raw': True, 'html': TITLE},
    {'t0': 0.0, 't1': 3.2, 'fi': 0, 'pos': P.get('a', 'low'), 'html': HOOK},
    {'t0': 3.15, 't1': 7.0, 'fi': 0.3, 'pos': P.get('b', 'low'),
     'html': t("Emperor Caesar Augustus ordered a registration — everyone to their own town.")},
    {'t0': 6.95, 't1': 11.2, 'fi': 0.3, 'pos': P.get('b', 'low'),
     'html': t("Joseph’s family came from Bethlehem, King David’s town. So he went, with Mary.")},
    {'t0': 11.6, 't1': 14.0, 'raw': True, 'html': card("The Bible doesn’t say which road they took.")},
    {'t0': 13.95, 't1': 16.9, 'fi': 0.3, 'raw': True,
     'html': card("The shortest runs through the hills: about 80 miles (130 km).")},
    {'t0': 16.85, 't1': 20.5, 'fi': 0.3, 'raw': True,
     'html': card("At 15 to 20 miles a day on foot: about four or five days.")},
    {'t0': 20.9, 't1': 22.6, 'pos': P.get('c', 'low'), 'html': t("And the road climbs.")},
    {'t0': 22.55, 't1': 26.2, 'fi': 0.3, 'pos': P.get('c', 'low'),
     'html': t("Nazareth: about 1,150 feet up.<br>Bethlehem: about 2,500.")},
    {'t0': 26.5, 't1': 29.2, 'pos': P.get('d', 'low'),
     'html': t("A prophet had named this town<br>700 years before:")},
    {'t0': 29.15, 't1': 32.6, 'fi': 0.3, 'pos': P.get('d', 'low'),
     'html': t("“But you, Bethlehem Ephrathah, being small among the clans of Judah,")},
    {'t0': 32.55, 't1': 36.1, 'fi': 0.3, 'pos': P.get('d', 'low'),
     'html': t("out of you one will come out to me who is to be ruler in Israel…”")},
    {'t0': 36.05, 't1': 39.8, 'fi': 0.3, 'pos': P.get('d', 'low'),
     'html': t("Rome was counting people.<br>God was keeping a promise.")},
    {'t0': 39.75, 't1': 43.3, 'fi': 0.3, 'pos': P.get('d', 'low'),
     'html': t("“While they were there, the day had come for her to give birth.”")},
    {'t0': 43.25, 't1': 45.6, 'fi': 0.3, 'pos': P.get('d', 'low'), 'html': t("Her son was Jesus.", 'h1')},
    {'t0': 46.0, 't1': 51.2, 'raw': True,
     'html': card("<div class='v'>“The LORD will keep your going out and your coming in, from this time forward, and forever more.”</div>"
                  "<div class='r'>Psalm 121:8</div>")},
    {'t0': 51.6, 't1': DUR + 0.4, 'raw': True,
     'html': card("They didn’t choose those 80 miles. God walked every one with them — and He walks the road you didn’t choose, too."
                  "<div class='r'>@withgod.app · find your verse, link in bio</div>")},
]

spec = {'out': str(W / 'reel-silent.mp4'), 'dur': DUR, 'bg': '#E9DCC0',
        'snaps': [0.5, 2.2, 5.0, 9.0, 13.0, 16.5, 21.0, 25.0, 30.0, 34.0, 38.0, 41.5, 44.5, 48.5, 55.0],
        'shots': shots, 'texts': texts}
(W / 'spec.json').write_text(json.dumps(spec, ensure_ascii=False, indent=1))
x, y, w = CAM['cover']
cover = {'out': str(W / 'cover.mp4'), 'dur': 0.2, 'bg': '#E9DCC0', 'snaps': [0.0],
         'shots': [{'img': ART['a_road'], 't0': 0, 't1': 0.2, 'cam': [[0, x, y, w]]}],
         'texts': [{'t0': 0, 't1': 1, 'fi': 0, 'raw': True, 'html': TITLE},
                   {'t0': 0, 't1': 1, 'fi': 0, 'pos': P.get('a', 'low'), 'html': HOOK}]}
(W / 'cover-spec.json').write_text(json.dumps(cover, ensure_ascii=False, indent=1))
print('spec ok')
