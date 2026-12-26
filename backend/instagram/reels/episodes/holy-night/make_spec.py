"""성화 읽기 「코레조 〈거룩한 밤〉」 → narration.json · voice.wav · timeline.json · spec.json · cover-spec.json.

    python3 get_art.py <작업폴더> && python3 make_spec.py <작업폴더> && python3 compose.py <작업폴더>/events.json

형식은 episodes/prodigal 과 같다(미술관 액자 + 자막 + Mia 내레이션 + 디테일 클로즈업, 그림 위 표시 없음).
다른 점: ① 0초에 제목(REVIEW H3) + 훅을 내레이션도 읽는다 ② 문장 사이를 넉넉히(12/7 요나 지적) — ANCHOR 의 문장은 찬송가 줄 머리에
맞춰 시작하고, 그 사이 문장은 남는 시간을 똑같이 나눠 쉰다 ③ 밝아지는 순간(REVIEW S4): 벽이 어두운 색 → 따뜻하게 환한 색인
같은 그림의 두 장면을 'light' 에서 겹쳐 바꾼다.
자리(잘라 낸 그림 원본 px): 여인 얼굴 (985, 1633) · 든 손 (1175, 1705) · 아기 (1860, 2255) · 마리아 얼굴 (2100, 1850) ·
젊은 목자 (785, 1865) · 수염 난 목자 (520, 1500).
"""
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REELS = HERE.parent.parent
TTS_PY = Path.home() / '.local/share/withgod-tts/venv/bin/python'
W = Path(sys.argv[1]).resolve()
Q = 0.90                      # 4분음표(초) — compose.py 와 같다
LINE = 8 * Q                  # 찬송가 한 줄
VOICE, SPEED, LEAD = 'af_heart', 0.9, 0.3
SRC_W, SRC_H = 3155, 4332
HOLE = [162, 0, 756, round(756 * SRC_H / SRC_W)]
HOLE[1] = round(236 + (987 - HOLE[3]) / 2)
IMG = str(W / 'art' / 'holy-night.jpg')
FRAME = [540, 960, 1080]


def close(x, y, w, at=760):
    """그림 원본 (x, y) 를 화면 높이 at 에 두는 원본 폭 w 의 창 → 가상 화면 카메라 [cx, cy, w]."""
    k = HOLE[2] / SRC_W
    return [round(HOLE[0] + x * k, 2), round(HOLE[1] + (y + (960 - at) * w / 1080) * k, 2), round(w * k, 2)]


WOMAN = close(1060, 1680, 1000, 780)
GOLD = "<div class='v'>{}</div><div class='r'>{}</div>"
# (id, 자막, 읽을 말(None = 자막 그대로), 카메라)
SEGS = [
    ('hook', None, "She's squinting at a light. The light is a newborn baby.", None),
    ('title', "This is <i>The Holy Night</i>,<br>painted around 1530<br>by the Italian artist Correggio.",
     "This is The Holy Night, painted around fifteen thirty, by the Italian artist [Correggio](/kəɹˈɛʤiO/).", FRAME),
    ('lamp', "Look for a lamp or a candle.<br>There isn’t one.", None, FRAME),
    ('light', "The light comes from<br>the baby, Jesus.", None, close(1880, 2240, 1150, 760)),
    ('mary', "His mother leans in close<br>and smiles.", None, close(2060, 1960, 1050, 740)),
    ('shepherds', "The shepherds have come in<br>from the fields, out of the dark.", None, close(760, 1720, 1400, 700)),
    ('vasari', "Giorgio Vasari, who wrote the lives<br>of the great artists, said she longs<br>to look at Jesus,",
     "[Giorgio](/ʤˈɔɹʤO/) [Vasari](/vəzˈɑɹi/), who wrote the lives of the great artists, said she longs to look at Jesus,", WOMAN),
    ('bear', "but her eyes can’t bear<br>the light of God.", None, WOMAN),
    ('isaiah', "Long before that night,<br>the prophet Isaiah wrote:", None, FRAME),
    ('gold', GOLD.format("“The people who walked in darkness<br>have seen a great light.”", "Isaiah 9:2"),
     "The people who walked in darkness have seen a great light.", close(1400, 1960, 2080, 760)),
    ('end', "Jesus was born at night,<br>for people in the dark.<br>He was born for you, too.", None, close(1980, 2060, 1500, 740)),
]
ANCHOR = {'hook': None, 'light': 2, 'vasari': 4, 'gold': 6, 'end': 7}   # 줄 번호(0부터) 머리에서 시작
JOIN = {'vasari': 0.18}       # 한 문장을 둘로 나눈 곳 — 짧게 잇는다
DUR = round(8 * LINE + 2.0, 2)


