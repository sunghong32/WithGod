"""요셉 릴스 음악(60초) — 찬송가 ST. LOUIS(「O Little Town of Bethlehem」) 한 곡을 처음부터 끝까지 같은 빠르기·같은 조로,
장면 따라 편성만 바꾼다. 사용: python3 compose.py <stlouis.json> events.json   (뱅크 GeneralUser GS)

곡: ST. LOUIS — Lewis H. Redner 작곡(1868), 가사 Phillips Brooks(1867). 미국 퍼블릭 도메인. 4성부는 The Chapel Hymnal(1898) 76장 —
Open Hymnal Project 의 ABC(OpenHymnal2026.11.abc, X:76)를 성부마다 읽어 stlouis.json 으로 옮겼다(기억으로 쓰지 않음).
바장조, 4/4, 줄마다 못갖춘마디 1박, 한 줄 = 16박(못갖춘마디 1 + 3마디 + 끝음 3박).
왜 이 곡: 대림절·성탄 찬송이고, 1절 끝 "The hopes and fears of all the years are met in thee tonight" — 두려움과 무너진 계획이
그 아기 안에서 만난다(마태가 밝힌 뜻 "하나님이 우리와 함께", 1:22–23 — 12/17 메시지 고침). 3줄 "Yet in thy dark streets shineth the everlasting Light" 의
"everlasting" 에서 선율이 온전히 돌아오고(30.0초) "Light" 마디(33.0초)에 그림이 밤 → 아침으로 밝아진다. 장조라 F-음악 「성스럽되 어둡지 않게」를 지키기 쉽다
(밤 장면만 선율을 빼서 가라앉히고, 낮은 옥타브로 내리지 않음).

빠르기 4분음표 = 80(0.75초) 하나로 끝까지. 첫 줄의 못갖춘마디를 빼고 1박(마디 머리)에서 시작한다 — 그래서 **마디 머리는 0초부터
3.0초 간격**, 줄 머리 0 · 12 · 24 · 36 · 48, 다음 줄의 못갖춘마디는 11.25 · 23.25 · 35.25 · 47.25. 편성 바꿈과 그림 컷은 마디 머리에서만.
스윙·당김음 없음. 악기(사용자 11/26 "그때그때 잘 어울리는 악기를 조합해서") — 목수 작업장·나사렛 집의 이야기 = 나일론 기타 + 베이스
(+ 두 사람이 함께 선 장면에서 브러시 드럼), 파혼 결심 = 첼로 + 옅은 현악 sus, 꿈·천사 = 긴 현악 + 하프, 선율은 플루트(목동·들판의 성탄)로 또렷하게.

  시각(초)      장면                                       줄              편성
  0.0–6.0      훅(밤의 얼굴) · 낮 작업장(약혼)               L1 1~8박        플루트 선율 + 나일론 기타 아르페지오 + 옅은 현악 받침
  6.0–21.0     그늘진 작업장 · 임신 소식 · 파혼 결심            L1 9박~L2 12박  선율이 빠지고 첼로가 베이스 성부를 원래 높이로 길게 + 현악 sus 화음(마디마다, 풀리지 않음)
  21.0–24.0    꿈 · 천사가 나타남                            L2 13박~        긴 현악 화음 + 하프 아르페지오(고요·신비)
  24.0–30.0    천사의 말 "don't be afraid"                   L3 1~8박        플루트 선율이 "Yet in thy dark streets shineth" 에서 여리게 돌아옴 + 현악·하프
  30.0–33.0    천사의 말 끝                                  L3 9~12박       플루트 선율이 "everlasting" 에서 돌아옴 + 현악·하프
  33.0–36.0    아침 문간(그림의 전환점)                       L3 13박~        "Light" 에서 기타·베이스가 같이 들어와 밝게 풀림
  36.0–45.0    집으로 데려옴 · 나란히 선 두 사람               L4 1~12박       플루트 + 기타 + 베이스 + 브러시 드럼(킥 1박, 브러시 2·3·4박 — 박 위에만)
  45.0–60.0    맞잡은 손 · 금색 마태복음 1:23 · 끝             L4 13박~L4'     현악 4성부가 들어오고 L4' 는 플루트 한 옥타브 위 + 하프(절정), 마지막 바장조 화음(57.0~)을 끝까지
"""
import json
import sys

