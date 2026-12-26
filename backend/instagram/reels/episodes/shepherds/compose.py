"""목자들 릴스 음악(61.5초) — 찬송가 GLORIA(「Angels We Have Heard on High」) 한 곡을 처음부터 끝까지 같은 빠르기·같은 조로,
장면 따라 편성만 바꾼다. 사용: python3 compose.py <gloria.json> events.json   (뱅크 GeneralUser GS)

곡: GLORIA — 프랑스 캐럴 「Les anges dans nos campagnes」의 전통 선율(퍼블릭 도메인), 가사 프랑스 캐럴(영역 James Chadwick 1862).
선율 첫 출판은 흔히 1842년(Louis Lambillotte, Choix de cantiques)으로 본다 — 그보다 이른 판본도 있다는 연구가 있다(Hymnary 는 1855).
선율은 Open Hymnal Project 의 ABC(OpenHymnal2026.11.abc, X:57) 소프라노를 abc2json.py 로 읽어 gloria.json 으로 옮겼다(기억으로 쓰지 않음).
그 파일의 알토·테너·베이스는 Edward S. Barnes 편곡(1937 출판 — 미국 PD 기준 1930년 이전을 넘는다, 검토 12/19)이라 쓰지 않고,
화성은 abc2json.py 의 CHORDS(박마다 화음)로 우리가 직접 붙였다. 바장조, 4/4, 못갖춘마디 없음.
1절 두 줄(4마디씩) + 후렴 "Gloria in excelsis Deo" 두 번(6마디·7마디, 되풀이는 우리 편곡) = 21마디.
왜 이 곡: 들판의 목자들이 들은 천사들의 노래 그 자체 — 후렴 "Gloria in excelsis Deo" 는 누가복음 2:14 "Glory to God in the highest" 의 라틴어이고
2절은 "Shepherds, why this jubilee?". 그래서 첫 후렴의 "…in excelsis Deo" 마디(28.8초)에 하늘 군대가 나타나고 합창이 그 선율을 부른다.
장조라 F-음악 「성스럽되 어둡지 않게」를 지키기 쉽다(밤의 들판도 선율을 여리게만, 낮은 옥타브로 내리지 않음).

빠르기 4분음표 = 0.72초(약 83) 하나로 끝까지 — 악보의 130 보다 느리게 해서 후렴의 8분음 멜리스마가 서두르지 않게. 마디 머리는 0초부터 2.88초 간격,
줄 머리 0 · 11.52 · 23.04 · 40.32. 편성 바꿈과 그림 컷은 마디 머리에서만. 스윙·당김음 없음(8분음은 악보 그대로).
악기(사용자 11/26 "그때그때 잘 어울리는 악기를 조합해서") — 선율은 오보에(목자의 피리 같은 들판의 소리, 요셉 편의 플루트와 다르게),
밤의 들판 = 나일론 기타 4분음 아르페지오 + 옅은 현악, 천사 = 하프 + 현악, 하늘 군대 = 합창(Choir Aahs, 천사들의 노래), 아기를 찾음 =
기타 + 베이스로 따뜻하게, 전하며 돌아감 = 기타·베이스·브러시 드럼(박 위에만)으로 걸음, 끝 = 합창·현악·하프가 같이.

  시각(초)       장면                                         마디(줄)              편성
  0.0–11.52     훅 · 밤의 들판                                 1~4 (L1)             오보에 선율(여리게) + 나일론 기타 4분음 아르페지오 + 옅은 현악 받침
  11.52–23.04   천사 · 주의 영광 · "두려워하지 말라"              5~8 (L2)             하프 아르페지오가 들어오고 현악이 커짐, 오보에 선율 그대로(기타는 빠짐)
  23.04–28.8    "구주가 나셨다" · 구유의 표적                    9~10 (L3 0~8박)      오보에 + 현악 4성부 + 하프
  28.8–37.44    하늘 군대 · "Glory to God in the highest"      11~13 (L3 8~20박)    합창(Aahs)이 소프라노·알토 + 현악 4성부 + 하프 — 첫 절정
  37.44–43.2    성화 — 서둘러 가서 아기를 찾음                    14~15 (L3 20~ · L4 0~4) 합창이 빠지고 오보에 + 나일론 기타 8분음 + 베이스, 따뜻하게
  43.2–48.96   전하고 찬양하며 돌아감                           16~17 (L4 4~12박)    오보에 + 기타 + 베이스 + 브러시 드럼(킥 1박·브러시 2·3·4박) + 현악 받침
  48.96–61.5    금색 누가복음 2:10(49.0) · 끝 한 줄                18~21 (L4 12박~)     드럼이 빠지고 합창(S·A) + 현악 4성부 + 하프 — 절정, 기타·베이스 여리게, 마지막 바장조 화음(57.6~)을 끝까지
"""
import json
import sys