def plain(h):
    return ' '.join(re.sub(r'<[^>]+>', '', h.replace('<br>', ' ')).replace('’', "'").split())


def narrate(pauses):
    narr = {'voice': VOICE, 'speed': SPEED, 'lead': LEAD,
            'segments': [{'id': i, 'say': say or plain(text), 'pause': pauses.get(i, 0.5)} for i, text, say, _ in SEGS]}
    blob = json.dumps(narr, ensure_ascii=False, indent=1)
    (W / 'narration.json').write_text(blob)
    stamp, f = hashlib.sha1(blob.encode()).hexdigest(), W / 'narration.sha1'
    if not (W / 'timeline.json').exists() or not f.exists() or f.read_text() != stamp:
        subprocess.run([str(TTS_PY), str(REELS / 'narrate.py'), str(W)], check=True)
        f.write_text(stamp)
    return {s['id']: s for s in json.loads((W / 'timeline.json').read_text())['segments']}


# 문장 길이를 재고(저장해 두고 문장이 바뀌면 다시), 줄 머리에 맞게 쉼을 나눈다
say_key = hashlib.sha1(json.dumps([(i, s or plain(t)) for i, t, s, _ in SEGS] + [VOICE, SPEED]).encode()).hexdigest()
len_f = W / 'lengths.json'
lens = json.loads(len_f.read_text()) if len_f.exists() else {}
if lens.get('key') != say_key:
    first = narrate({})
    lens = {'key': say_key, 'len': {i: first[i]['t1'] - first[i]['t0'] for i, *_ in SEGS}}
    len_f.write_text(json.dumps(lens))
L, ids, pauses = lens['len'], [s[0] for s in SEGS], {}
heads = [i for i in ids if i in ANCHOR]
for a, b in zip(heads, heads[1:] + [None]):
    group = ids[ids.index(a):ids.index(b) if b else len(ids)]
    t0 = LEAD if ANCHOR[a] is None else ANCHOR[a] * LINE + 0.15
    t1 = ANCHOR[b] * LINE + 0.15 if b else DUR
    free = t1 - t0 - sum(L[i] for i in group) - sum(JOIN.get(i, 0) for i in group)
    each = free / len([i for i in group if i not in JOIN])
    print('·', a, '묶음 쉼', round(each, 2), '초')
    assert each >= 0.5, f'{a} 묶음이 너무 빡빡하다'
    for i in group:
        pauses[i] = round(JOIN.get(i, each), 3)
tl = narrate(pauses)

LIGHT = tl['light']['t0']
CUT = round(LIGHT - 0.3, 3)
cam = [[0.0, *close(1060, 1640, 760, 900)], [1.6, *close(1060, 1640, 1000, 900)], [2.0, *close(1060, 1640, 1010, 900)],
       [round(tl['title']['t0'] - 0.1, 3), *FRAME]]
body = SEGS[1:]
for n, (i, _, _, target) in enumerate(body):
    nxt = tl[body[n + 1][0]]['t0'] if n + 1 < len(body) else DUR + 0.6
    if n and body[n - 1][3] == target or cam[-1][1:] == target:
        hold, target = cam[-1][0], cam[-1][1:]
    else:
        slow = 2.6 if i in ('lamp', 'end', 'light') else 1.5
        mv = max(cam[-1][0] + 0.05, tl[i]['t0'] + (0.9 if i == 'light' else -0.35))  # light: 벽이 환해지는 걸 먼저 보이고 다가간다
        cam.append([round(mv, 3), *cam[-1][1:]])
        hold = mv + slow
        cam.append([round(hold, 3), *target])
    drift = 0.86 if i == 'end' else 0.95 if target[2] < 900 else 0.985
    cam.append([round(max(hold + 0.1, nxt - 0.4), 3), target[0], target[1], round(target[2] * drift, 2)])