Q = 0.75                    # 4분음표(초)
LINES = json.load(open(sys.argv[1]))['lines']
ORDER = [('L1', 0), ('L2', 1), ('L3', 2), ('L4', 3), ('L4b', 3)]
LEN = 16
START, V = {}, {}
for i, (name, src) in enumerate(ORDER):
    START[name] = i * LEN * Q - Q       # 못갖춘마디 1박만큼 당겨 마디 머리를 0초에
    V[name] = {k: [list(x) for x in LINES[src][k]] for k in 'SATB'}
DUR = 60.0
LAST_HOLD = DUR - (START['L4b'] + 13 * Q) + 0.4     # L4' 마지막 음(13박째, 57.0초)을 영상 끝까지
ev = []


def note(t, dur, n, vel, inst):
    if t < 0:                            # 첫 줄의 못갖춘마디는 뺀다
        return
    ev.append({'t': round(t, 3), 'dur': round(dur, 3), 'note': n, 'vel': max(1, min(127, int(vel))), 'inst': inst})


def downbeat(p):
    return (p - 1) % 4 == 0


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
        if v == 'B' and n < 40:
            n += 12
        d = LAST_HOLD if last and p >= 13 else Q * 1.1
        note(t0 + p * Q, d, n, vel + (6 if k % 4 == 0 else 0), 'gm24')
        if last and p >= 13:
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


def night(line, vel, frm, to):
    """밤의 고민: 마디마다 현악 sus4 화음(베이스 + 4도 + 5도, 3음 없이 — 풀리지 않음)을 한 마디 길게. 낮은 옥타브로 내리지 않는다."""
    t0 = START[line]
    p = frm
    while p < min(to, LEN):
        if downbeat(p):
            b = at(line, 'B', p)
            if b < 45:
                b += 12
            for i, x in enumerate((b, b + 5, b + 7, b + 12)):
                note(t0 + p * Q, 4 * Q + 0.05, x, vel - 2 * i, 'gm48')
        p += 1.0


def harp_bar(line, vel, frm=0.0, to=99.0):
    """마디 첫 박에 하프 아르페지오(베이스·테너·알토·소프라노를 8분음으로 위로) — 고요·신비."""
    t0 = START[line]
    p = frm
    while p < min(to, LEN):
        if downbeat(p):
            for i, v in enumerate('BTAS'):
                n = at(line, v, p)
                if v == 'B' and n < 45:
                    n += 12
                note(t0 + p * Q + i * Q / 2, 4 * Q - i * Q / 2, n, vel - 2 * i, 'gm46')
        p += 1.0


def brushes(line, vel, frm=0.0, to=99.0):
    """브러시 드럼, 박 위에만: 킥 1박 · 브러시 스네어 2·3·4박(4/4)."""
    t0 = START[line]
    p = frm
    while p < min(to, LEN):
        if downbeat(p):
            note(t0 + p * Q, 0.3, 36, vel, 'drums40')
        else:
            note(t0 + p * Q, 0.3, 38, vel - 10, 'drums40')
        p += 1.0


