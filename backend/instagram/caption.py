"""Daily Verse 캡션 조립과 검사 (이슈 #62).

캡션 모양(12/7 성경 지면 한 장으로 바꾸며 — 말씀이 먼저 보이게):

    “{본문 — 앱과 같은 변환}”
    {참조} (WEB)

    What it can mean today:
    {앱의 영어 풀이 검토본}

    {앱 안내 한 줄 — 일요일만}

    #bibleverse #dailybibleverse #{주제} #{주제 짝} #christianencouragement   ← 5개(인스타 상한)

피드는 첫 줄 약 125자 뒤를 접으니 처음 보이는 건 말씀이고, 풀이는 「더 보기」를 누른 사람이 읽는다.
12/7 사용자 결정: 그 전 캡션의 훅·검색어 줄·「Save this」 요청 줄은 광고처럼 읽혀 뺐다. 풀이에 「written with AI」
표기도 뺐다 — 글에는 인스타 AI 표기 의무가 없고(사실적인 이미지·영상·음성만), 사람·목회자가 쓴 척하지 않으면
된다(누가 물으면 솔직하게 답한다 — COMMENTS.md). (WEB) 은 World English Bible(저작권 없는 번역, 앱과 같다).
"""
from __future__ import annotations

import re

# 인스타 캡션 상한(2,200자, @ 20). 해시태그는 2025-12 부터 게시물·릴스당 5개(인스타 크리에이터 공지, 순차 적용 —
# 예전 상한 30).
CAPTION_MAX = 2200
ALT_TEXT_MAX = 1000
NOTE_HEADING = "What it can mean today:"
# 해시태그 5개 = 기본 2 + 주제 + 주제 짝(그 감정·상황으로 찾는 사람이 쓰는 태그) + 공동체 태그.
# 11/19 점검: 태그 개수(3·5)는 도달과 무관했다 — 태그는 분류용이고 비팔로워 도달은 거의 릴스에서 온다.
# 그래도 상한까지 채우되(사용자 결정) 내용과 맞는 것만. 관계없는 인기 태그(#fyp·#viral)는 스팸 신호라 쓰지 않는다.
HASHTAG_MAX = 5
BASE_HASHTAGS = ("#bibleverse", "#dailybibleverse")
COMMUNITY_HASHTAG = "#christianencouragement"  # 릴스 캡션과 같은 공동체 태그
# 주제 해시태그 → 짝 태그. 카피(copy_en.json 의 topic)는 이 안에서만 고른다(새 주제는 여기 더하고 테스트를 고친다).
TOPIC_PAIRS = {
    "#hope": "#hardtimes", "#peace": "#innerpeace", "#strength": "#faithoverfear", "#comfort": "#healing",
    "#encouragement": "#keepgoing", "#gratitude": "#thankful", "#rest": "#burnout", "#courage": "#bebrave",
    "#wisdom": "#biblewisdom", "#love": "#relationships", "#grace": "#godsgrace", "#forgiveness": "#lettinggo",
    "#joy": "#contentment", "#trust": "#trustgod", "#patience": "#waiting", "#kindness": "#bekind",
}
TOPIC_HASHTAGS = tuple(TOPIC_PAIRS)
# 앱 안내 줄 — 매일 붙이면 광고 계정처럼 보여서 일요일에만 붙인다(daily_post.app_line_for).
APP_LINE = "Tell the free WithGod app how you feel. It finds a verse for that. Link in bio."

# 광고 관련(광고를 넣을 예정이라 「No ads」류를 약속하지 않는다).
_RE_ADS = re.compile(r"\b(?:no|zero|without)\s+ads?\b|\bad[- ]free\b", re.I)
# 자해·자살 주제는 다루지 않는다.
_RE_SELF_HARM = re.compile(
    r"suicid|self[- ]harm|kill\s+(?:my|your|him|her|them)sel|end\s+(?:my|your|it\s+all)|"
    r"want\s+to\s+die|cutting\s+(?:my|your)sel|overdose",
    re.I,
)


