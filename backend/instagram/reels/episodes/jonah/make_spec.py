"""요나 릴스 spec(장면·카메라·자막) → spec.json, cover-spec.json. 카메라 [시각, 중심x, 중심y, 폭] 은 원본 픽셀(1600×1200).
사용: python3 make_spec.py <작업폴더>   (작업폴더에 picks.json·cams.json·art/ — 이 폴더의 것을 복사해 쓴다)

자막 위치(top/low)는 cams.json 의 "pos" — 얼굴이 위쪽이면 low. 금색은 시편 139:9–10 하나뿐(REVIEW T1), 요나 1–3장 인용은 흰 자막에 장절 없이.
그림 컷은 compose.py 의 마디 머리(2.25초 간격)에 맞춘다 — 폭풍 9.0 · 바닷속 15.75 · 배 속 20.25 · 해변 27.0(선율이 돌아옴) · 길 36.0 · 금색 45.0.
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


DUR = 57.5
shots = [
    # 첫 화면: 폭풍 속 겁에 질린 얼굴 — 0~1.3초에 1.2배로 밀고 들어가 2.25초에 항구로 컷
    {'img': ART['a_storm'], 't0': 0.0, 't1': 2.25, 'cam': [at(0, 'face0'), at(1.3, 'face1'), at(2.25, 'face1')]},
    {'img': ART['b_joppa'], 't0': 2.25, 't1': 9.0, 'fade': 0.25, 'cam': [at(2.25, 'joppa0'), at(9.2, 'joppa1')]},
    {'img': ART['c_storm'], 't0': 9.0, 't1': 13.5, 'fade': 0.4, 'cam': [at(9.0, 'storm0'), at(13.7, 'storm1')]},
    {'img': ART['a_storm'], 't0': 13.5, 't1': 15.75, 'fade': 0.3, 'cam': [at(13.5, 'face2'), at(15.9, 'face3')]},
    {'img': ART['d_fish'], 't0': 15.75, 't1': 20.25, 'fade': 0.6, 'cam': [at(15.75, 'fish0'), at(20.5, 'fish1')]},
    {'img': ART['h_belly'], 't0': 20.25, 't1': 27.0, 'fade': 0.6, 'cam': [at(20.25, 'belly0'), at(27.2, 'belly1')]},
    # 밝아지는 순간 — 찬송가 선율이 플루트로 돌아오는 마디 머리(27.0)
    {'img': ART['e_shore'], 't0': 27.0, 't1': 36.0, 'fade': 0.5,
     'cam': [at(27.0, 'shore0'), at(31.0, 'shore1'), at(36.2, 'shore2')]},
    {'img': ART['g_road'], 't0': 36.0, 't1': DUR, 'fade': 0.6,
     'cam': [at(36.0, 'road0'), at(45.0, 'road1'), at(DUR, 'road2')]},
]


def t(text, cls='t'):
    return f"<p class='{cls}'>{text}</p>" if cls == 't' else f"<div class='{cls}'>{text}</div>"


# 0초에 무슨 이야기인지 제목(REVIEW H3), 훅과 같이 3초
TITLE = ("<div class='b' style='top:230px'><div class='h1'>The story of Jonah</div>"
         "<div class='sub'>Jonah 1–3</div></div>")
HOOK = "<div class='hook'>God sent him east.<br>He paid for a ship<br>sailing west.</div>"
texts = [
    {'t0': 0.0, 't1': 3.0, 'fi': 0, 'raw': True, 'html': TITLE},
    {'t0': 0.0, 't1': 3.0, 'fi': 0, 'pos': P.get('a', 'low'), 'html': HOOK},
    {'t0': 2.95, 't1': 5.9, 'fi': 0.3, 'pos': P.get('b', 'low'),
     'html': t("God sent Jonah to Nineveh,<br>a city of Israel’s enemies.")},
    {'t0': 5.85, 't1': 8.9, 'fi': 0.3, 'pos': P.get('b', 'low'),
     'html': t("Instead, Jonah ran —<br>“from the presence of the LORD.”")},
    {'t0': 9.2, 't1': 12.4, 'pos': P.get('c', 'low'),
     'html': t("Out at sea, God sent<br>a great storm after him.")},
    {'t0': 12.35, 't1': 15.6, 'fi': 0.3, 'pos': P.get('a2', 'low'),
     'html': t("Jonah knew why.<br>He told the sailors,<br>“…throw me into the sea.”")},
    {'t0': 15.8, 't1': 18.6, 'pos': P.get('d', 'low'),
     'html': t("They threw him in.<br>Far above him,<br>the sea went still.")},
    {'t0': 18.55, 't1': 22.2, 'fi': 0.3, 'pos': P.get('d', 'low'),
     'html': t("God had prepared a huge fish.<br>Jonah spent three days inside it.")},
    {'t0': 22.15, 't1': 26.85, 'fi': 0.3, 'pos': P.get('h', 'low'),
     'html': t("From inside the fish, he prayed:<br>“I called… to the LORD.<br>He answered me.”")},
    {'t0': 27.2, 't1': 30.4, 'pos': P.get('e', 'low'),
     'html': t("Then the fish spat Jonah out<br>onto dry land.")},
    {'t0': 30.35, 't1': 33.3, 'fi': 0.3, 'pos': P.get('e', 'low'),
     'html': t("Then the LORD spoke to Jonah<br>“the second time.”")},
    {'t0': 33.25, 't1': 35.8, 'fi': 0.3, 'pos': P.get('e', 'low'),
     'html': t("God hadn’t given up<br>on the man who ran.")},
    {'t0': 36.2, 't1': 38.4, 'pos': P.get('g', 'low'), 'html': t("This time, Jonah went.")},
    {'t0': 38.35, 't1': 42.6, 'fi': 0.3, 'pos': P.get('g', 'low'),
     'html': t("He ran as far as he could.<br>Even there, God held on to him.")},
    {'t0': 42.55, 't1': 45.0, 'fi': 0.3, 'pos': P.get('g', 'low'), 'html': t("If you’re running today,<br>this is still true:")},
    {'t0': 45.0, 't1': DUR + 0.4, 'fi': 0.4, 'pos': P.get('g', 'low'),
     'html': "<div class='v'>“If I take the wings of the dawn, and settle in the uttermost parts of the sea, even there your hand "
             "will lead me, and your right hand will hold me.”</div><div class='r'>Psalm 139:9–10</div>"},
    {'t0': 47.0, 't1': DUR + 0.4, 'raw': True,
     'html': f"<div class='hd' style='{CAM.get('hd', 'bottom:300px')}'>@withgod.app · find your verse, link in bio</div>"},
]

spec = {'out': str(W / 'reel-silent.mp4'), 'dur': DUR, 'bg': '#10141A',
        'snaps': [0.5, 2.0, 4.5, 7.5, 10.5, 14.5, 17.0, 20.0, 24.0, 28.5, 32.0, 34.5, 38.0, 41.0, 43.5, 47.0, 52.0, 57.0],
        'shots': shots, 'texts': texts}
(W / 'spec.json').write_text(json.dumps(spec, ensure_ascii=False, indent=1))
x, y, w = CAM['cover']
cover = {'out': str(W / 'cover.mp4'), 'dur': 0.2, 'bg': '#10141A', 'snaps': [0.0],
         'shots': [{'img': ART['a_storm'], 't0': 0, 't1': 0.2, 'cam': [[0, x, y, w]]}],
         'texts': [{'t0': 0, 't1': 1, 'fi': 0, 'raw': True, 'html': TITLE},
                   {'t0': 0, 't1': 1, 'fi': 0, 'pos': P.get('a', 'low'), 'html': HOOK}]}
(W / 'cover-spec.json').write_text(json.dumps(cover, ensure_ascii=False, indent=1))
print('spec ok')
