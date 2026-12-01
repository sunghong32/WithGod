"""Mia 3화 「Behind」 음악 — 밤 소파 로파이(72 BPM, 한 마디 3.333초, 57.8초). 1·2화와 같은 악기
(일렉 피아노 gm4·베이스 gm33·드럼·비브라폰 gm11·패드 gm89 — Mia 는 로파이 유지, 사용자 11/25)에 조를 C단조 → E♭장조로 바꾸고
진행·선율을 새로 짜서 다른 밤으로 들리게 한다(1화 A단조, 2화 D단조).

    python3 compose.py events.json   → finish.py 가 swift music.swift 로 렌더(spec 의 "lofi": true 로 고음 깎기·잡음)

장면(초) ↔ 편성:
A 0–19.8 피드를 넘기는 밤 — Cm9 – Fm9 – A♭maj7 – G7sus, 드럼 없이 느린 화음 + 내려가는 한숨 선율(미♭–레–도), 알림처럼 가끔 높은 종 ·
B 19.8–35.3 앱(타자 → 시편 71:5 → 71:17 에 멈춤) — A♭maj7 – Gm7 – Fm7 – E♭maj7 위로 비트가 조용히(첫 마디는 비트 없이) ·
C 35.3–44.6 동틀 녘 하나님께 말함 — 드럼이 빠지고 Fm9 → B♭9sus 만 길게 ·
D 44.6–57.8 아침 햇살 · 금색 시 31:15 · 끝 멘트 — E♭maj9 → A♭maj9 → B♭13sus → E♭maj9 길게, 한숨 선율이 올라가는 미♭–파–솔–시♭ 로.
"""
import json
import sys

BAR, BEAT = 3.333, 0.8333
SW = 0.07
B0, C0, D0, END = 19.8, 35.3, 44.6, 57.8
ev = []


def n(t, d, note, vel, inst='gm4'):
    ev.append({'t': round(t, 3), 'dur': round(d, 3), 'note': note, 'vel': vel, 'inst': inst})


def chord(t, d, notes, vel, inst='gm4', roll=0.025):
    for i, x in enumerate(notes):
        n(t + i * roll, d, x, vel, inst)


def beat(t0, bars, kick=56, rim=42, hat=28):
    for b in range(bars):
        s = t0 + b * BAR
        if s >= C0 - 0.1:
            break
        n(s, 0.2, 36, kick, 'drums'); n(s + 2.5 * BEAT, 0.2, 36, kick - 10, 'drums')
        n(s + BEAT, 0.2, 37, rim, 'drums'); n(s + 3 * BEAT, 0.2, 37, rim, 'drums')
        for k in range(8):
            n(s + k * BEAT / 2 + (SW if k % 2 else 0), 0.1, 42, hat - (8 if k % 2 else 0), 'drums')


# A 피드를 넘기는 밤 (0–19.8): Cm9 – Fm9 – A♭maj7 – G7sus
A = [(36, [55, 58, 62, 63]), (41, [56, 60, 63, 67]), (44, [55, 60, 63, 67]), (43, [55, 60, 62, 65])]
for k in range(7):
    s = k * BAR
    if s >= B0 - 0.2:
        break
    bass, ch = A[k % 4]
    d = min(BAR, B0 - s)
    n(s, d + 0.1, bass, 40); chord(s + 0.05, d - 0.1, ch, 33)
    n(s, d + 0.2, bass + 12, 24, 'gm89')
    n(s + 2.1, 0.4, 87 if k % 2 else 82, 15, 'gm11')  # 알림처럼 가끔 높은 종
for t, d, x in [(0.9, 0.7, 67), (1.6, 0.6, 65), (2.2, 1.0, 63), (4.3, 0.7, 68), (5.0, 0.6, 67), (5.6, 1.2, 65),
                (7.6, 0.7, 67), (8.3, 0.6, 63), (8.9, 1.2, 62), (11.0, 0.7, 67), (11.7, 1.4, 65),
                (14.2, 0.7, 67), (14.9, 0.6, 65), (15.5, 1.2, 63), (17.6, 1.6, 62)]:
    n(t, d, x, 30)
n(B0 - 0.5, 0.6, 31, 30, 'gm33')

