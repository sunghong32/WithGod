"""요나 릴스 음악(57.5초) — 찬송가 NETTLETON(「Come, Thou Fount of Every Blessing」) 한 곡을 처음부터 끝까지 같은 빠르기·같은 조로,
장면 따라 편성만 바꾼다. 사용: python3 compose.py <nettleton.json> events.json   (뱅크 GeneralUser GS)

곡: NETTLETON — John Wyeth 『Repository of Sacred Music, Part Second』(1813)에 처음 실림(흔히 Asahel Nettleton 작으로 전함),
가사 Robert Robinson(1758). 미국 퍼블릭 도메인. 4성부는 The Evangelical Hymnal(1921) 256장 — Open Hymnal Project 의 ABC
(OpenHymnal2026.11.abc, X:256)를 music21 로 성부마다 읽어 nettleton.json 으로 옮겼다(기억으로 쓰지 않음). 내림마장조, 3/4,
줄마다 못갖춘마디 1박, 한 줄 = 12박. 줄 짜임 A A B A(1·2·4줄 선율이 같다).
왜 이 곡: 3절 "Jesus sought me when a stranger, wandering from the fold of God … How His kindness yet pursues me",
4절 "Prone to wander, Lord, I feel it, prone to leave the God I love" — 도망친 사람을 끝까지 따라오시는 하나님(요나의 메시지).
장조라 F-음악 「성스럽되 어둡지 않게」를 지키기 쉽다(폭풍·바닷속만 선율을 빼서 어둡게, 낮은 옥타브로 내리지 않음).

빠르기 4분음표 = 80(0.75초) 하나로 끝까지. 첫 줄의 못갖춘마디를 빼고 1박(마디 머리)에서 시작한다 — 그래서 **마디 머리는 0초부터
2.25초 간격**(0 · 2.25 · … · 9.0 · 11.25 · 13.5 · 15.75 · 18.0 · 20.25 · 22.5 · 24.75 · 27.0 …)이고, 다음 줄 선율의 못갖춘마디는
앞 마디 3박째(8.25 · 17.25 · 26.25 · 35.25 · 44.25)에 온다. 편성 바꿈과 그림 컷은 마디 머리에서만. 스윙·당김음 없음.
악기(사용자 11/26 "그때그때 잘 어울리는 악기를 조합해서") — 항구·길 위의 이야기 = 나일론 기타 + 베이스(+ 길에서 브러시 드럼),
바다·폭풍 = 현악 sus 화음 + 팀파니, 바닷속 기도 = 긴 현악 + 하프 + 첼로 선율, 선율은 플루트(바닷바람, 가볍게)로 또렷하게.

  시각(초)      장면                                      줄            편성
  0.0–9.0      훅(폭풍 속 얼굴) · 욥바 항구                 L1           플루트 선율 + 나일론 기타 아르페지오 + 옅은 현악 받침(길 떠남)
  9.0–15.75    폭풍 · "throw me into the sea"            L2 1~9박      선율이 빠지고 현악 sus 화음을 박마다 무겁게 + 팀파니 마디 첫 박(풀리지 않음)
  15.75–22.5   "the sea went still" · 바닷속 · 물고기 배 속   L2 10박~L3 6박 폭풍이 그치고 선율 없이 긴 현악 화음(알토·테너) + 마디마다 하프 한 음
  22.5–27.0    물고기 배 속의 기도 "He answered me"          L3 7박~      첼로가 L3 뒷부분 선율("Prone to leave the God I love")을 여리게
  27.0–36.0    해변 — 밝아지는 전환점 · 두 번째 말씀          L4           플루트 선율이 돌아오고(26.25 못갖춘마디부터) 기타·베이스·현악이 같이 — 밝게 풀림
  36.0–45.0    "This time, Jonah went." 걸어가는 요나        L1'          기타·베이스·플루트 + 브러시 드럼(킥 1박, 브러시 2·3박 — 박 위에만)
  45.0–57.5    금색 시편 139:9–10 · 끝                      L4'          플루트 한 옥타브 위 + 현악 4성부(절정), 마지막 내림마장조 화음(51.75~)을 끝까지
"""
import json
import sys

Q = 0.75                    # 4분음표(초)
LINES = json.load(open(sys.argv[1]))['lines']
ORDER = [('L1', 0), ('L2', 1), ('L3', 2), ('L4', 3), ('L1b', 0), ('L4b', 3)]
LEN = 12
START, V = {}, {}
for i, (name, src) in enumerate(ORDER):
    START[name] = i * LEN * Q - Q       # 못갖춘마디 1박만큼 당겨 마디 머리를 0초에
    V[name] = {k: [list(x) for x in LINES[src][k]] for k in 'SATB'}
DUR = 57.5
LAST_HOLD = DUR - (START['L4b'] + 10 * Q) + 0.3     # L4' 마지막 음(10박째, 51.75초)을 영상 끝까지
ev = []


def note(t, dur, n, vel, inst):
    if t < 0:                            # 첫 줄의 못갖춘마디는 뺀다
        return
    ev.append({'t': round(t, 3), 'dur': round(dur, 3), 'note': n, 'vel': max(1, min(127, int(vel))), 'inst': inst})