# 캡션 첫 블록의 말씀 인용 “…” (build_caption 이 맨 앞에 둔다).
_RE_VERSE_QUOTE = re.compile(r"\A“[^”]*”")


def find_caption_problems(caption: str) -> list[str]:
    """완성된 캡션 전체 검사 — 길이·줄표·광고·자해 표현·해시태그 수."""
    problems = []
    if len(caption) > CAPTION_MAX:
        problems.append(f"캡션 {len(caption)}자 > {CAPTION_MAX}")
    # 줄표는 우리가 쓴 글(풀이·안내 줄)에서만 막는다 — 첫 줄의 성경 본문 인용(WEB 원문, 예: 고전 13:13
    # "love remain—these three")은 고치지 않는다(12/15 전체 376절을 준비하다 걸림).
    if "—" in _RE_VERSE_QUOTE.sub("", caption, count=1):
        problems.append("긴 줄표(—)")
    for name, rx in (("광고 문구", _RE_ADS), ("자해·자살", _RE_SELF_HARM)):
        m = rx.search(caption)
        if m:
            problems.append(f"{name}「{m.group(0)}」")
    tags = [t.lower() for t in re.findall(r"(?<!\w)#\w+", caption)]
    if len(tags) != HASHTAG_MAX:
        problems.append(f"해시태그 {len(tags)}개(정확히 {HASHTAG_MAX}개)")
    if len(set(tags)) != len(tags):
        problems.append("해시태그 중복")
    if "#bibleverse" not in tags:
        problems.append("#bibleverse 없음")
    return problems


def hashtags(topic: str) -> str:
    if topic not in TOPIC_PAIRS:
        raise ValueError(f"모르는 주제 해시태그: {topic}")
    return " ".join((*BASE_HASHTAGS, topic, TOPIC_PAIRS[topic], COMMUNITY_HASHTAG))


def display_ref(ref: str) -> str:
    """앱 참조(「Psalms 34:18」「Psalms 40:1-2」)를 카드·캡션 표기로 — 시편 한 편은 단수, 범위는 반각 줄표(–).

    런칭 카드와 같은 표기다. 본문·절 번호는 건드리지 않는다.
    """
    ref = re.sub(r"^Psalms (?=\d)", "Psalm ", ref.strip())
    return re.sub(r"(?<=\d)-(?=\d)", "–", ref)


def build_caption(*, verse_text: str, ref: str, note: str, topic: str, app_line: str = "") -> str:
    """캡션 조립. ref 는 표시용(display_ref) 참조, note 는 앱 풀이 검토본(비면 풀이 칸을 뺀다)."""
    blocks = [f"“{verse_text.strip()}”\n{ref} (WEB)"]
    if note.strip():
        blocks.append(f"{NOTE_HEADING}\n{note.strip()}")
    if app_line:
        blocks.append(app_line)
    blocks.append(hashtags(topic))
    return "\n\n".join(blocks)


def build_alt_text(*, verse_text: str, ref: str) -> str:
    """이미지 대체 텍스트(공식 API `alt_text`, 1,000자) — 지면에서 진하게 보이는 절."""
    alt = f"A Bible page, {ref}: “{verse_text}” (World English Bible)."
    if len(alt) > ALT_TEXT_MAX:
        alt = alt[: ALT_TEXT_MAX - 1].rstrip() + "…"
    return alt


def find_post_problems(entry: dict) -> list[str]:
    """매니페스트 항목 하나 — 앱 안내 줄을 붙이는 날·안 붙이는 날 캡션 둘 다, 풀이·대체 텍스트."""
    problems = [] if entry.get("note", "").strip() else ["풀이 없음"]
    for app_line in ("", APP_LINE):
        caption = build_caption(verse_text=entry["text"], ref=entry["display_ref"], note=entry.get("note", ""),
                                topic=entry["topic"], app_line=app_line)
        problems += find_caption_problems(caption)
    if len(entry.get("alt_text", "")) > ALT_TEXT_MAX:
        problems.append("대체 텍스트 길이")
    return problems