PAD = (('A', 0), ('T', -2))
# L1 1~8박 — 훅 · 낮 작업장: 플루트 선율 + 나일론 기타 + 옅은 현악 받침
part('L1', 'S', 56, 'gm73', to=9.0, legato=0.98)
guitar('L1', 50, to=9.0)
strings('L1', 32, voices=PAD, to=9.0)
# L1 9박~(6.0초, 임신 소식 · 그늘진 작업장): 선율이 빠지고 첼로 베이스 + 현악 sus (12/14 다시 씀 — 그늘 장면이 6.0초부터)
part('L1', 'B', 46, 'gm42', frm=9.0)
night('L1', 30, 9.0, 16.0)
# L2 1~12박(12.0~21.0, 몰랐던 요셉 · 파혼 결심): 첼로 베이스 + 현악 sus
part('L2', 'B', 46, 'gm42', frm=1.0, to=13.0, legato=1.0)
night('L2', 30, 1.0, 13.0)
# L2 13박~(21.0, 꿈·천사): 긴 현악 화음 + 하프
strings('L2', 30, voices=PAD, frm=13.0)
harp_bar('L2', 40, frm=13.0)
# L3 0~8박(23.25~29.25, 천사의 말 "don't be afraid"): 플루트 선율이 여리게 돌아오고 현악·하프가 받침(검토 3회째 — 풀리지 않는 구간을 15초로)
part('L3', 'S', 50, 'gm73', to=9.0, legato=0.98)
strings('L3', 32, voices=PAD, to=9.0)
harp_bar('L3', 40, to=9.0)
# L3 9박~(30.0, 천사의 말 끝): 플루트 선율이 "everlasting" 에서 돌아오고 현악·하프가 받침
part('L3', 'S', 60, 'gm73', frm=9.0, legato=0.98)
strings('L3', 34, voices=PAD, frm=9.0)
harp_bar('L3', 38, frm=9.0, to=13.0)
# L3 13박(33.0, "Light" — 아침, 그림의 전환점): 기타·베이스가 같이 들어와 밝게 풀림
guitar('L3', 54, frm=13.0)
bass('L3', 50, frm=13.0)
# L4 0~12박(35.25~44.25, 집으로 · 예수라 이름 지음): 플루트 + 기타 + 베이스 + 브러시 드럼(박 위에만)
part('L4', 'S', 60, 'gm73', to=13.0, legato=0.98)
guitar('L4', 54, to=13.0)
bass('L4', 52, to=13.0)
strings('L4', 30, voices=PAD, to=13.0)
brushes('L4', 42, frm=1.0, to=13.0)
# L4 13박~(45.0, 맞잡은 손 · 금색 말씀): 현악 4성부가 들어옴 + 플루트·기타
part('L4', 'S', 58, 'gm73', frm=13.0, legato=0.98)
for v, vel in (('S', 40), ('A', 38), ('T', 38), ('B', 40)):
    part('L4', v, vel, 'gm48', frm=13.0)
guitar('L4', 46, frm=13.0)
# L4' — 끝: 플루트 한 옥타브 위 + 현악 4성부 + 하프, 기타·베이스 여리게, 마지막 화음을 끝까지
part('L4b', 'S', 58, 'gm73', shift=12, last=True, legato=0.98)
for v, vel in (('S', 42), ('A', 40), ('T', 40), ('B', 42)):
    part('L4b', v, vel, 'gm48', last=True)
harp_bar('L4b', 36, frm=1.0, to=13.0)
guitar('L4b', 42, frm=1.0, last=True)
bass('L4b', 44, frm=1.0, last=True)

song = {'bank': 'gu', 'reverb': 'largeHall', 'wet': 20,
        'mix': {'gm73': {'vol': 0.8}, 'gm24': {'vol': 1.0}, 'gm48': {'vol': 0.5}, 'gm46': {'vol': 1.4},
                'gm42': {'vol': 2.2}, 'gm32': {'vol': 0.8}, 'drums40': {'vol': 1.2}},
        'events': sorted(ev, key=lambda e: e['t'])}
json.dump(song, open(sys.argv[2], 'w'))
end = max(e['t'] + e['dur'] for e in ev)
print(len(ev), 'events, last note ends', round(end, 2), '· 줄 시작', {k: round(v, 2) for k, v in START.items()})
