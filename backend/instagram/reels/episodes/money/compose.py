"""Mia 4화 「$38」 음악 — 밤 부엌 로파이(72 BPM, 한 마디 3.333초, 62.5초). 1~3화와 같은 악기
(일렉 피아노 gm4·베이스 gm33·드럼·비브라폰 gm11·패드 gm89 — Mia 는 로파이 유지, 사용자 11/25)에 조를 F단조 → A♭장조로 바꾸고
진행·선율을 새로 짜서 다른 밤으로 들리게 한다(1화 A단조, 2화 D단조, 3화 C단조 → E♭장조).

    python3 compose.py events.json   → finish.py 가 swift music.swift 로 렌더(spec 의 "lofi": true 로 고음 깎기·잡음)

장면(초) ↔ 편성:
A 0–19.8 마트 계산대 · 밤 식탁 청구서 — Fm9 – D♭maj7 – B♭m9 – C7sus, 드럼 없이 느린 화음 + 비브라폰이 같은 두 음(도–라♭)을
  되풀이(계산을 또 하고 또 하듯) ·
B 19.8–36.8 앱(타자 → 이사야 33:6 → 풀이에 멈춤) — D♭maj7 – Cm7 – B♭m7 – A♭maj7 위로 비트가 조용히(첫 마디는 비트 없이) ·
C 36.8–45.3 아침 햇빛(전환점) — 드럼이 빠지고 A♭장조로: A♭maj9 – D♭maj9 긴 화음, 되풀이하던 두 음이 위로 풀려 나감 ·
D 45.3–62.5 쪽지 · 금색 마 6:34 · 끝 멘트 — A♭maj9 → Fm9 → D♭maj9 → E♭13sus → A♭maj9 길게, 하이햇만 아주 작게(앞 두 마디).
"""
import json
import sys

BAR, BEAT = 3.333, 0.8333
SW = 0.07
B0, C0, D0, END = 19.8, 36.8, 45.3, 62.5
ev = []


def n(t, d, note, vel, inst='gm4'):
    ev.append({'t': round(t, 3), 'dur': round(d, 3), 'note': note, 'vel': vel, 'inst': inst})


def chord(t, d, notes, vel, inst='gm4', roll=0.025):
    for i, x in enumerate(notes):
        n(t + i * roll, d, x, vel, inst)


def beat(t0, t_end, kick=54, rim=40, hat=27):
    s = t0
    while s < t_end - 0.1:
        n(s, 0.2, 36, kick, 'drums'); n(s + 2.5 * BEAT, 0.2, 36, kick - 10, 'drums')
        n(s + BEAT, 0.2, 37, rim, 'drums'); n(s + 3 * BEAT, 0.2, 37, rim, 'drums')
        for k in range(8):
            if s + k * BEAT / 2 < t_end - 0.1:
                n(s + k * BEAT / 2 + (SW if k % 2 else 0), 0.1, 42, hat - (8 if k % 2 else 0), 'drums')
        s += BAR


# A 밤 (0–19.8): Fm9 – D♭maj7 – B♭m9 – C7sus
A = [(41, [56, 60, 63, 67]), (37, [56, 60, 65, 68]), (46, [56, 60, 61, 65]), (48, [55, 58, 60, 65])]
k = 0
while k * BAR < B0 - 0.2:
    s = k * BAR
    bass, ch = A[k % 4]
    d = min(BAR, B0 - s)
    n(s, d + 0.1, bass, 40); chord(s + 0.05, d - 0.1, ch, 33)
    n(s, d + 0.2, bass + 12, 24, 'gm89')
    for j, x in enumerate([72, 68, 72, 68]):  # 같은 두 음을 되풀이 — 또 계산하고 또 계산하듯
        n(s + 0.85 + j * 0.62, 0.5, x, 22 if j % 2 else 26, 'gm11')
    k += 1
n(B0 - 0.5, 0.6, 36, 30, 'gm33')