def downbeat(p):
    return (p - 1) % 3 == 0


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
        d = LAST_HOLD if last and p >= 10 else Q * 1.1
        note(t0 + p * Q, d, n, vel + (6 if k % 4 == 0 else 0), 'gm24')
        if last and p >= 10:
            break
        p += 0.5
        k += 1


def bass(line, vel, frm=0.0, to=99.0, last=False):
    """어쿠스틱 베이스 — 악보의 베이스 성부를 박 머리에 그대로(원래 높이)."""
    part(line, 'B', vel, 'gm32', frm=frm, to=to, last=last, legato=0.95)


def strings(line, vel, voices=(('B', 0), ('T', -6)), frm=0.0, to=99.0, last=False, shift=0):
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
            note(t0 + p * Q, dur, n + shift, vel + dv, 'gm48')


def storm(line, vel, frm, to):
    """폭풍: 박마다 현악 sus4 화음(베이스 + 4도 + 5도, 3음 없이 — 풀리지 않음) + 마디 첫 박 팀파니. 낮은 옥타브로 내리지 않는다."""
    t0 = START[line]
    p = frm
    while p < min(to, LEN):
        b = at(line, 'B', p)
        for i, x in enumerate((b, b + 5, b + 7, b + 12)):
            note(t0 + p * Q, Q * 0.95, x, vel + (8 if downbeat(p) else 0) - 2 * i, 'gm48')
        if downbeat(p):
            note(t0 + p * Q, Q * 2.5, b, vel + 6, 'gm47')
        p += 1.0


def harp_bar(line, vel, frm=0.0, to=99.0):
    """마디마다(첫 박) 알토 한 음 — 하프."""
    t0 = START[line]
    p = frm
    while p < min(to, LEN):
        if downbeat(p):
            note(t0 + p * Q, Q * 3, at(line, 'A', p), vel, 'gm46')
        p += 1.0


def brushes(line, vel, frm=0.0, to=99.0):
    """브러시 드럼, 박 위에만: 킥 1박 · 브러시 스네어 2·3박(3/4)."""
    t0 = START[line]
    p = frm
    while p < min(to, LEN):
        if downbeat(p):
            note(t0 + p * Q, 0.3, 36, vel, 'drums40')
        else:
            note(t0 + p * Q, 0.3, 38, vel - 10, 'drums40')
        p += 1.0


PAD = (('A', 0), ('T', -2))
# L1 — 훅 · 욥바 항구: 플루트 선율 + 나일론 기타 + 옅은 현악 받침
part('L1', 'S', 56, 'gm73', legato=0.98)
guitar('L1', 50)
strings('L1', 32, voices=PAD)
guitar('L2', 50, to=1.0)                  # L1 끝 마디의 마지막 박(8.25~9.0)
# L2 — 1박(9.0초, 폭풍)부터 선율이 빠지고 sus 현악 + 팀파니 → 10박(15.75초, "the sea went still")에 그치고 긴 화음
storm('L2', 46, 1.0, 10.0)
strings('L2', 30, voices=PAD, frm=10.0)
# L3 — 바닷속·물고기 배 속: 선율 없이 긴 현악 + 하프 → 7박(22.5초, 기도)부터 첼로 선율을 여리게
strings('L3', 34, voices=PAD)
harp_bar('L3', 38)
part('L3', 'S', 48, 'gm42', frm=7.0)
# L4 — 해변(전환점): 플루트 선율이 돌아오고(못갖춘마디 26.25) 기타·베이스·현악이 같이
part('L4', 'S', 60, 'gm73', legato=0.98)
guitar('L4', 54, frm=1.0)
bass('L4', 50, frm=1.0)
strings('L4', 34, voices=PAD, frm=1.0)
# L1' — 걸어가는 요나: 기타·베이스·플루트 + 브러시 드럼(박 위에만)
part('L1b', 'S', 60, 'gm73', legato=0.98)
guitar('L1b', 54)
bass('L1b', 52, frm=1.0)
strings('L1b', 30, voices=PAD, frm=1.0)
brushes('L1b', 44, frm=1.0)
# L4' — 금색 말씀 · 끝: 플루트 한 옥타브 위 + 현악 4성부, 기타는 여리게, 마지막 화음을 끝까지
part('L4b', 'S', 60, 'gm73', shift=12, last=True, legato=0.98)
for v, vel in (('S', 42), ('A', 40), ('T', 40), ('B', 42)):
    part('L4b', v, vel, 'gm48', last=True, frm=1.0)
guitar('L4b', 44, frm=1.0, last=True)
bass('L4b', 46, frm=1.0, last=True)

song = {'bank': 'gu', 'reverb': 'largeHall', 'wet': 20,
        'mix': {'gm73': {'vol': 0.8}, 'gm24': {'vol': 1.0}, 'gm48': {'vol': 0.5}, 'gm47': {'vol': 1.2},
                'gm46': {'vol': 1.4}, 'gm42': {'vol': 2.2}, 'gm32': {'vol': 0.8}, 'drums40': {'vol': 1.2}},
        'events': sorted(ev, key=lambda e: e['t'])}
json.dump(song, open(sys.argv[2], 'w'))
end = max(e['t'] + e['dur'] for e in ev)
print(len(ev), 'events, last note ends', round(end, 2), '· 줄 시작', {k: round(v, 2) for k, v in START.items()})
