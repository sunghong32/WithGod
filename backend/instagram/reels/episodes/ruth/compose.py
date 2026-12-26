"""룻 릴스 음악(66초) — 찬송가 DENNIS(「Blest Be the Tie That Binds」) 한 곡을 처음부터 끝까지 같은 빠르기·같은 조로,
장면 따라 편성만 바꾼다. 사용: python3 compose.py <dennis.abc> events.json   (뱅크 GeneralUser GS)

곡: DENNIS — Hans Georg Nägeli 선율(1828년 무렵, Lowell Mason 이 1845년 『The Psaltery』에 실어 퍼짐, 퍼블릭 도메인), 가사 John Fawcett(1782). 악보는 Open Hymnal Project 의 ABC
(OpenHymnal2026.11.abc, X:244)를 여기서 바로 읽는다(기억으로 쓰지 않음). 4성부 편곡은 Donna Snell — 2010-11-10 퍼블릭 도메인으로
내놓았다고 그 파일에 적혀 있다. 사장조, 3/4, 늘임표는 쓰지 않는다(같은 빠르기).
왜 이 곡: "Blest be the tie that binds" — 끊어지지 않는 사랑의 줄, 4절 "When we asunder part, it gives us inward pain" —
헤어지라는 말을 듣고도 나오미를 떠나지 않은 룻. 장조라 「성스럽되 어둡지 않게」를 지키기 쉽다.

4분음표 = 0.75초(80) 하나로 끝까지. 못갖춘마디를 빼고 마디 머리에서 시작 — 마디 머리는 0초부터 2.25초 간격.
한 절 = 13마디, 두 절 + 마지막 줄 되풀이(3마디) = 29마디. 편성 바꿈과 그림 컷은 마디 머리에서만. 스윙·당김음 없음.
악기(사용자 11/26 "그때그때 잘 어울리는 악기를 조합해서"): 선율 = 클라리넷(두 여인의 길, 따뜻한 목소리 같은 소리 — 앞 편들의
플루트·오보에와 다르게), 길·밭 = 어쿠스틱 기타(밭에서는 베이스·브러시), 끌어안음 = 첼로, 빈손 = 현악 + 하프, 절정 = 현악 4성부 + 하프.

  시각(초)       장면                          마디      편성
  0.0–15.75    훅 · 모압을 떠나는 길             1~7      클라리넷 선율(여리게) + 기타 4분음 + 옅은 현악
  15.75–22.5   룻이 나오미를 끌어안음             8~10     클라리넷 + 첼로(테너 성부) + 기타 + 현악, 따뜻하게
  22.5–29.25   베들레헴 성문 "empty"            11~13    선율이 빠지고 긴 현악 화음 + 마디마다 하프 한 음(원래 높이)
  29.25–42.75  보리밭 · 보아스(밝아지는 순간)      14~19    클라리넷이 돌아오고 기타 8분음 + 베이스 + 브러시(박 위에만)
  42.75–47.25  저녁, 보리를 안고 돌아옴           20~21    드럼이 빠지고 클라리넷 + 기타 + 베이스 + 현악
  47.25–54.0   금색 룻기 2:20                  22~24    바이올린이 선율을 겹치고 현악 4성부 + 하프 — 절정
  54.0–66.0    아기 · 끝                       25~29    같은 편성, 마지막 줄 되풀이, 사장조 화음(63.0~)을 끝까지
"""
import json
import re
import sys

Q, DUR, BARS = 0.75, 66.0, 29
BASE = {'C': 60, 'D': 62, 'E': 64, 'F': 66, 'G': 67, 'A': 69, 'B': 71}     # 사장조: F = F♯
NAMES = {'S1V1': 'S', 'S1V2': 'A', 'S2V1': 'T', 'S2V2': 'B'}
raw = {k: [] for k in 'SATB'}
for line in open(sys.argv[1]).read().splitlines():
    m = re.match(r'\[V: (S\dV\d)\]\s*(.*)', line)
    if not m:
        continue
    body = re.sub(r'\[Q:[^\]]*\]|![^!]*!|[()]', '', m.group(2))
    for acc, letter, octs, ln in re.findall(r"([\^_=]?)([A-Ga-g])([,']*)(\d*/?\d*)", body):
        a, _, b = ln.partition('/')
        d = float(a or 1) / (float(b or 2) if '/' in ln else 1)
        n = BASE[letter.upper()] + (12 if letter.islower() else 0) - 12 * octs.count(',') + 12 * octs.count("'")
        if acc:
            assert acc + letter == '=F', acc + letter       # 이 악보의 임시표는 F♮ 하나뿐
            n -= 1
        raw[NAMES[m.group(1)]].append((d, n))
