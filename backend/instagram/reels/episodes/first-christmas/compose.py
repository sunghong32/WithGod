"""Mia 5화 「Her recipe」 음악 — 밤 부엌·트리 로파이(72 BPM, 한 마디 3.333초, 약 63초). 1~4화와 같은 악기
(일렉 피아노 gm4·베이스 gm33·드럼·비브라폰 gm11·패드 gm89 — Mia 는 로파이 유지, 사용자 11/25)에 조를 E단조 → G장조로 바꾸고
비브라폰 동기를 오르골 같은 세 음(위에서 아래로 내려왔다 한 음 올라가는)으로 새로 짜서 다른 밤으로 들리게 한다
(1화 A단조, 2화 D단조, 3화 C단조→E♭, 4화 F단조→A♭). 캐럴 선율은 쓰지 않는다.

    python3 compose.py events.json   → finish.py 가 swift music.swift 로 렌더(spec 의 "lofi": true 로 고음 깎기·잡음)

장면(초) ↔ 편성:
A 0–19.8 레시피 카드 · 반쯤 꾸민 트리 · 휴대폰 — Em9 – Cmaj7 – Am9 – B7sus, 드럼 없이 느린 화음 + 비브라폰이 오르골처럼
  세 음(시–솔–미, 끝을 올리지 못하고 다시 시작)을 되풀이(할머니의 오래된 오르골, 멈춰 버린 성탄 느낌) ·
B 19.8–C0 앱(타자 → 고전 13:13 → 풀이에 멈춤) — Cmaj7 – Bm7 – Am7 – Gmaj7 위로 비트가 조용히(첫 마디는 비트 없이) ·
C C0–D0 아침 햇빛 반죽(전환점) — 드럼이 빠지고 G장조로: Gmaj9 – Cmaj9 긴 화음, 오르골 세 음이 이번엔 위로 풀려 끝까지 올라감 ·
D D0–END 쿠키 · 금색 시 34:18 · 엄마와 웃는 끝 — Gmaj9 → Em9 → Cmaj9 → D13sus → Gmaj9 길게, 하이햇만 아주 작게(앞 두 마디).
"""
import json
import sys

BAR, BEAT = 3.333, 0.8333
SW = 0.07
B0, C0, D0, END = 19.8, 37.4, 45.6, 63.4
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


# A 밤 (0–19.8): Em9 – Cmaj7 – Am9 – B7sus
A = [(40, [55, 59, 62, 66]), (36, [55, 59, 64, 67]), (45, [55, 59, 60, 64]), (47, [54, 57, 59, 64])]
k = 0
while k * BAR < B0 - 0.2:
    s = k * BAR
    bass, ch = A[k % 4]
    d = min(BAR, B0 - s)
    n(s, d + 0.1, bass, 40); chord(s + 0.05, d - 0.1, ch, 33)
    n(s, d + 0.2, bass + 12, 24, 'gm89')
    for j, x in enumerate([83, 79, 76]):  # 오르골 세 음 — 시·솔·미, 올라가지 못하고 다시
        n(s + 0.85 + j * 0.55, 0.6 if j < 2 else 1.2, x, 24 if j else 27, 'gm11')
    k += 1
n(B0 - 0.5, 0.6, 35, 30, 'gm33')

# B 앱 (19.8–C0): Cmaj7 – Bm7 – Am7 – Gmaj7 위로 비트가 조용히
CH = [(36, [55, 59, 64, 67]), (35, [54, 57, 62, 66]), (33, [52, 55, 60, 64]), (31, [54, 59, 62, 66])]
k = 0
while B0 + k * BAR < C0 - 0.1:
    s = B0 + k * BAR
    bass, ch = CH[k % 4]
    chord(s + 0.03, 1.5, ch, 38); chord(s + 2.5 * BEAT + 0.03, 0.8, [x + 12 if x < 60 else x for x in ch[1:]], 28)
    n(s, 0.8, bass + 12, 62, 'gm33'); n(s + 2.5 * BEAT, 0.4, bass + 19, 50, 'gm33'); n(s + 3.5 * BEAT, 0.3, bass + 24, 42, 'gm33')
    n(s, min(BAR, C0 - s), bass + 36, 20, 'gm89')
    k += 1
