"""「Silent Night」 릴스 음악 — 찬송가 STILLE NACHT 한 곡을 처음부터 끝까지 같은 빠르기·같은 조(다장조)로 두 절, 장면 따라 편성만 바꾼다.
사용: python3 compose.py events.json        (뱅크 GeneralUser GS — 크기는 music_levels.py 로 맞춘 값)

곡: STILLE NACHT, Franz Xaver Gruber(1818, 오베른도르프) — 이 편의 바로 그 노래. 미국 퍼블릭 도메인.
선율은 오늘 찬송가에 실리는 표준판(1833 Strasser 판에서 굳은 것 — 9마디가 D–D–F 로 뛰어오름)을 Mandyczewski 4성부 판
(『Volksliederbuch für gemischten Chor』 1915, 퍼블릭 도메인 — Wikimedia Commons "Stille Nacht (Mandyczewski).svg")과 영어 위키백과 악보로
대조해 옮겼다(기억으로 쓰지 않음). 화음·베이스도 1915 판의 마디별 화음(C C G7 C F C F C · Dm/F→G7 · C/E→C · C→G7 · C).
11마디 "Sleep in heav-en-ly" 는 미국 찬송가의 점음표 판(C'. G E G. F D).
6/8, 점4분음표 = 48 — 한 마디 2.5초, 한 줄(가사 한 행 = 2마디) 5초, 한 절 = 6줄 30초. 두 절(1절 · 영어 3절 "Son of God, love's pure light").
가사(John Freeman Young 1859) 줄과 선율 줄: 1 Silent night, holy night / 2 All is calm, all is bright (3절: Son of God, love's pure light) /
  3 Round yon virgin mother and child / 4 Holy infant so tender and mild / 5 Sleep in heavenly peace / 6 Sleep in heavenly peace.

편성(사용자 11/26 "그때그때 잘 어울리는 악기를 조합해서") — 이 노래는 실제로 두 목소리와 기타 한 대로 처음 불렸다. 그래서 나일론 기타(gm24)가 바탕,
두 목소리(테너 모어·베이스 그루버)는 플루트(gm73, 선율) + 첼로(gm42, 원래 높이의 아랫성부)로, 교회에서 다 같이 부를 때는 합창 「아」(gm52),
금색 말씀에서 현악 합주(gm48)까지. 드럼·스윙·당김음 없음 — 모든 음은 6/8 의 박(8분음) 위에. 편성 바꿈은 줄 경계에서만.

  줄  시각      장면                                   편성
  0   0–5      훅(기타 치며 노래하는 모어) · 1816 밀밭     기타 아르페지오 + 플루트 선율(0초부터 「Silent night, holy night」)
  1   5–10     여름 없는 해, 굶주림(회색)               선율을 빼고 낮은 현악의 sus2 화음(풀리지 않음) + 첼로 긴 베이스
  2   10–15    밤, 촛불 하나로 시를 쓰는 모어            첼로 홀로 선율(원래 높이, 여리게) + 옅은 현악 받침(어둡지 않게 — REVIEW F-음악)
  3   15–20    밝아지는 순간 — 햇빛 교실, 곡을 부탁       기타 아르페지오 돌아옴 + 플루트 선율(풀림)
  4   20–25    "for two voices and a guitar"           플루트 + 첼로 이중창 + 기타
  5   25–30    그날 밤 교회에서 처음 부름(금빛)           플루트 + 첼로 이중창 + 기타 + 옅은 현악
  6   30–35    가사 "Silent night, holy night,"        합창 「아」 선율 + 첼로 + 기타 + 현악
  7   35–40    가사 "Son of God, love's pure light…"   합창 + 첼로 + 기타 + 현악
  8   40–45    오늘 — 수백 개 언어(맑은 눈 풍경)          플루트 + 합창 + 기타 + 현악 4성부
  9   45–50    "It began in a hungry year…"            플루트 + 합창 + 기타 + 현악
  10  50–55    금색 요한복음 1:5(절정)                  플루트 + 합창 + 기타 + 현악 4성부(가장 큼)
  11  55–60+   금색 말씀 머묾 · 끝                      여리게 — 마지막 다장조 화음을 끝까지(LAST_HOLD)
"""
import json
import sys

