"""Mia 6화 「Dinner for one」 음악 — 성탄 전야 혼자인 밤 로파이(72 BPM, 한 마디 3.333초, 약 63초). 1~5화와 같은 악기
(일렉 피아노 gm4·베이스 gm33·드럼·비브라폰 gm11·패드 gm89 — Mia 는 로파이 유지, 사용자 11/25)에 조를 B단조 → D장조로 바꾸고
비브라폰 동기를 빈 방의 시계처럼 띄엄띄엄 같은 두 음(파#–레)으로 새로 짜서 다른 밤으로 들리게 한다
(1화 A단조, 2화 D단조, 3화 C단조→E♭, 4화 F단조→A♭, 5화 E단조→G). 캐럴 선율은 쓰지 않는다.

    python3 compose.py events.json   → finish.py 가 swift music.swift 로 렌더(spec 의 "lofi": true 로 고음 깎기·잡음)

장면(초) ↔ 편성:
A 0–19.8 혼자 먹는 저녁 · 길 건너 창 · 소파의 휴대폰 — Bm9 – Gmaj7 – Em9 – F#7sus, 드럼 없이 느린 화음 + 비브라폰이
  두 음(파#–레)을 마디마다 한 번, 대답 없이 ·
B 19.8–C0 앱(타자 → 요 16:32 → 풀이에 멈춤) — Gmaj7 – F#m7 – Em7 – Dmaj7 위로 비트가 조용히(첫 마디는 비트 없이) ·
C C0–D0 성탄 아침 햇빛(전환점) · 복도의 할머니 — 드럼이 빠지고 D장조로: Dmaj9 – Gmaj9 긴 화음, 두 음 동기가 처음으로 위로 이어짐 ·
D D0–END 문 두드림 · 문이 열림 · 금색 시 68:6 · 끝 — Dmaj9 → Bm9 → Gmaj9 → A13sus → Dmaj9 길게, 하이햇만 아주 작게(앞 두 마디),
  끝 무렵 두 음 동기가 셋째 음까지 올라가 맺음.
"""
import json
import sys

BAR, BEAT = 3.333, 0.8333
SW = 0.07
B0, C0, D0, END = 19.8, 37.0, 46.2, 63.4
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


# A 밤 (0–19.8): Bm9 – Gmaj7 – Em9 – F#7sus
A = [(47, [57, 61, 62, 66]), (43, [54, 57, 59, 62]), (40, [54, 55, 59, 62]), (42, [52, 54, 59, 61])]
k = 0
while k * BAR < B0 - 0.2:
    s = k * BAR
    bass, ch = A[k % 4]
    d = min(BAR, B0 - s)
    n(s, d + 0.1, bass - 12 if bass > 45 else bass, 40); chord(s + 0.05, d - 0.1, ch, 33)
    n(s, d + 0.2, bass + 12, 24, 'gm89')
    n(s + 1.25, 0.7, 78, 25, 'gm11'); n(s + 2.05, 1.3, 74, 22, 'gm11')  # 두 음 — 파#·레, 대답 없이
    k += 1
n(B0 - 0.5, 0.6, 42, 30, 'gm33')

# B 앱 (19.8–C0): Gmaj7 – F#m7 – Em7 – Dmaj7 위로 비트가 조용히
CH = [(31, [54, 57, 59, 62]), (30, [52, 57, 61, 64]), (28, [50, 55, 59, 62]), (26, [54, 57, 61, 64])]
k = 0
while B0 + k * BAR < C0 - 0.1:
    s = B0 + k * BAR
    bass, ch = CH[k % 4]
    chord(s + 0.03, 1.5, ch, 38); chord(s + 2.5 * BEAT + 0.03, 0.8, [x + 12 if x < 60 else x for x in ch[1:]], 28)
    n(s, 0.8, bass + 12, 62, 'gm33'); n(s + 2.5 * BEAT, 0.4, bass + 19, 50, 'gm33'); n(s + 3.5 * BEAT, 0.3, bass + 24, 42, 'gm33')
    n(s, min(BAR, C0 - s), bass + 36, 20, 'gm89')
    k += 1