# B 앱 (19.8–35.3): A♭maj7 – Gm7 – Fm7 – E♭maj7 위로 비트가 조용히
CH = [(32, [55, 60, 63, 67]), (31, [53, 58, 62, 65]), (29, [51, 56, 60, 63]), (27, [55, 58, 62, 65])]
bars_b = int((C0 - B0) / BAR) + 1
for k in range(bars_b):
    s = B0 + k * BAR
    if s >= C0 - 0.1:
        break
    bass, ch = CH[k % 4]
    chord(s + 0.03, 1.5, ch, 38); chord(s + 2.5 * BEAT + 0.03, 0.8, [x + 12 if x < 60 else x for x in ch[1:]], 28)
    n(s, 0.8, bass + 12, 64, 'gm33'); n(s + 2.5 * BEAT, 0.4, bass + 19, 52, 'gm33'); n(s + 3.5 * BEAT, 0.3, bass + 24, 44, 'gm33')
    n(s, BAR, bass + 36, 20, 'gm89')
beat(B0 + BAR, bars_b - 1)  # 첫 마디(타자 시작)는 비트 없이
MOTIF = [[(1.7, 0.4, 72), (2.1, 0.4, 74), (2.5, 1.1, 75)], [(1.7, 0.4, 74), (2.1, 1.3, 70)],
         [(1.7, 0.4, 72), (2.1, 0.4, 70), (2.5, 1.1, 68)], [(1.7, 0.5, 70), (2.2, 1.2, 74)]]
for k in range(bars_b):
    if B0 + k * BAR >= C0 - 0.5:
        break
    for t, d, x in MOTIF[k % 4]:
        n(B0 + k * BAR + t, d, x, 36 if k < 4 else 32, 'gm11')

# C 동틀 녘 하나님께 말함 (35.3–44.6): 드럼이 빠지고 Fm9 – B♭9sus 만 길게
for s, bass, ch, d in [(C0, 29, [56, 60, 63, 67], 4.6), (C0 + 4.6, 34, [56, 58, 60, 63], 4.7)]:
    n(s, d, bass + 12, 50, 'gm33'); chord(s + 0.05, d - 0.1, ch, 33, roll=0.06); n(s, d + 0.1, bass + 36, 22, 'gm89')
for t, d, x in [(1.0, 0.6, 72), (1.7, 1.8, 70), (5.6, 0.6, 70), (6.3, 2.2, 68)]:
    n(C0 + t, d, x, 30, 'gm11')

# D 아침 · 금색 말씀 · 끝 (44.6–57.8): E♭maj9 → A♭maj9 → B♭13sus → E♭maj9, 올라가는 미♭–파–솔–시♭
n(D0, 2.6, 39, 54, 'gm33'); chord(D0 + 0.05, 2.5, [55, 58, 62, 65, 70], 38, roll=0.05); n(D0, 2.7, 63, 26, 'gm89')
n(D0 + 2.65, 2.6, 32, 52, 'gm33'); chord(D0 + 2.7, 2.5, [55, 58, 60, 63, 67], 36, roll=0.05)
n(D0 + 5.3, 2.0, 34, 50, 'gm33'); chord(D0 + 5.35, 1.9, [56, 60, 62, 63, 67], 34, roll=0.05)
n(D0 + 7.35, END - D0 - 7.35 + 0.6, 27, 54, 'gm33'); n(D0 + 7.35, END - D0 - 7.35 + 0.6, 39, 46, 'gm33')
chord(D0 + 7.4, END - D0 - 7.4 + 0.5, [55, 58, 62, 65, 70], 36, roll=0.07); n(D0 + 7.35, END - D0 - 7.2, 63, 28, 'gm89')
for k in range(2):  # 하이햇만 아주 작게
    s = D0 + k * BAR
    for j in range(8):
        if s + j * BEAT / 2 < D0 + 6.8:
            n(s + j * BEAT / 2 + (SW if j % 2 else 0), 0.1, 42, 19 - (6 if j % 2 else 0), 'drums')
for t, d, x in [(0.8, 0.6, 63), (1.4, 0.6, 65), (2.0, 1.2, 67), (3.4, 0.6, 67), (4.0, 0.6, 68), (4.6, 1.2, 70),
                (6.0, 0.6, 70), (6.6, 0.6, 72), (7.4, 3.4, 74)]:
    n(D0 + t, d, x, 34, 'gm11')

song = {'reverb': 'mediumRoom', 'wet': 22,
        'mix': {'drums': {'vol': 0.6, 'dry': True}, 'gm33': {'vol': 0.75, 'dry': True}, 'gm4': {'vol': 0.95},
                'gm11': {'vol': 0.55}, 'gm89': {'vol': 0.45}},
        'events': sorted(ev, key=lambda e: e['t'])}
json.dump(song, open(sys.argv[1], 'w'))
print(len(ev), 'events')
