"""나사렛에서 베들레헴까지 릴스 음악 — 성탄 찬송 「Lobt Gott, ihr Christen, allzugleich」 한 곡을 처음부터 끝까지 같은 빠르기·같은 조(사장조)로.
사용: python3 compose.py events.json        (뱅크 GeneralUser GS)

곡: LOBT GOTT, IHR CHRISTEN — 선율 Nikolaus Herman(1554), 가사 Herman. 미국 퍼블릭 도메인.
선율·화음은 J. S. Bach 4성부 코랄 BWV 375(371 Chorales, 퍼블릭 도메인)를 music21 코퍼스(bach/bwv375)에서 그대로 옮겼다(기억으로 쓰지 않음).
사장조 4/4, 못갖춘마디 1박 — 다섯 줄, 줄마다 4분음표 8개(늘임표에서 줄이 끝난다), 한 절 40박.
가사(Herman 1554, 2절): "Er kommt aus seines Vaters Schoß und wird ein Kindlein klein, er liegt dort elend, nackt und bloß in einem Krippelein"
— 아버지 품을 떠나 작은 아기가 되어 구유에 누우신다. 베들레헴에서 태어나신 이야기와 맞다(자막에는 가사를 띄우지 않는다 — 그 시절 생활 편).

편성(사용자 11/26 "그때그때 잘 어울리는 악기를 조합해서") — 「길 위의 이야기」라 README 본보기대로 스틸 기타 아르페지오 + 베이스 + 브러시 드럼(걷는 발걸음),
선율은 들판·목자의 악기 플루트(gm73)가 맡아 찬송가가 또렷이 들리게. 끝 쪽 현악(gm48)이 받친다. 드럼은 박 위에만(킥 1박 · 스네어 3박 · 하이햇 8분음).
크기는 「선율 > 기타 > 베이스 > 드럼 > 패드」. 첫 장면부터 옅은 현악 받침(REVIEW F-음악 「성스럽되 어둡지 않게」), 선율·베이스를 옥타브 아래로 내리지 않는다.

장면 ↔ 편성 (한 줄 = 8박 = 5.714초, 바꿈은 줄 경계 또는 마디 경계(줄 안 1·5박)에서만 — 장면 바꿈 시각과 같게):
  줄 1(0.00)  돌길의 마리아·요셉 → 칙령      플루트 선율 + 기타 아르페지오 + 아주 옅은 현악 받침
  줄 2(5.71)  칙령 · 요셉 집안은 베들레헴     + 베이스
  줄 3(11.43) 지도 — 두 길이 그려짐          + 브러시 드럼(걷기 시작)
  줄 4(17.14) 지도 — 하루 점 1~4 · 베들레헴    걷는 편성 그대로(둘째 마디부터 오르막)
  줄 4 둘째 마디(20.71)~줄 5 첫 마디 마지막 오르막   + 현악 알토·테너(오르며 커짐)
  줄 5 둘째 마디(26.43)~2절 줄 1 언덕 위 작은 베들레헴 도착   드럼 빠짐, 기타 + 플루트만(도착의 숨 고르기)
  2절 줄 2(34.29) 미가의 예언 → "God was keeping a promise"(전환점)  선율이 플루트 + 현악 소프라노로 함께, 현악 4성부 — 온전히 풀림
  2절 줄 3(40.00) 해산할 날 · "Her son was Jesus."   전체(드럼 돌아옴, 부드럽게)
  2절 줄 4(45.71) 지도 · 금색 시편 121:8         전체 절정
  2절 줄 5(51.43) 끝 멘트                     조금 여리게, 마지막 화음을 길게(드럼은 첫 박만 + 라이드 한 번)
"""
import json
import sys