E = 60 / 48 / 3        # 8분음표(초) — 점4분음표 = 48
BAR = 6 * E            # 2.5초
LINE = 2 * BAR         # 5초
LAST_HOLD = 6.5
# 선율(다장조) — 마디: [(마디 안 8분음 위치, 길이(8분음), MIDI)]
M1 = [(0, 1.5, 67), (1.5, .5, 69), (2, 1, 67), (3, 3, 64)]
M5 = [(0, 2, 69), (2, 1, 69), (3, 1.5, 72), (4.5, .5, 71), (5, 1, 69)]
MEL = {1: M1, 2: M1, 3: [(0, 2, 74), (2, 1, 74), (3, 3, 71)], 4: [(0, 2, 72), (2, 1, 72), (3, 3, 67)],
       5: M5, 6: M1, 7: M5, 8: M1,
       9: [(0, 2, 74), (2, 1, 74), (3, 1.5, 77), (4.5, .5, 74), (5, 1, 71)],
       10: [(0, 3, 72), (3, 2, 76)],
       11: [(0, 1.5, 72), (1.5, .5, 67), (2, 1, 64), (3, 1.5, 67), (4.5, .5, 65), (5, 1, 62)],
       12: [(0, 5, 60)]}
C, G7, F, DMF, CE = (48, (60, 64, 67)), (43, (59, 62, 65, 67)), (41, (60, 65, 69)), (41, (62, 65, 69)), (40, (60, 64, 67))
# 마디별 화음 — 반마디(점4분음)씩 [앞, 뒤]: (베이스 MIDI, 화음 음들)
CH = {1: [C, C], 2: [C, C], 3: [G7, G7], 4: [C, C], 5: [F, F], 6: [C, C], 7: [F, F], 8: [C, C],
      9: [DMF, G7], 10: [CE, C], 11: [C, G7], 12: [C, C]}
PLAN = ["hook", "tense", "lone", "day", "duet", "duet2", "sing", "sing", "today", "today", "full", "end"]
ev = []


def note(t, dur, n, vel, inst):
    ev.append({'t': round(t, 3), 'dur': round(dur, 3), 'note': n, 'vel': max(1, min(127, int(vel))), 'inst': inst})


def bars(i):
    """i 번째 줄의 두 마디 번호."""
    k = (i % 6) * 2 + 1
    return k, k + 1


def melody(t0, i, vel, inst, last=False, legato=1.02):
    for j, b in enumerate(bars(i)):
        for p, d, n in MEL[b]:
            dur = LAST_HOLD if last and b == 12 else d * E * legato
            note(t0 + j * BAR + p * E, dur, n, vel + (4 if p == 0 else 0), inst)


def lower_voice(t0, i, vel, inst, last=False):
    """두 번째 목소리(그루버의 베이스 대신 첼로로 노래하는 아랫성부): 선율 음마다 그 반마디 화음에서 선율 아래 가장 가까운 화음음(3~9 반음 아래)."""
    for j, b in enumerate(bars(i)):
        for p, d, n in MEL[b]:
            _, tones = CH[b][0 if p < 3 else 1]
            cands = [x + o for x in tones for o in (-12, 0) if 3 <= n - (x + o) <= 9]
            m = max(cands) if cands else n - 12
            dur = LAST_HOLD if last and b == 12 else d * E * 1.02
            note(t0 + j * BAR + p * E, dur, m, vel, inst)


def guitar(t0, i, vel, last=False):
    """나일론 기타 — 반마디(점4분음)마다 베이스 · 화음음 · 화음음(8분음 셋, 6/8 그대로 고르게)."""
    for j, b in enumerate(bars(i)):
        for h in (0, 1):
            bass, tones = CH[b][h]
            t = t0 + j * BAR + h * 3 * E
            if last and b == 12:
                if h == 0:
                    for k, n in enumerate((bass, 55, 60, 64, 67)):
                        note(t + 0.06 * k, LAST_HOLD, n, vel - 4, 'gm24')
                continue
            up = sorted(x for x in tones if x != bass + 12)[:2] or list(tones[:2])
            for k, n in enumerate((bass if bass >= 40 else bass + 12, up[0], up[-1])):
                note(t + k * E, E * 2.2, n, vel + (6 if k == 0 else 0), 'gm24')