# B 앱 (19.8–36.8): D♭maj7 – Cm7 – B♭m7 – A♭maj7 위로 비트가 조용히
CH = [(37, [56, 60, 65, 68]), (36, [55, 58, 63, 67]), (34, [53, 56, 61, 65]), (32, [55, 60, 63, 67])]
k = 0
while B0 + k * BAR < C0 - 0.1:
    s = B0 + k * BAR
    bass, ch = CH[k % 4]
    chord(s + 0.03, 1.5, ch, 38); chord(s + 2.5 * BEAT + 0.03, 0.8, [x + 12 if x < 60 else x for x in ch[1:]], 28)
    n(s, 0.8, bass + 12, 62, 'gm33'); n(s + 2.5 * BEAT, 0.4, bass + 19, 50, 'gm33'); n(s + 3.5 * BEAT, 0.3, bass + 24, 42, 'gm33')
    n(s, min(BAR, C0 - s), bass + 36, 20, 'gm89')
    k += 1
beat(B0 + BAR, C0)  # 첫 마디(타자 시작)는 비트 없이
MOTIF = [[(1.7, 0.4, 72), (2.1, 1.2, 68)], [(1.7, 0.4, 70), (2.1, 1.2, 67)],
         [(1.7, 0.4, 68), (2.1, 0.4, 65), (2.5, 1.0, 68)], [(1.7, 0.5, 67), (2.2, 1.2, 72)]]
k = 0
while B0 + k * BAR < C0 - 0.5:
    for t, d, x in MOTIF[k % 4]:
        if B0 + k * BAR + t < C0 - 0.3:
            n(B0 + k * BAR + t, d, x, 34 if k < 3 else 30, 'gm11')
    k += 1

# C 아침 햇빛 (36.8–45.3): A♭장조로 — A♭maj9 – D♭maj9, 두 음이 위로 풀려 나감
for s, bass, ch, d in [(C0, 32, [55, 60, 63, 67, 70], 4.2), (C0 + 4.25, 37, [56, 60, 63, 65, 68], 4.3)]:
    n(s, d, bass + 12, 50, 'gm33'); chord(s + 0.05, d - 0.1, ch, 35, roll=0.06); n(s, d + 0.1, bass + 36, 24, 'gm89')
for t, d, x in [(0.9, 0.5, 72), (1.5, 0.5, 68), (2.1, 0.5, 72), (2.7, 1.4, 75), (5.1, 0.5, 72), (5.7, 0.5, 75), (6.3, 2.0, 77)]:
    n(C0 + t, d, x, 31, 'gm11')

# D 쪽지 · 금색 말씀 · 끝 (45.3–62.5): A♭maj9 → Fm9 → D♭maj9 → E♭13sus → A♭maj9 길게
seq = [(D0, 2.8, 32, [55, 60, 63, 67, 70]), (D0 + 2.85, 2.8, 41, [56, 60, 63, 67]),
       (D0 + 5.7, 2.8, 37, [56, 60, 63, 65, 68]), (D0 + 8.55, 2.6, 39, [56, 58, 61, 65, 67])]
for s, d, bass, ch in seq:
    n(s, d, bass + 12, 52, 'gm33'); chord(s + 0.05, d - 0.1, ch, 36, roll=0.05); n(s, d + 0.1, bass + 36, 25, 'gm89')
F = D0 + 11.2
n(F, END - F + 0.6, 32, 52, 'gm33'); n(F, END - F + 0.6, 44, 44, 'gm33')
chord(F + 0.05, END - F + 0.5, [55, 60, 63, 67, 70], 36, roll=0.07); n(F, END - F + 0.7, 68, 28, 'gm89')
for k in range(2):  # 하이햇만 아주 작게
    s = D0 + k * BAR
    for j in range(8):
        n(s + j * BEAT / 2 + (SW if j % 2 else 0), 0.1, 42, 19 - (6 if j % 2 else 0), 'drums')
for t, d, x in [(0.8, 0.6, 72), (1.4, 0.6, 75), (2.0, 1.2, 77), (3.6, 0.6, 75), (4.2, 0.6, 72), (4.8, 1.2, 75),
                (6.5, 0.6, 77), (7.1, 0.6, 79), (7.7, 1.4, 80), (9.4, 0.6, 79), (10.0, 1.0, 77), (11.4, 4.0, 75)]:
    n(D0 + t, d, x, 33, 'gm11')

song = {'reverb': 'mediumRoom', 'wet': 22,
        'mix': {'drums': {'vol': 0.6, 'dry': True}, 'gm33': {'vol': 0.75, 'dry': True}, 'gm4': {'vol': 0.95},
                'gm11': {'vol': 0.55}, 'gm89': {'vol': 0.45}},
        'events': sorted(ev, key=lambda e: e['t'])}
json.dump(song, open(sys.argv[1], 'w'))
print(len(ev), 'events')