Q = 60 / 84            # 4분음표(초) — 한 줄 8박 = 5.714초, 걷는 빠르기
LINE = 8 * Q
# 바흐 BWV 375 — (절 안 4분음 위치, 길이, MIDI). 0박이 못갖춘마디(마디 첫 박 = 1·5·9…).
SOP = [(0, 1, 67), (1, 1, 74), (2, 1, 74), (3, 1, 74), (4, 1, 74), (5, 1, 76), (6, .5, 74), (6.5, .5, 72), (7, 1, 71),
       (8, 1, 69), (9, .5, 71), (9.5, .5, 73), (10, 1, 74), (11, 1, 74), (12, 1, 73), (13, 2, 74),
       (16, 1, 74), (17, 1, 74), (18, 1, 74), (19, .5, 74), (19.5, .5, 72), (20, .5, 71), (20.5, .5, 72), (21, .5, 74),
       (21.5, .5, 72), (22, 1, 71), (23, 1, 69),
       (24, 1, 74), (25, 1, 72), (26, 1, 71), (27, 1, 69), (28, 1, 69), (29, .5, 67), (29.5, .5, 69), (30, .5, 71),
       (30.5, .5, 72), (31, 1, 74),
       (32, 1, 74), (33, 1, 72), (34, 1, 71), (35, 1, 71), (36, 1, 69), (37, 3, 67)]
ALT = [(0, 1, 62), (1, .5, 62), (1.5, .5, 64), (2, 1, 66), (3, 1, 67), (4, .5, 67), (4.5, .5, 65), (5, .5, 64), (5.5, .5, 67),
       (6, 1, 66), (7, 1, 67), (8, 1, 69), (9, 1, 67), (10, 1, 66), (11, 1, 64), (12, 1, 64), (13, 3, 62),
       (16, 1, 66), (17, 1, 67), (18, 1, 66), (19, .5, 67), (19.5, .5, 69), (20, .5, 71), (20.5, .5, 69), (21, 1, 67),
       (22, .5, 67), (22.5, .25, 66), (22.75, .25, 64), (23, 1, 66),
       (24, 1, 66), (25, 1, 67), (26, .5, 67), (26.5, .5, 66), (27, 1, 64), (28, 1, 66), (29, 1, 67), (30, 1, 66), (31, 1, 65),
       (32, 1, 64), (33, .5, 64), (33.5, .5, 66), (34, .5, 67), (34.5, .5, 66), (35, 1, 64), (36, 1, 66), (37, 3, 62)]
TEN = [(0, 1, 59), (1, 1, 57), (2, .5, 57), (2.5, .25, 59), (2.75, .25, 60), (3, .5, 59), (3.5, .5, 57), (4, 1, 55), (5, 1, 55),
       (6, 1, 62), (7, 1, 62), (8, 1, 62), (9, 1, 55), (10, .5, 62), (10.5, .5, 61), (11, .5, 59), (11.5, .5, 64),
       (12, .5, 69), (12.5, .5, 67), (13, 3, 66),
       (16, .5, 62), (16.5, .5, 60), (17, .5, 59), (17.5, .5, 60), (18, .5, 62), (18.5, .5, 60), (19, .5, 59), (19.5, .5, 60),
       (20, 1, 62), (21, 1, 62), (22, 1, 64), (23, 1, 57),
       (24, .5, 59), (24.5, .5, 57), (25, .5, 55), (25.5, .5, 57), (26, .5, 59), (26.5, .5, 62), (27, 1, 64), (28, 1, 62),
       (29, 1, 62), (30, 1, 60), (31, 1, 59),
       (32, 1, 59), (33, .5, 60), (33.5, .5, 62), (34, 1, 64), (35, .5, 64), (35.5, .5, 60), (36, .5, 57), (36.5, .25, 59),
       (36.75, .25, 60), (37, 3, 59)]
