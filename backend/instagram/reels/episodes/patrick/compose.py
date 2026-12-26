"""성 패트릭의 흉갑 기도 릴스 음악(58.5초) — 찬송가 SLANE(「Be Thou My Vision」) 한 곡을 처음부터 끝까지 같은 빠르기·같은 조로,
장면 따라 편성만 바꾼다. 사용: python3 compose.py <slane.json> events.json   (뱅크 GeneralUser GS)

곡: SLANE — 아일랜드 전래 선율(Patrick Weston Joyce 『Old Irish Folk Music and Songs』 1909 에 "With my love on the road" 로 실림,
David Evans 가 『Church Hymnary』(1927)에서 찬송가 곡조로 붙임 — hymnary.org). 가사 「Be Thou My Vision」은 Mary Byrne(1905) 번역·Eleanor Hull(1912) 운문. 미국 퍼블릭 도메인.
4성부는 Open Hymnal Project 의 ABC(X:255, Mark Hamilton Dewey 2007 편곡 — 편곡자가 퍼블릭 도메인으로 내놓음)를 성부마다
손으로 옮겨 slane.json 으로(기억으로 쓰지 않음). 내림마장조, 3/4, 못갖춘마디 없음, 한 줄 = 4마디 = 12박.
바꾼 것 하나: 악보의 맨 끝 화음은 베이스가 G(3음)라 끝맺음이 떠 있어 — 마지막 줄 L4' 의 마지막 베이스만 내림마(Eb2)로.
왜 이 곡: 아일랜드 노래이고 곡조 이름이 패트릭 전승(무르후의 7세기 전기 — 부활절 불)의 슬레인 언덕이다. 흉갑 기도의 곡조(ST. PATRICK·DEIRDRE)는 아니다. 4줄 "Waking or sleeping, Thy presence my light"
— 어디서나 함께하시는 하나님(흉갑 기도의 "Christ with me, Christ before me…")과 같은 말. 장조라 「성스럽되 어둡지 않게」를 지키기 쉽다.

빠르기 4분음표 = 80(0.75초) 하나로 끝까지. 마디 머리는 0초부터 2.25초 간격, 줄 머리는 9초 간격(0 · 9 · 18 · 27 · 36 · 45).
편성 바꿈과 그림 컷은 마디 머리에서만. 스윙·당김음 없음.
악기(사용자 11/26 "그때그때 잘 어울리는 악기를 조합해서") — 아일랜드 이야기라 틴 휘슬(gm78)이 선율을 또렷하게, 하프(gm46, 아일랜드의 악기),
나일론 기타(gm24)·베이스(gm32)로 길 위의 걸음, 포로 시절은 첼로(gm42, 원래 높이) + 옅은 현악(gm48) 받침, 끝은 현악 4성부 + 플루트(gm73).

  시각(초)      장면                                       줄       편성
  0.0–9.0      훅(배에 실린 소년) · 언덕 위의 6년            L1       첼로 선율(원래 높이, 여리게) + 옅은 현악 받침 + 마디마다 하프 한 음
  9.0–13.5     "in snow, in frost, in rain" 기도            L2 1~2마디 선율이 빠지고 현악 sus 화음을 길게(풀리지 않음) + 하프
  13.5–18.0    탈출                                        L2 3~4마디 첼로가 L2 끝 선율로 돌아옴 + 하프 아르페지오(움직임)
  18.0–27.0    돌아온 패트릭 — 밝아지는 전환점                 L3       틴 휘슬 선율 + 나일론 기타 아르페지오 + 베이스 + 현악 — 밝게 풀림
  27.0–36.0    흉갑 기도문 "Christ with me…" 언덕 위의 패트릭   L4       휘슬 + 기타 + 베이스 + 브러시 드럼(킥 1박, 브러시 2·3박 — 박 위에만)
  36.0–40.5    기도문 끝 "Christ on my right…"          L3' 1~2마디 휘슬 + 기타 + 베이스 + 현악
  40.5–45.0    문간에 들어서는 패트릭 · 금색 이사야 52:12     L3' 3~4마디 현악 4성부가 들어옴(절정 시작), 기타 여리게
  45.0–58.5    금색 말씀 · 끝 한 줄                         L4'      플루트 한 옥타브 위 + 현악 4성부 + 하프, 마지막 내림마장조 화음(51.75~)을 끝까지
"""
import json
import sys