V = {}
for v, notes in raw.items():
    assert sum(d for d, _ in notes) == 39, (v, sum(d for d, _ in notes))
    stanza, p = [], -1.0                                    # 못갖춘마디 = -1박
    for d, n in notes:
        stanza.append((p, d, n))
        p += d
    tag = [x for x in stanza if x[0] >= 29.0]               # "Is like to that above"(못갖춘마디부터)
    V[v] = ([x for x in stanza if x[0] >= 0] + [(p + 39, d, n) for p, d, n in stanza]
            + [(p + 39 + 9, d, n) for p, d, n in tag if p + 48 >= 77])
    V[v] = sorted(x for x in V[v])
    q = 0.0
    for p, d, n in V[v]:                                    # 빈틈·겹침이 없어야 한다
        assert abs(p - q) < 1e-6, (v, p, q)
        q = p + d
    assert q == 86.0, (v, q)
END = (BARS - 1) * 3
HOLD = DUR - END * Q + 0.4
ev = []


def note(p, beats, n, vel, inst):
    dur = HOLD if p >= END else beats * Q
    ev.append({'t': round(p * Q, 3), 'dur': round(dur, 3), 'note': n, 'vel': int(vel), 'inst': inst})


def rng(b0, b1):
    return (b0 - 1) * 3, b1 * 3


def part(v, b0, b1, vel, inst, shift=0, legato=0.98):
    a, z = rng(b0, b1)
    for p, d, n in V[v]:
        if a <= p < z:
            note(p, d * legato, n + shift, vel + (4 if p % 3 == 0 else 0), inst)


def at(v, pos):
    return next(n for p, d, n in V[v] if p <= pos < p + d)


def guitar(b0, b1, vel, step):
    a, z = rng(b0, b1)
    p, k = float(a), 0
    while p < min(z, END):
        if p % 3 == 0:
            k = 0
        note(p, step * 2.2, at('BTAT'[k % 4], p), vel + (6 if k == 0 else 0), 'gm25')
        p += step
        k += 1
    if z > END:
        for v in 'BTA':
            note(END, 3, at(v, END), vel, 'gm25')


def strings(b0, b1, vel, voices):
    a, z = rng(b0, b1)
    for v in voices:
        segs = []
        for p, d, n in V[v]:
            if a <= p < z:
                if segs and segs[-1][2] == n and p != END:
                    segs[-1][1] += d
                else:
                    segs.append([p, d, n])
        for p, d, n in segs:
            note(p, min(d, z - p) + 0.06, n, vel, 'gm48')


def harp(b0, b1, vel, roll=True):
    for b in range(b0, b1 + 1):
        p = (b - 1) * 3
        for i, v in enumerate('BTA' if roll else 'A'):
            note(p + i * 0.5 if p < END else p, 3 - i * 0.5, at(v, p), vel - 2 * i, 'gm46')


def brushes(b0, b1, vel):
    for p in range(*rng(b0, b1)):
        note(p, 0.4, 36 if p % 3 == 0 else 38, vel if p % 3 == 0 else vel - 10, 'drums40')


part('S', 1, 7, 50, 'gm71'); guitar(1, 7, 42, 1.0); strings(1, 7, 30, 'AT')
part('S', 8, 10, 56, 'gm71'); part('T', 8, 10, 46, 'gm42'); guitar(8, 10, 44, 1.0); strings(8, 10, 36, 'AT')
strings(11, 13, 38, 'ATB'); harp(11, 13, 40, roll=False)
part('S', 14, 19, 60, 'gm71'); guitar(14, 19, 50, 0.5); part('B', 14, 19, 48, 'gm32', legato=0.95)
brushes(14, 19, 40); strings(14, 19, 30, 'AT')
part('S', 20, 21, 56, 'gm71'); guitar(20, 21, 46, 0.5); part('B', 20, 21, 44, 'gm32', legato=0.95); strings(20, 21, 34, 'AT')
part('S', 22, 29, 60, 'gm71'); strings(22, 29, 42, 'SATB'); harp(22, 29, 42); guitar(22, 29, 42, 1.0)
part('B', 22, 29, 44, 'gm32', legato=0.95)

song = {'bank': 'gu', 'reverb': 'largeHall', 'wet': 20,
        'mix': {'gm71': {'vol': 0.8}, 'gm25': {'vol': 0.5}, 'gm48': {'vol': 0.5}, 'gm46': {'vol': 0.8},
                'gm42': {'vol': 1.0}, 'gm32': {'vol': 1.3}, 'drums40': {'vol': 3.0}},
        'events': sorted(ev, key=lambda e: e['t'])}
json.dump(song, open(sys.argv[2], 'w'))
print(len(ev), 'events, end', max(e['t'] + e['dur'] for e in ev), {v: (min(n for *_, n in V[v]), max(n for *_, n in V[v])) for v in V})