def pad(t0, i, vel, last=False, full=False):
    """현악 — 반마디마다 화음을 길게(같은 화음이면 이어 둔다). full 이면 베이스까지 4성부."""
    segs = []
    for j, b in enumerate(bars(i)):
        for h in (0, 1):
            ch = CH[b][h]
            s = j * 2 + h
            if segs and segs[-1][2] == ch:
                segs[-1][1] += 1
            else:
                segs.append([s, 1, ch])
    for s, n_half, (bass, tones) in segs:
        t = t0 + s * 3 * E
        dur = (LAST_HOLD if last and s + n_half == 4 else n_half * 3 * E + 0.05)
        for x in tones:
            note(t, dur, x, vel, 'gm48')
        if full:
            note(t, dur, bass, vel + 2, 'gm48')


def sus(t0, i, vel):
    """굶주린 해: 선율을 빼고 반마디 베이스 위에 5도 + 9도(3음 없는 sus2) — 풀리지 않게. 첼로는 베이스를 길게."""
    for j, b in enumerate(bars(i)):
        for h in (0, 1):
            bass, _ = CH[b][h]
            b2 = bass + 12 if bass < 43 else bass
            t = t0 + j * BAR + h * 3 * E
            for x in (b2, b2 + 7, b2 + 14):
                note(t, 3 * E + 0.05, x, vel, 'gm48')
            if h == 0:
                note(t, BAR + 0.05, b2, vel + 6, 'gm42')


for i, style in enumerate(PLAN):
    t0 = i * LINE
    last = i == len(PLAN) - 1
    if style == "hook":
        guitar(t0, i, 54)
        melody(t0, i, 52, 'gm73')
    elif style == "tense":
        sus(t0, i, 44)
    elif style == "lone":
        melody(t0, i, 46, 'gm42', legato=1.0)
        pad(t0, i, 28)
    elif style == "day":
        guitar(t0, i, 54)
        melody(t0, i, 54, 'gm73')
    elif style in ("duet", "duet2"):
        guitar(t0, i, 52)
        melody(t0, i, 54, 'gm73')
        lower_voice(t0, i, 46, 'gm42')
        if style == "duet2":
            pad(t0, i, 30)
    elif style == "sing":
        guitar(t0, i, 50)
        melody(t0, i, 58, 'gm52')
        lower_voice(t0, i, 46, 'gm42')
        pad(t0, i, 34)
    elif style == "today":
        guitar(t0, i, 50)
        melody(t0, i, 56, 'gm73')
        melody(t0, i, 52, 'gm52')
        pad(t0, i, 38, full=True)
    elif style == "full":
        guitar(t0, i, 52)
        melody(t0, i, 60, 'gm73')
        melody(t0, i, 58, 'gm52')
        lower_voice(t0, i, 46, 'gm42')
        pad(t0, i, 44, full=True)
    elif style == "end":
        guitar(t0, i, 46, last=True)
        melody(t0, i, 50, 'gm73', last=True)
        melody(t0, i, 46, 'gm52', last=True)
        pad(t0, i, 36, last=True, full=True)

# 크기(music_levels.py, 12/16): 전체 플루트 0 · 합창 -2.7 · 기타 -4.6 · 첼로 -5.6 · 현악 -7.6 dB — 25~35초 이중창에서 첼로가 선율과 거의 같아(-1.9) 0.9 → 0.75.
song = {'bank': 'gu', 'reverb': 'cathedral', 'wet': 20,
        'mix': {'gm24': {'vol': 0.7}, 'gm73': {'vol': 0.8}, 'gm42': {'vol': 0.75}, 'gm52': {'vol': 0.6}, 'gm48': {'vol': 0.5}},
        'events': sorted(ev, key=lambda e: e['t'])}
json.dump(song, open(sys.argv[1], 'w'))
end = max(e['t'] + e['dur'] for e in ev)
print(len(ev), 'events, last note ends', round(end, 2), '· 줄 길이', round(LINE, 3))
