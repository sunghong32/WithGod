"""요셉 릴스 spec(장면·카메라·자막) → spec.json, cover-spec.json. 카메라 [시각, 중심x, 중심y, 폭] 은 원본 픽셀(1600×1200).
사용: python3 make_spec.py <작업폴더>   (작업폴더에 picks.json·cams.json·art/ — 이 폴더의 것을 복사해 쓴다)

자막 위치(top/low)는 cams.json 의 "pos" — 얼굴이 아래쪽이면 top. 금색은 마태복음 1:23 하나뿐(REVIEW T1), 천사의 말(1:20)은 흰 자막에 장절 없이.
그림 컷은 compose.py 의 마디 머리(3.0초 간격)에 맞춘다 — 작업장 3.0 · 임신 소식·결심 6.0 · 꿈 21.0 · 아침 33.0("Light") · 집 39.0 · 손 45.0.
12/14 사용자 지적으로 다시 씀: 훅은 무너진 계획으로("아이가 자기 아이가 아니다" 금지), 성령 잉태는 마태복음 순서대로 앞에, 금색은 "…God with us." 만(임마누엘 X).
12/17 사용자 지적으로 끝만 다시 씀: "Plans fell apart this year? Don’t be afraid. God comes right into the middle of it" 이 억지 연결 →
마태가 직접 밝힌 뜻(1:22–23 "all this has happened that it might be fulfilled…")으로 — 계획은 무너졌지만 약속은 이루어졌다, 예수 안에서 하나님이 우리와 함께.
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


DUR = 60.0
shots = [
    # 첫 화면: 밤, 상처받은 얼굴 — 0~1.3초에 1.2배로 밀고 들어가 3.0초에 작업장으로 컷
    {'img': ART['a_night'], 't0': 0.0, 't1': 3.0, 'cam': [at(0, 'face0'), at(1.3, 'face1'), at(3.0, 'face1')]},
    {'img': ART['b_shop'], 't0': 3.0, 't1': 6.0, 'fade': 0.3, 'cam': [at(3.0, 'shop0'), at(6.2, 'shop1')]},
    {'img': ART['c_plan'], 't0': 6.0, 't1': 21.0, 'fade': 0.5, 'cam': [at(6.0, 'plan0'), at(21.2, 'plan1')]},
    {'img': ART['d_dream'], 't0': 21.0, 't1': 33.0, 'fade': 0.7,
     'cam': [at(21.0, 'dream0'), at(26.5, 'dream1'), at(33.2, 'dream2')]},
    # 밝아지는 순간 — 찬송가 "Light" 마디 머리(33.0)
    {'img': ART['e_morning'], 't0': 33.0, 't1': 39.0, 'fade': 0.6, 'cam': [at(33.0, 'morn0'), at(39.2, 'morn1')]},
    {'img': ART['f_home'], 't0': 39.0, 't1': 45.0, 'fade': 0.5, 'cam': [at(39.0, 'home0'), at(45.2, 'home1')]},
    {'img': ART['g_hands'], 't0': 45.0, 't1': DUR, 'fade': 0.6,
     'cam': [at(45.0, 'hands0'), at(51.0, 'hands1'), at(DUR, 'hands2')]},
]


def t(text, cls='t'):
    return f"<p class='{cls}'>{text}</p>" if cls == 't' else f"<div class='{cls}'>{text}</div>"


# 0초에 무슨 이야기인지 제목(REVIEW H3), 훅과 같이 3초
TITLE = ("<div class='b' style='top:230px'><div class='h1'>The story of Joseph</div>"
         "<div class='sub'>Matthew 1:18–25</div></div>")
HOOK = "<div class='hook'>Joseph was about<br>to get married.<br>Then his plans fell apart.</div>"
texts = [
    {'t0': 0.0, 't1': 3.0, 'fi': 0, 'raw': True, 'html': TITLE},
    {'t0': 0.0, 't1': 3.0, 'fi': 0, 'pos': P.get('a', 'low'), 'html': HOOK},
    {'t0': 2.95, 't1': 6.1, 'fi': 0.3, 'pos': P.get('b', 'low'),
     'html': t("Joseph, a carpenter in Nazareth,<br>was engaged to Mary.")},
    {'t0': 6.05, 't1': 10.6, 'fi': 0.3, 'pos': P.get('c', 'low'),
     'html': t("Before the wedding,<br>Mary was found pregnant<br>by the Holy Spirit.")},
    {'t0': 10.8, 't1': 13.4, 'fi': 0.3, 'pos': P.get('c', 'low'),
     'html': t("But Joseph didn’t know that yet.")},
    {'t0': 13.6, 't1': 17.2, 'fi': 0.3, 'pos': P.get('c', 'low'),
     'html': t("He was a righteous man.<br>He didn’t want to shame her,")},
    {'t0': 17.4, 't1': 20.9, 'fi': 0.3, 'pos': P.get('c', 'low'),
     'html': t("so he decided to call off<br>the marriage quietly.")},
    {'t0': 21.2, 't1': 24.1, 'pos': P.get('d', 'low'),
     'html': t("Then, in a dream,<br>an angel came to him:")},
    {'t0': 24.5, 't1': 28.0, 'fi': 0.3, 'pos': P.get('d', 'low'),
     'html': t("“…don’t be afraid<br>to take to yourself Mary<br>as your wife,")},
    {'t0': 28.5, 't1': 32.7, 'fi': 0.3, 'pos': P.get('d', 'low'),
     'html': t("for that which is conceived<br>in her is of the Holy Spirit.”")},
    {'t0': 33.2, 't1': 38.6, 'pos': P.get('e', 'low'),
     'html': t("When Joseph woke up,<br>he did what the angel<br>had told him.")},
    {'t0': 39.2, 't1': 42.9, 'pos': P.get('f', 'low'),
     'html': t("He took Mary home as his wife,<br>and later named the baby Jesus.")},
    {'t0': 43.1, 't1': 47.5, 'fi': 0.3, 'pos': P.get('f', 'low'),
     'html': t("Matthew, who wrote it down,<br>says all this fulfilled what<br>God had promised long before:")},
    {'t0': 47.7, 't1': 52.0, 'fi': 0.4, 'pos': P.get('g', 'low'),
     'html': "<div class='v'>“…God with us.”</div>"
             "<div class='r'>Matthew 1:23</div>"},
    {'t0': 52.0, 't1': 55.9, 'fi': 0.5, 'pos': P.get('g', 'low'),
     'html': t("Joseph’s plans fell apart.<br>God’s promise came true.")},
    {'t0': 55.85, 't1': DUR + 0.4, 'fi': 0.3, 'pos': P.get('g', 'low'),
     'html': t("In Jesus,<br>God came to be with us.")},
    {'t0': 52.0, 't1': DUR + 0.4, 'raw': True,
     'html': f"<div class='hd' style='{CAM.get('hd', 'bottom:300px')}'>@withgod.app · find your verse, link in bio</div>"},
]

spec = {'out': str(W / 'reel-silent.mp4'), 'dur': DUR, 'bg': '#10141A',
        'snaps': [0.5, 2.0, 4.5, 8.0, 12.0, 15.0, 19.0, 22.5, 26.0, 30.5, 35.0, 41.0, 45.5, 50.0, 54.0, 58.5],
        'shots': shots, 'texts': texts}
(W / 'spec.json').write_text(json.dumps(spec, ensure_ascii=False, indent=1))
x, y, w = CAM['cover']
cover = {'out': str(W / 'cover.mp4'), 'dur': 0.2, 'bg': '#10141A', 'snaps': [0.0],
         'shots': [{'img': ART['a_night'], 't0': 0, 't1': 0.2, 'cam': [[0, x, y, w]]}],
         'texts': [{'t0': 0, 't1': 1, 'fi': 0, 'raw': True, 'html': TITLE},
                   {'t0': 0, 't1': 1, 'fi': 0, 'pos': P.get('a', 'low'), 'html': HOOK}]}
(W / 'cover-spec.json').write_text(json.dumps(cover, ensure_ascii=False, indent=1))
print('spec ok')