Q = 0.75                    # 4분음표(초)
LINES = json.load(open(sys.argv[1]))['lines']
ORDER = [('L1', 0), ('L2', 1), ('L3', 2), ('L4', 3), ('L3b', 2), ('L4b', 3)]
LEN = 12
START, V = {}, {}
for i, (name, src) in enumerate(ORDER):
    START[name] = i * LEN * Q
    V[name] = {k: [list(x) for x in LINES[src][k]] for k in 'SATB'}
V['L4b']['B'][-1][2] = 51                 # 끝 화음 베이스 G → Eb(머리 주석)
DUR = 58.5
LAST_HOLD = DUR - (START['L4b'] + 9 * Q) + 0.3     # L4' 마지막 화음(9박째, 51.75초)을 영상 끝까지
ev = []


def note(t, dur, n, vel, inst):
    ev.append({'t': round(t, 3), 'dur': round(dur, 3), 'note': n, 'vel': max(1, min(127, int(vel))), 'inst': inst})


def downbeat(p):
    return p % 3 == 0


def part(line, voice, vel, inst, shift=0, frm=0.0, to=99.0, last=False, legato=1.0):
    t0 = START[line]
    for p, d, n in V[line][voice]:
        if not (frm <= p < to):
            continue
        dur = LAST_HOLD if last and p + d >= LEN else d * Q * legato
        note(t0 + p * Q, dur, n + shift, vel + (4 if downbeat(p) else 0), inst)


def at(line, voice, pos):
    for p, d, n in V[line][voice]:
        if p <= pos < p + d:
            return n
    return V[line][voice][-1][2]


def guitar(line, vel, frm=0.0, to=99.0, last=False):
    """나일론 기타 아르페지오(8분음, 박 위에만): 베이스 · 테너 · 알토 · 테너."""
    t0 = START[line]
    order = ('B', 'T', 'A', 'T')
    k = 0
    p = frm
    while p < min(to, LEN):
        v = order[k % 4]
        n = at(line, v, p)
        if v == 'B' and n > 52:
            n -= 12
        d = LAST_HOLD if last and p >= 9 else Q * 1.1
        note(t0 + p * Q, d, n, vel + (6 if k % 4 == 0 else 0), 'gm24')
        if last and p >= 9:
            break
        p += 0.5
        k += 1


def bass(line, vel, frm=0.0, to=99.0, last=False):
    """어쿠스틱 베이스 — 악보의 베이스 성부를 박 머리에 그대로(원래 높이)."""
    part(line, 'B', vel, 'gm32', frm=frm, to=to, last=last, legato=0.95)


def strings(line, vel, voices=(('A', 0), ('T', -2)), frm=0.0, to=99.0, last=False):
    """현악 받침 — 고른 성부를 원래 높이로 길게, 같은 음이 이어지면 다시 치지 않는다."""
    for voice, dv in voices:
        t0 = START[line]
        segs = []
        for p, d, n in V[line][voice]:
            if not (frm <= p < to):
                continue
            if segs and segs[-1][2] == n:
                segs[-1][1] += d
            else:
                segs.append([p, d, n])
        for p, d, n in segs:
            dur = LAST_HOLD if last and p + d >= LEN else min(d, to - p) * Q + 0.05
            note(t0 + p * Q, dur, n, vel + dv, 'gm48')


def sus(line, vel, frm, to):
    """포로의 기도: 마디마다 현악 sus4 화음(베이스 + 4도 + 5도, 3음 없이 — 풀리지 않음)을 한 마디 길게. 낮은 옥타브로 내리지 않는다."""
    t0 = START[line]
    p = frm
    while p < min(to, LEN):
        b = at(line, 'B', p)
        for i, x in enumerate((b, b + 5, b + 7, b + 12)):
            note(t0 + p * Q, Q * 3 + 0.05, x, vel - 2 * i, 'gm48')
        p += 3.0


def harp_bar(line, vel, frm=0.0, to=99.0):
    """마디마다(첫 박) 알토 한 음 — 하프."""
    t0 = START[line]
    p = frm
    while p < min(to, LEN):
        if downbeat(p):
            note(t0 + p * Q, Q * 3, at(line, 'A', p), vel, 'gm46')
        p += 1.0