T1 = tl['title']['t0'] - 0.05
texts = [{'t0': 0.0, 't1': round(T1, 3), 'fi': 0, 'fo': 0.3, 'raw': True,
          'html': "<div class='b' style='top:215px'><div class='h1' style='font-size:54px'>The story behind<br>Correggio’s <i>Holy Night</i></div>"
                  "<div class='sub' style='margin-top:14px'>Luke 2</div></div>"},
         {'t0': 0.0, 't1': round(T1 + 0.05, 3), 'fi': 0, 'fo': 0.3, 'pos': 'low',
          'html': "<div class='hook' style='font-size:80px'>She’s squinting<br>at a light. The light<br>is a newborn baby.</div>"}]
for n, (i, text, _, _) in enumerate(body):
    t0 = tl[i]['t0'] - 0.05
    t1 = tl[body[n + 1][0]]['t0'] - 0.05 if n + 1 < len(body) else DUR + 0.6
    html = text if text.startswith('<div') else f"<p class='n'>{text}</p>"
    if i == 'end':
        html += "<div class='sub' style='margin-top:26px'>@withgod.app · find your verse, link in bio</div>"
    texts.append({'t0': round(t0, 3), 't1': round(t1, 3), 'pos': 'under', 'fi': 0.25, 'fo': 0.25, 'html': html})

DARK = ("radial-gradient(ellipse 62% 30% at 50% 31%, rgba(255,214,150,.10), rgba(255,214,150,0) 72%), "
        "radial-gradient(ellipse 120% 78% at 50% 38%, #2b2f3a 0%, #1c1f28 55%, #0d0f14 100%)")
WARM = ("radial-gradient(ellipse 78% 46% at 50% 31%, rgba(255,226,165,.55), rgba(255,226,165,0) 74%), "
        "radial-gradient(ellipse 130% 85% at 50% 36%, #a8793f 0%, #7d5429 52%, #4a2f16 100%)")


def shot(wall, t0, t1, **kw):
    return {'gallery': {'img': IMG, 'hole': HOLE, 'frame': 40, 'wall': wall}, 't0': t0, 't1': t1, 'cam': cam, **kw}


spec = {'out': str(W / 'reel-silent.mp4'), 'dur': DUR, 'bg': '#0e0b09', 'crf': 23, 'voice': 'voice.wav',
        'snaps': [0.0, 1.5, 2.6] + [round((tl[i]['t0'] + tl[i]['t1']) / 2 + 0.3, 1) for i in ids[1:]] + [round(DUR - 1, 1)],
        'shots': [shot(DARK, 0.0, CUT), shot(WARM, CUT, DUR, fade=1.6)], 'texts': texts}
(W / 'spec.json').write_text(json.dumps(spec, ensure_ascii=False, indent=1))
cover = {'out': str(W / 'cover.mp4'), 'dur': 0.2, 'bg': '#0e0b09', 'snaps': [0.0],
         'shots': [{**shot(WARM, 0, 0.2), 'cam': [[0, *FRAME]]}],
         'texts': [{'t0': 0, 't1': 1, 'fi': 0, 'pos': 'under',
                    'html': "<div class='h1'>The Holy Night</div><div class='sub'>The story behind Correggio’s painting · Luke 2</div>"}]}
(W / 'cover-spec.json').write_text(json.dumps(cover, ensure_ascii=False, indent=1))
print('spec ok', DUR, 's · 밝아지는 순간', CUT)
for i in ids:
    print(f"{i:10} {tl[i]['t0']:6.2f}–{tl[i]['t1']:6.2f}")
