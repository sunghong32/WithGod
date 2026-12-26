"""GLORIA 선율(Open Hymnal ABC 의 소프라노 성부) + 우리가 붙인 화성 → 줄 단위 S·A·T·B 표(gloria.json).
사용: python3 abc2json.py gloria.abc gloria.json

선율: 프랑스 캐럴 「Les anges dans nos campagnes」의 전통 선율 GLORIA(퍼블릭 도메인). Open Hymnal Project ABC(OpenHymnal2026.11.abc X:57)의
소프라노(S1V1)만 읽는다 — 그 파일의 알토·테너·베이스는 Edward S. Barnes 편곡(1937 출판, 검토 12/19 — 미국 PD 기준 1930년 이전을 넘음)이라 쓰지 않는다.
화성(A·T·B)은 아래 CHORDS(박마다 화음)로 우리가 직접 붙인다: 베이스 = 근음(또는 지정음) F2~E3, 테너·알토 = 화음 구성음 중 앞 음에 가장 가까운 것.
조는 바장조(B♭), 이 곡엔 임시표 없음(있으면 멈춤). 줄: 1절 두 줄(4마디씩) + 후렴 두 번(6마디·7마디 — 후렴 되풀이는 우리 편곡).
"""
import json, re, sys
src = open(sys.argv[1]).read()
BASE = {'C': 60, 'D': 62, 'E': 64, 'F': 65, 'G': 67, 'A': 69, 'B': 70}   # 바장조: B = B♭
bars = []
for line in src.splitlines():
    m = re.match(r'\[V: S1V1\]\s*(.*)', line)
    if not m:
        continue
    body = re.sub(r'\[Q:[^\]]*\]', '', m.group(1))
    body = re.sub(r'![^!]*!', '', body).replace('(', '').replace(')', '').replace('|]', '|')
    for bar in body.split('|'):
        if not bar.strip():
            continue
        notes = []
        for acc, letter, octs, ln in re.findall(r"([\^_=]?)([A-Ga-gzx])([,']*)(\d*/?\d*)", bar):
            if acc:
                sys.exit('임시표가 있다: ' + bar)
            if ln == '':
                d = 1.0
            elif ln == '/':
                d = 0.5
            elif '/' in ln:
                a, b = ln.split('/')
                d = (float(a) if a else 1.0) / (float(b) if b else 2.0)
            else:
                d = float(ln)
            n = None if letter in 'zx' else BASE[letter.upper()] + (12 if letter.islower() else 0) - 12 * octs.count(',') + 12 * octs.count("'")
            notes.append((d, n))
        assert abs(sum(d for d, _ in notes) - 4) < 1e-6, bar
        bars.append(notes)
assert len(bars) == 21, len(bars)

# 박마다 화음(우리 화성). "F/C" = 베이스 C. 후렴 9~14마디와 15~20마디는 같은 선율.
CH = {'F': (65, 69, 72), 'C': (60, 64, 67), 'C7': (60, 64, 67, 70), 'Bb': (70, 62, 65), 'Gm': (67, 70, 62), 'Dm': (62, 65, 69)}
VERSE = [['F', 'F', 'F', 'F'], ['C7', 'C7', 'F', 'F'], ['F', 'C', 'F', 'Dm'], ['F/C', 'C7', 'F', 'F']]
REFR = [['F', 'F', 'Bb', 'Bb'], ['Gm', 'Gm', 'C', 'C'], ['F', 'F', 'Bb', 'Bb'], ['C', 'C', 'C7', 'C7']]
CHORDS = VERSE + VERSE + REFR + [['F', 'C', 'F', 'Bb'], ['F/C', 'F/C', 'C', 'C']] + REFR + [['F', 'C', 'F', 'Bb'], ['F/C', 'F/C', 'C7', 'C7'], ['F', 'F', 'F', 'F']]
assert len(CHORDS) == 21


def pcs(name):
    return {n % 12 for n in CH[name.split('/')[0]]}


def nearest(cands, prev):
    return min(cands, key=lambda n: (abs(n - prev), n))


def sop_at(k, beat):
    p = 0.0
    for d, n in bars[k]:
        if p <= beat < p + d and n is not None:
            return n
        p += d
    return 72


voices = {'A': [], 'T': [], 'B': []}
pa, pt = 65, 57
for k in range(21):
    for beat in range(4):
        name = CHORDS[k][beat]
        root, _, slash = name.partition('/')
        pc = pcs(name)
        bnote = {'F': 41, 'C': 48, 'Bb': 46, 'Gm': 43, 'Dm': 50, 'C7': 48}[slash or root] if slash != 'C' else 48
        s = sop_at(k, beat)
        t = nearest([n for n in range(53, 65) if n % 12 in pc and n < s], pt)
        a = nearest([n for n in range(max(t + 1, 58), s) if n % 12 in pc], pa) if any(n % 12 in pc for n in range(max(t + 1, 58), s)) else t
        pa, pt = a, t
        for v, n in (('A', a), ('T', t), ('B', bnote)):
            voices[v].append((k, beat, n))

LINES = [(0, 4, 'Angels we have heard on high / sweetly singing o’er the plains'),
         (4, 8, 'And the mountains in reply / echoing their joyous strains'),
         (8, 14, 'Gloria in excelsis Deo (1)'),
         (14, 21, 'Gloria in excelsis Deo (2)')]
out = {'source': "Melody: tune GLORIA (French carol 'Les anges dans nos campagnes'), public domain, read from the soprano of Open Hymnal Project "
                 "OpenHymnal2026.11.abc X:57. Harmony (alto, tenor, bass): our own, beat by beat in abc2json.py (the Barnes 1937 setting is not used).",
       'key': 'F major', 'time': '4/4', 'lines': []}
for a, b, text in LINES:
    ln = {'text': text, 'bars': b - a, 'S': []}
    p = 0.0
    for k in range(a, b):
        for d, n in bars[k]:
            if n is not None:
                ln['S'].append([p, d, n])
            p += d
    for v in 'ATB':
        ev = []
        for k, beat, n in voices[v]:
            if not (a <= k < b):
                continue
            pos = (k - a) * 4 + beat
            if ev and ev[-1][2] == n and abs(ev[-1][0] + ev[-1][1] - pos) < 1e-6:
                ev[-1][1] += 1.0
            else:
                ev.append([float(pos), 1.0, n])
        ln[v] = ev
    out['lines'].append(ln)
json.dump(out, open(sys.argv[2], 'w'), indent=0)
print('ok', [(l['text'][:12], l['bars'], len(l['S']), len(l['A']), len(l['T']), len(l['B'])) for l in out['lines']])