Q = 0.72                    # 4분음표(초)
LINES = json.load(open(sys.argv[1]))['lines']
NAMES = ['L1', 'L2', 'L3', 'L4']
START, V, LEN = {}, {}, {}
t = 0.0
for name, ln in zip(NAMES, LINES):
    START[name] = t
    LEN[name] = ln['bars'] * 4
    V[name] = {k: [list(x) for x in ln[k]] for k in 'SATB'}
    t += LEN[name] * Q
DUR = 61.5
LAST_HOLD = DUR - (START['L4'] + 24 * Q) + 0.4      # 마지막 음(21마디 첫 박, 57.6초)을 영상 끝까지
ev = []


def note(t, dur, n, vel, inst):
    ev.append({'t': round(t, 3), 'dur': round(dur, 3), 'note': n, 'vel': max(1, min(127, int(vel))), 'inst': inst})


def downbeat(p):
    return p % 4 == 0


def part(line, voice, vel, inst, shift=0, frm=0.0, to=99.0, last=False, legato=1.0):
    t0 = START[line]
    for p, d, n in V[line][voice]:
        if not (frm <= p < to):
            continue
        dur = LAST_HOLD if last and p + d >= LEN[line] else d * Q * legato
        note(t0 + p * Q, dur, n + shift, vel + (4 if downbeat(p) else 0), inst)


def at(line, voice, pos):
    for p, d, n in V[line][voice]:
        if p <= pos < p + d:
            return n
    prev = [x for x in V[line][voice] if x[0] <= pos]       # 쉼표 자리면 앞 음
    return (prev or V[line][voice])[-1][2]


def guitar(line, vel, frm=0.0, to=99.0, step=0.5, last=False):
    """나일론 기타 아르페지오(박 위에만, step 0.5 = 8분음 · 1.0 = 4분음): 베이스 · 테너 · 알토 · 테너."""
    t0 = START[line]
    order = ('B', 'T', 'A', 'T')
    k = 0
    p = frm
    end = min(to, LEN[line])
    while p < end:
        v = order[k % 4]
        n = at(line, v, p)
        if v == 'B' and n > 52:
            n -= 12
        if v == 'B' and n < 40:
            n += 12
        hold = last and p >= LEN[line] - 4
        d = LAST_HOLD if hold else step * Q * 2.2
        note(t0 + p * Q, d, n, vel + (6 if k % 4 == 0 else 0), 'gm24')
        if hold:
            break
        p += step
        k += 1


def bass(line, vel, frm=0.0, to=99.0, last=False):
    """어쿠스틱 베이스 — 악보의 베이스 성부를 원래 높이로."""
    part(line, 'B', vel, 'gm32', frm=frm, to=to, last=last, legato=0.95)


def strings(line, vel, voices=(('B', 0), ('T', -6)), frm=0.0, to=99.0, last=False, inst='gm48'):
    """긴 받침 — 고른 성부를 원래 높이로, 같은 음이 이어지면 다시 치지 않는다(멜리스마는 화음 성부라 거의 없음)."""
    for voice, dv in voices:
        t0 = START[line]
        segs = []
        for p, d, n in V[line][voice]:
            if not (frm <= p < to):
                continue
            if segs and segs[-1][2] == n and abs(segs[-1][0] + segs[-1][1] - p) < 1e-6:
                segs[-1][1] += d
            else:
                segs.append([p, d, n])
        for p, d, n in segs:
            dur = LAST_HOLD if last and p + d >= LEN[line] else min(d, to - p) * Q + 0.05
            note(t0 + p * Q, dur, n, vel + dv, inst)


def harp_bar(line, vel, frm=0.0, to=99.0):
    """마디 첫 박에 하프 아르페지오(베이스·테너·알토·소프라노를 8분음으로 위로)."""
    t0 = START[line]
    p = frm
    while p < min(to, LEN[line]):
        if downbeat(p):
            for i, v in enumerate('BTAS'):
                n = at(line, v, p)
                if v == 'B' and n < 45:
                    n += 12
                note(t0 + p * Q + i * Q / 2, 4 * Q - i * Q / 2, n, vel - 2 * i, 'gm46')
        p += 1.0