def harp_arp(line, vel, frm=0.0, to=99.0, last=False):
    """하프 아르페지오(4분음, 박 위에만): 베이스(+12) · 테너 · 알토."""
    t0 = START[line]
    p = frm
    k = 0
    while p < min(to, LEN):
        v = ('B', 'T', 'A')[k % 3]
        n = at(line, v, p) + (12 if v == 'B' else 0)
        d = LAST_HOLD if last and p >= 9 else Q * 2
        note(t0 + p * Q, d, n, vel + (4 if downbeat(p) else 0), 'gm46')
        if last and p >= 9:
            break
        p += 1.0
        k += 1


def brushes(line, vel, frm=0.0, to=99.0):
    """브러시 드럼, 박 위에만: 킥 1박 · 브러시 스네어 2·3박(3/4)."""
    t0 = START[line]
    p = frm
    while p < min(to, LEN):
        note(t0 + p * Q, 0.3, 36 if downbeat(p) else 38, vel if downbeat(p) else vel - 10, 'drums40')
        p += 1.0


# L1 — 훅 · 언덕의 6년: 첼로 선율(원래 높이) + 옅은 현악 + 하프 한 음
part('L1', 'S', 50, 'gm42', legato=0.98)
strings('L1', 30)
harp_bar('L1', 36)
# L2 — 1~2마디(9.0초, 눈·서리·비 속 기도): 선율 없이 sus 현악 + 하프 → 3마디(13.5초, 탈출)부터 첼로 선율 + 하프 아르페지오
sus('L2', 40, 0.0, 6.0)
harp_bar('L2', 34, to=6.0)
part('L2', 'S', 50, 'gm42', frm=6.0, legato=0.98)
harp_arp('L2', 40, frm=6.0)
strings('L2', 28, frm=6.0)
# L3 — 돌아온 패트릭(밝아지는 전환점 18.0): 틴 휘슬 선율 + 기타 + 베이스 + 현악
part('L3', 'S', 58, 'gm78', legato=0.98)
guitar('L3', 52)
bass('L3', 50)
strings('L3', 32)
# L4 — 흉갑 기도문, 언덕 위의 패트릭: 휘슬 + 기타 + 베이스 + 브러시 드럼
part('L4', 'S', 60, 'gm78', legato=0.98)
guitar('L4', 54)
bass('L4', 52)
strings('L4', 28)
brushes('L4', 42)
# L3' — 1~2마디 휘슬·기타·베이스 → 3마디(40.5초, 문간·금색 말씀)부터 현악 4성부
part('L3b', 'S', 60, 'gm78', legato=0.98)
guitar('L3b', 52, to=6.0)
guitar('L3b', 44, frm=6.0)
bass('L3b', 50)
strings('L3b', 30, to=6.0)
for v, vel in (('S', 40), ('A', 38), ('T', 38), ('B', 40)):
    part('L3b', v, vel, 'gm48', frm=6.0)
# L4' — 끝: 플루트 한 옥타브 위 + 현악 4성부 + 하프, 마지막 화음을 끝까지
part('L4b', 'S', 56, 'gm73', shift=12, last=True, legato=0.98)
for v, vel in (('S', 42), ('A', 40), ('T', 40), ('B', 42)):
    part('L4b', v, vel, 'gm48', last=True)
harp_arp('L4b', 38, last=True)
bass('L4b', 44, last=True)

song = {'bank': 'gu', 'reverb': 'largeHall', 'wet': 20,
        'mix': {'gm78': {'vol': 0.7}, 'gm73': {'vol': 0.8}, 'gm24': {'vol': 1.0}, 'gm48': {'vol': 0.5},
                'gm46': {'vol': 1.4}, 'gm42': {'vol': 2.2}, 'gm32': {'vol': 1.2}, 'drums40': {'vol': 2.4}},
        'events': sorted(ev, key=lambda e: e['t'])}
json.dump(song, open(sys.argv[2], 'w'))
end = max(e['t'] + e['dur'] for e in ev)
print(len(ev), 'events, last note ends', round(end, 2), '· 줄 시작', {k: round(v, 2) for k, v in START.items()})