beat(B0 + BAR, C0)  # 첫 마디(타자 시작)는 비트 없이
MOTIF = [[(1.7, 0.4, 71), (2.1, 1.2, 67)], [(1.7, 0.4, 69), (2.1, 1.2, 66)],
         [(1.7, 0.4, 67), (2.1, 0.4, 64), (2.5, 1.0, 67)], [(1.7, 0.5, 66), (2.2, 1.2, 71)]]
k = 0
while B0 + k * BAR < C0 - 0.5:
    for t, d, x in MOTIF[k % 4]:
        if B0 + k * BAR + t < C0 - 0.3:
            n(B0 + k * BAR + t, d, x, 34 if k < 3 else 30, 'gm11')
    k += 1

# C 아침 햇빛 (C0–D0): G장조로 — Gmaj9 – Cmaj9, 오르골 세 음이 위로 풀려 나감
for s, bass, ch, d in [(C0, 31, [54, 59, 62, 66, 69], 4.1), (C0 + 4.1, 36, [55, 59, 62, 64, 67], D0 - C0 - 4.1)]:
    n(s, d, bass + 12, 50, 'gm33'); chord(s + 0.05, d - 0.1, ch, 35, roll=0.06); n(s, d + 0.1, bass + 36, 24, 'gm89')
for t, d, x in [(0.9, 0.55, 71), (1.45, 0.55, 67), (2.0, 0.55, 71), (2.6, 1.4, 74), (4.9, 0.55, 71), (5.45, 0.55, 74), (6.0, 2.0, 79)]:
    n(C0 + t, d, x, 31, 'gm11')

# D 쿠키 · 금색 말씀 · 끝 (D0–END): Gmaj9 → Em9 → Cmaj9 → D13sus → Gmaj9 길게
seq = [(D0, 2.8, 31, [54, 59, 62, 66, 69]), (D0 + 2.85, 2.8, 40, [55, 59, 62, 66]),
       (D0 + 5.7, 2.8, 36, [55, 59, 62, 64, 67]), (D0 + 8.55, 2.6, 38, [55, 57, 60, 64, 66])]
for s, d, bass, ch in seq:
    n(s, d, bass + 12, 52, 'gm33'); chord(s + 0.05, d - 0.1, ch, 36, roll=0.05); n(s, d + 0.1, bass + 36, 25, 'gm89')
F = D0 + 11.2
n(F, END - F + 0.6, 31, 52, 'gm33'); n(F, END - F + 0.6, 43, 44, 'gm33')
chord(F + 0.05, END - F + 0.5, [54, 59, 62, 66, 69], 36, roll=0.07); n(F, END - F + 0.7, 67, 28, 'gm89')
for k in range(2):  # 하이햇만 아주 작게
    s = D0 + k * BAR
    for j in range(8):
        n(s + j * BEAT / 2 + (SW if j % 2 else 0), 0.1, 42, 19 - (6 if j % 2 else 0), 'drums')
for t, d, x in [(0.8, 0.6, 71), (1.4, 0.6, 74), (2.0, 1.2, 76), (3.6, 0.6, 74), (4.2, 0.6, 71), (4.8, 1.2, 74),
                (6.5, 0.6, 76), (7.1, 0.6, 78), (7.7, 1.4, 79), (9.4, 0.6, 78), (10.0, 1.0, 76), (11.4, 4.0, 74),
                (16.0, 0.6, 83), (16.55, 0.6, 79), (17.1, 2.4, 83)]:  # 끝 무렵 오르골 세 음이 다시 — 이번엔 위로 맺음
    n(D0 + t, d, x, 33 if t < 15 else 26, 'gm11')

song = {'reverb': 'mediumRoom', 'wet': 22,
        'mix': {'drums': {'vol': 0.6, 'dry': True}, 'gm33': {'vol': 0.75, 'dry': True}, 'gm4': {'vol': 0.95},
                'gm11': {'vol': 0.55}, 'gm89': {'vol': 0.45}},
        'events': sorted(ev, key=lambda e: e['t'])}
json.dump(song, open(sys.argv[1], 'w'))
print(len(ev), 'events')