def brushes(line, vel, frm=0.0, to=99.0):
    """브러시 드럼, 박 위에만: 킥 1박 · 브러시 스네어 2·3·4박."""
    t0 = START[line]
    p = frm
    while p < min(to, LEN[line]):
        note(t0 + p * Q, 0.3, 36 if downbeat(p) else 38, vel if downbeat(p) else vel - 10, 'drums40')
        p += 1.0


PAD = (('A', 0), ('T', -2))
SATB = (('S', 0), ('A', -2), ('T', -2), ('B', 0))
# 1~4마디(L1) — 훅 · 밤의 들판: 오보에 여리게 + 기타 4분음 + 옅은 현악
part('L1', 'S', 48, 'gm68', legato=0.97)
guitar('L1', 42, step=1.0)
strings('L1', 30, voices=PAD)
# 5~8마디(L2) — 천사 · 주의 영광: 하프 + 현악이 커짐, 오보에 그대로
part('L2', 'S', 54, 'gm68', legato=0.97)
harp_bar('L2', 42)
strings('L2', 36, voices=(('A', 0), ('T', -2), ('B', 0)))
# 9~10마디(L3 0~8박) — 구주·구유의 표적: 오보에 + 현악 4성부 + 하프
part('L3', 'S', 56, 'gm68', to=8.0, legato=0.97)
strings('L3', 36, voices=SATB, to=8.0)
harp_bar('L3', 40, to=8.0)
# 11~13마디(L3 8~20박) — 하늘 군대: 합창이 소프라노·알토 + 현악 4성부 + 하프(첫 절정)
part('L3', 'S', 62, 'gm52', frm=8.0, to=20.0)
part('L3', 'A', 54, 'gm52', frm=8.0, to=20.0)
strings('L3', 40, voices=SATB, frm=8.0, to=20.0)
harp_bar('L3', 40, frm=8.0, to=20.0)
# 14~15마디(L3 20박~ · L4 0~4박) — 성화, 아기를 찾음: 오보에 + 기타 8분음 + 베이스
part('L3', 'S', 54, 'gm68', frm=20.0, legato=0.97)
guitar('L3', 46, frm=20.0)
bass('L3', 44, frm=20.0)
part('L4', 'S', 54, 'gm68', to=4.0, legato=0.97)
guitar('L4', 46, to=4.0)
bass('L4', 44, to=4.0)
# 16~17마디(L4 4~12박) — 전하며 돌아감: 오보에 + 기타 + 베이스 + 브러시 + 현악 받침
part('L4', 'S', 58, 'gm68', frm=4.0, to=12.0, legato=0.97)
guitar('L4', 50, frm=4.0, to=12.0)
bass('L4', 48, frm=4.0, to=12.0)
brushes('L4', 38, frm=4.0, to=12.0)
strings('L4', 30, voices=PAD, frm=4.0, to=12.0)
# 18~21마디(L4 12박~) — 금색 말씀 · 끝: 드럼이 빠지고 합창 + 현악 4성부 + 하프(절정), 기타·베이스 여리게, 마지막 화음을 끝까지
part('L4', 'S', 60, 'gm52', frm=12.0, last=True)
part('L4', 'A', 54, 'gm52', frm=12.0, last=True)
strings('L4', 40, voices=SATB, frm=12.0, last=True)
harp_bar('L4', 38, frm=12.0, to=24.0)
guitar('L4', 42, frm=12.0, last=True)
bass('L4', 44, frm=12.0, last=True)

song = {'bank': 'gu', 'reverb': 'largeHall', 'wet': 20,
        'mix': {'gm68': {'vol': 0.8}, 'gm24': {'vol': 0.75}, 'gm48': {'vol': 0.5}, 'gm46': {'vol': 0.8},
                'gm52': {'vol': 0.3}, 'gm32': {'vol': 1.1}, 'drums40': {'vol': 3.0}},
        'events': sorted(ev, key=lambda e: e['t'])}
json.dump(song, open(sys.argv[2], 'w'))
end = max(e['t'] + e['dur'] for e in ev)
print(len(ev), 'events, last note ends', round(end, 2), '· 줄 시작', {k: round(v, 2) for k, v in START.items()})