BAS = [(0, 1, 55), (1, 1, 54), (2, 1, 50), (3, .5, 55), (3.5, .5, 57), (4, .5, 59), (4.5, .5, 55), (5, 1, 60), (6, 1, 62),
       (7, 1, 55), (8, 1, 54), (9, 1, 52), (10, .5, 59), (10.5, .5, 57), (11, 1, 55), (12, 1, 57), (13, 3, 50),
       (16, 1, 50), (17, .5, 55), (17.5, .5, 57), (18, .5, 59), (18.5, .5, 57), (19, 1, 55), (20, .5, 55), (20.5, .5, 57),
       (21, 1, 59), (22, 1, 60), (23, 1, 62),
       (24, 1, 59), (25, 1, 52), (26, .5, 52), (26.5, .5, 50), (27, .5, 48), (27.5, .5, 45), (28, .5, 50), (28.5, .5, 60),
       (29, 1, 59), (30, 1, 57), (31, 1, 56),
       (32, 1, 44), (33, 1, 45), (34, .5, 52), (34.5, .5, 50), (35, .5, 48), (35.5, .5, 45), (36, 1, 50), (37, 3, 43)]
PLAN = ["walk0", "walk1", "walk2", ("walk2", "climb"), ("climb", "arrive"), "arrive", "promise", "full", "peak", "end"]   # 줄마다(위 표) — 둘이면 5박(둘째 마디)에서 바꿈
LAST_HOLD = 4.6
SPLIT = 5                # 줄 안 둘째 마디 첫 박
RANGE = (0, 8)           # 지금 쓰는 줄 안 구간 [lo, hi) — 그 구간에서 시작하는 음만 낸다
ev = []
T0 = 0.0


def note(t, dur, n, vel, inst):
    pos = (t - T0) / Q
    if not (RANGE[0] - 1e-6 <= pos < RANGE[1] - 1e-6):
        return
    ev.append({'t': round(t, 3), 'dur': round(dur, 3), 'note': n, 'vel': max(1, min(127, int(vel))), 'inst': inst})


def notes(voice, line):
    """그 줄(0~4)의 음 — 줄 안 위치로."""
    a, b = line * 8, line * 8 + 8
    return [(p - a, d, n) for p, d, n in voice if a <= p < b]


def at(voice, line, pos):
    for p, d, n in notes(voice, line):
        if p <= pos < p + d:
            return n
    return notes(voice, line)[-1][2]


def part(t0, voice, line, vel, inst, last=False, legato=1.0, shift=0):
    for p, d, n in notes(voice, line):
        dur = LAST_HOLD if last and p >= 5 else d * Q * legato
        note(t0 + p * Q, dur, n + shift, vel + (4 if p in (1, 5) else 0), inst)


def guitar(t0, line, vel, last=False):
    """스틸 기타 — 8분음마다 한 음: 베이스 · 테너 · 알토 · 테너(그 자리 바흐 성부의 음), 박 위에만 고르게."""
    order = (BAS, TEN, ALT, TEN)
    for k in range(16):
        pos = k * 0.5
        if last and pos >= 5:
            if pos == 5:
                for i, v in enumerate((BAS, TEN, ALT)):
                    n = at(v, line, pos)
                    note(t0 + pos * Q + 0.06 * i, LAST_HOLD, n - (12 if v is BAS and n > 52 else 0), vel, 'gm25')
            continue
        v = order[k % 4]
        n = at(v, line, pos)
        if v is BAS and n > 52:
            n -= 12
        note(t0 + pos * Q, Q * 1.6, n, vel + (5 if k % 4 == 0 else 0), 'gm25')


def bass(t0, line, vel, last=False):
    """베이스 기타 — 박마다 바흐 베이스 음을 한 옥타브 아래(전기 베이스 음역, 원래 옥타브 기준으로는 그대로의 선)."""
    for p in range(8):
        if last and p > 5:
            break
        n = at(BAS, line, p) - 12
        note(t0 + p * Q, LAST_HOLD if last and p == 5 else Q * 0.92, n, vel + (6 if p in (1, 5) else 0), 'gm33')