beat(B0 + BAR, C0)  # 첫 마디(타자 시작)는 비트 없이
MOTIF = [[(1.7, 0.5, 78), (2.2, 1.1, 74)], [(1.7, 0.5, 76), (2.2, 1.1, 73)],
         [(1.7, 0.4, 74), (2.1, 0.4, 71), (2.5, 1.0, 74)], [(1.7, 0.5, 73), (2.2, 1.2, 76)]]
k = 0
while B0 + k * BAR < C0 - 0.5:
    for t, d, x in MOTIF[k % 4]:
        if B0 + k * BAR + t < C0 - 0.3:
            n(B0 + k * BAR + t, d, x, 34 if k < 3 else 30, 'gm11')
    k += 1

# C 성탄 아침 햇빛 (C0–D0): D장조로 — Dmaj9 – Gmaj9, 두 음 동기가 처음으로 위로 이어짐
for s, bass, ch, d in [(C0, 38, [54, 57, 61, 64, 66], 4.1), (C0 + 4.1, 31, [54, 57, 59, 62, 66], D0 - C0 - 4.1)]:
    n(s, d, bass + 12 if bass < 36 else bass, 50, 'gm33'); chord(s + 0.05, d - 0.1, ch, 35, roll=0.06); n(s, d + 0.1, bass + 36 if bass < 36 else bass + 24, 24, 'gm89')
for t, d, x in [(0.9, 0.6, 78), (1.5, 0.9, 74), (2.6, 0.6, 78), (3.2, 1.4, 81), (4.9, 0.6, 78), (5.5, 0.6, 81), (6.1, 2.0, 86)]:
    n(C0 + t, d, x, 31, 'gm11')

# D 문 두드림 · 문이 열림 · 금색 말씀 · 끝 (D0–END): Dmaj9 → Bm9 → Gmaj9 → A13sus → Dmaj9 길게
seq = [(D0, 2.8, 38, [54, 57, 61, 64, 66]), (D0 + 2.85, 2.8, 35, [54, 57, 61, 62]),
       (D0 + 5.7, 2.8, 31, [54, 57, 59, 62, 66]), (D0 + 8.55, 2.6, 33, [55, 59, 62, 64, 66])]
for s, d, bass, ch in seq:
    n(s, d, bass + 12, 52, 'gm33'); chord(s + 0.05, d - 0.1, ch, 36, roll=0.05); n(s, d + 0.1, bass + 36, 25, 'gm89')
F = D0 + 11.2
n(F, END - F + 0.6, 38, 52, 'gm33'); n(F, END - F + 0.6, 50, 44, 'gm33')
chord(F + 0.05, END - F + 0.5, [54, 57, 61, 64, 66], 36, roll=0.07); n(F, END - F + 0.7, 69, 28, 'gm89')
for k in range(2):  # 하이햇만 아주 작게
    s = D0 + k * BAR
    for j in range(8):
        n(s + j * BEAT / 2 + (SW if j % 2 else 0), 0.1, 42, 19 - (6 if j % 2 else 0), 'drums')
for t, d, x in [(0.8, 0.6, 78), (1.4, 0.6, 81), (2.0, 1.2, 83), (3.6, 0.6, 81), (4.2, 0.6, 78), (4.8, 1.2, 81),
                (6.5, 0.6, 83), (7.1, 0.6, 85), (7.7, 1.4, 86), (9.4, 0.6, 85), (10.0, 1.0, 83), (11.4, 4.0, 81),
                (16.0, 0.6, 78), (16.55, 0.6, 81), (17.1, 2.4, 86)]:  # 끝 무렵 두 음이 셋째 음(레)까지 올라가 맺음
    n(D0 + t, d, x, 33 if t < 15 else 26, 'gm11')

song = {'reverb': 'mediumRoom', 'wet': 22,
        'mix': {'drums': {'vol': 0.6, 'dry': True}, 'gm33': {'vol': 0.75, 'dry': True}, 'gm4': {'vol': 0.95},
                'gm11': {'vol': 0.55}, 'gm89': {'vol': 0.45}},
        'events': sorted(ev, key=lambda e: e['t'])}
json.dump(song, open(sys.argv[1], 'w'))
print(len(ev), 'events')
