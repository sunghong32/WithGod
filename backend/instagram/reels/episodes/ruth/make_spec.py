"""룻 릴스 spec(장면·카메라·자막) → spec.json, cover-spec.json. 카메라 [중심x, 중심y, 폭] 은 원본 픽셀(1600×1200).
사용: python3 make_spec.py <작업폴더>   (작업폴더에 picks.json·cams.json·art/ — 이 폴더의 것을 복사해 쓴다)

그림 컷은 compose.py 의 마디 머리(2.25초 간격). 금색은 룻기 2:20 하나뿐(REVIEW T1), 룻·나오미의 말은 흰 자막에 장절 없이.
"""
import json
import sys
from pathlib import Path

W = Path(sys.argv[1])
ART = json.loads((W / 'picks.json').read_text())
CAM = json.loads((W / 'cams.json').read_text())
P = CAM.get('pos', {})
DUR = 66.0
CUTS = [('a_face', 0.0, 4.5), ('b_road', 4.5, 15.75), ('c_hold', 15.75, 22.5), ('d_gate', 22.5, 29.25),
        ('e_field', 29.25, 36.0), ('f_boaz', 36.0, 42.75), ('g_evening', 42.75, 54.0), ('h_home', 54.0, DUR)]
shots = []
for name, a, b in CUTS:
    c0, c1 = CAM[name]
    cam = [[a, *c0], [b + (0.2 if b < DUR else 0), *c1]]
    if name == 'a_face':                                   # 0~1.3초에 1.2배 이상 밀고 들어간다(README 첫 3초)
        cam = [[0, *c0], [1.3, *c1], [b + 0.2, *c1]]
    if name == 'g_evening':                                # 보리 가득한 자루와 룻에서 시작해 나오미 쪽으로
        cam = [[a, *c0], [a + 3.6, *c1], [b + 0.2, c1[0], c1[1] - 20, c1[2] - 40]]
    s = {'img': ART[name], 't0': a, 't1': b, 'cam': cam}
    if a:
        s['fade'] = 0.3 if name == 'b_road' else 0.5
    shots.append(s)

TITLE = ("<div class='b' style='top:230px'><div class='h1'>The story of Ruth</div>"
         "<div class='sub'>Ruth 1–4</div></div>")
HOOK = "<div class='hook'>Her husband died.<br>In tears,<br>her mother‑in‑law<br>told her to go home.</div>"
LINES = [  # (t0, t1, 장면, 줄, fi)
    (4.45, 8.2, 'b_road', "Naomi, her mother-in-law,<br>had lost her own husband<br>and both sons.", 0.3),
    (8.15, 11.6, 'b_road', "She was going back<br>to Bethlehem.<br>Ruth was from Moab.", 0.3),
    (11.65, 15.65, 'b_road', "Naomi wanted her to find<br>a new husband and home<br>in Moab.", 0.3),
    (15.85, 18.9, 'c_hold', "But Ruth wouldn’t leave her.<br>“…where you go, I will go…”", 0.4),
    (18.95, 22.4, 'c_hold', "“…Your people<br>will be my people,<br>and your God my God.”", 0.3),
    (22.6, 24.9, 'd_gate', "In Bethlehem,<br>Naomi told her neighbors:", 0.4),
    (24.95, 29.15, 'd_gate', "“I went out full,<br>and the LORD has brought me<br>home again empty.”", 0.3),
    (29.4, 35.9, 'e_field', "To feed them both,<br>Ruth picked up grain<br>the harvesters left behind.", 0.4),
    (36.1, 42.6, 'f_boaz', "Boaz, who owned the field,<br>told his men to leave<br>extra for her.", 0.4),
    (42.9, 47.2, 'g_evening', "Ruth came home with plenty.<br>Naomi, who’d said “empty,”<br>now said:", 0.4),
    (54.1, 58.45, 'h_home', "In time, Boaz married Ruth.<br>The LORD gave them a son,<br>King David’s grandfather.", 0.4),
    (58.5, DUR, 'h_home', "Ruth gave up her home.<br>God gave her a new one.", 0.5),
]
GOLD = ("<div class='v'>“…the LORD, who has not<br>abandoned his kindness<br>to the living and to the dead.”</div>"
        "<div class='r'>Ruth 2:20</div>")
texts = [{'t0': 0.0, 't1': 4.5, 'fi': 0, 'raw': True, 'html': TITLE},
         {'t0': 0.0, 't1': 4.5, 'fi': 0, 'pos': P.get('a_face', 'low'), 'html': HOOK}]
texts += [{'t0': a, 't1': b, 'fi': fi, 'pos': P.get(s, 'low'), 'html': f"<p class='t'>{x}</p>"} for a, b, s, x, fi in LINES]
texts += [{'t0': 47.3, 't1': 53.9, 'fi': 0.4, 'pos': P.get('g_evening', 'low'), 'html': GOLD},
          {'t0': 58.5, 't1': DUR, 'raw': True,
           'html': "<div class='hd' style='bottom:300px'>@withgod.app · find your verse, link in bio</div>"}]
texts.sort(key=lambda x: x['t0'])
spec = {'out': str(W / 'reel-silent.mp4'), 'dur': DUR, 'bg': '#10141A',
        'snaps': [0.0, 2.0, 6.5, 11.0, 15.5, 20.0, 24.0, 27.0, 32.0, 35.5, 39.0, 43.4, 45.0, 50.0, 53.5, 56.0, 61.0, 65.0],
        'shots': shots, 'texts': texts}
(W / 'spec.json').write_text(json.dumps(spec, ensure_ascii=False, indent=1))
cover = {'out': str(W / 'cover.mp4'), 'dur': 0.2, 'bg': '#10141A', 'snaps': [0.0],
         'shots': [{'img': ART['a_face'], 't0': 0, 't1': 0.2, 'cam': [[0, *CAM['a_face'][0]]]}],
         'texts': [{'t0': 0, 't1': 1, 'fi': 0, 'raw': True, 'html': TITLE},
                   {'t0': 0, 't1': 1, 'fi': 0, 'pos': P.get('a_face', 'low'), 'html': HOOK}]}
(W / 'cover-spec.json').write_text(json.dumps(cover, ensure_ascii=False, indent=1))
print('spec ok')