def drums(t0, vel, last=False):
    K = 'drums40'
    for b in range(8):
        tt = t0 + b * Q
        if last and b > 5:
            break
        if b in (1, 5):
            note(tt, 0.2, 36, vel, K)
        if b in (3, 7):
            note(tt, 0.2, 38, vel - 8, K)
        if last and b == 5:
            note(tt, 2.5, 51, vel - 10, K)
            break
        for h in (0, 0.5):
            note(tt + h * Q, 0.1, 42, vel - (16 if h else 10), K)


def pad(t0, line, vel, voices=(ALT, TEN), last=False):
    for v in voices:
        part(t0, v, line, vel, 'gm48', last=last, legato=1.02)


def play(i, style, t0, line, last):
    if style == "walk0":
        part(t0, SOP, line, 56, 'gm73', legato=0.96)
        guitar(t0, line, 44)
        note(t0, LINE, at(BAS, line, 1), 26, 'gm48')                 # 아주 옅은 받침(긴 음 하나)
    elif style == "walk1":
        part(t0, SOP, line, 58, 'gm73', legato=0.96)
        guitar(t0, line, 46)
        bass(t0, line, 50)
        pad(t0, line, 24, voices=(ALT,))
    elif style == "walk2":
        part(t0, SOP, line, 60, 'gm73', legato=0.96)
        guitar(t0, line, 48)
        bass(t0, line, 52)
        drums(t0, 46)
        pad(t0, line, 24, voices=(ALT,))
    elif style == "climb":
        part(t0, SOP, line, 64, 'gm73', legato=0.96)
        guitar(t0, line, 50)
        bass(t0, line, 54)
        drums(t0, 50)
        pad(t0, line, 34)
    elif style == "arrive":
        part(t0, SOP, line, 56, 'gm73', legato=0.98)
        guitar(t0, line, 42)
        pad(t0, line, 24, voices=(ALT,))
    elif style == "promise":
        part(t0, SOP, line, 60, 'gm73', legato=0.98)
        part(t0, SOP, line, 40, 'gm48', legato=1.02)
        pad(t0, line, 38, voices=(ALT, TEN, BAS))
        guitar(t0, line, 44)
        bass(t0, line, 48)
    elif style in ("full", "peak", "end"):
        k = {"full": 0, "peak": 6, "end": -2}[style]
        part(t0, SOP, line, 62 + k, 'gm73', last=last, legato=0.98)
        part(t0, SOP, line, 42 + k, 'gm48', last=last, legato=1.02)
        pad(t0, line, 38 + k, voices=(ALT, TEN, BAS), last=last)
        guitar(t0, line, 46 + k, last=last)
        bass(t0, line, 50 + k, last=last)
        drums(t0, 44 + k, last=last)


for i, st in enumerate(PLAN):
    t0, line, last = i * LINE, i % 5, i == len(PLAN) - 1
    T0 = t0
    segs = [(st, (0, 8))] if isinstance(st, str) else [(st[0], (0, SPLIT)), (st[1], (SPLIT, 8))]
    for style, rng in segs:
        RANGE = rng
        play(i, style, t0, line, last)

song = {'bank': 'gu', 'reverb': 'mediumHall', 'wet': 22,
        'mix': {'gm73': {'vol': 0.8}, 'gm25': {'vol': 0.29}, 'gm33': {'vol': 0.6, 'dry': True},
                'drums40': {'vol': 0.8, 'dry': True}, 'gm48': {'vol': 0.37}},
        'events': sorted(ev, key=lambda e: e['t'])}
for x in song['events']:
    if x['inst'].startswith('drums'):
        x['vel'] = min(127, x['vel'] + 12)
json.dump(song, open(sys.argv[1], 'w'))
end = max(e['t'] + e['dur'] for e in ev)
print(len(ev), 'events, last note ends', round(end, 2), '· 줄 길이', round(LINE, 3))
