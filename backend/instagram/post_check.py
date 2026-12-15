"""Daily Verse 게시 확인 — 이 맥의 Claude 예약 작업이 게시 직후 불러 Claude 앱 알림 한 줄을 받는다.

서버(daily_post.py)는 텔레그램으로 **실패만** 알린다(사용자 12/1 — 텔레그램은 서비스 오류만). 「게시 완료」는
Claude 앱 알림(PushNotification)으로 가야 하는데 서버는 Claude 에 알릴 수 없다. 그래서 이 맥의 예약 작업
`withgod-ig-post-check`(매일 21:30 KST — 게시는 07:00 ET = 겨울 21:00·여름 20:00 KST)이 이 스크립트로
인스타 계정의 최근 게시물(Graph API)을 보고 그날 몫이 실제로 올라갔는지 확인한다.

    cd backend && python3 -m instagram.post_check              # 가장 최근 07:00 ET 몫
    cd backend && python3 -m instagram.post_check --date 2026-12-01
    cd backend && python3 -m instagram.post_check --json

출력 첫 줄 `알림: …` 이 PushNotification 에 그대로 보낼 한 줄이다(200자 안). 그 아래는 참고.
종료 코드 0 = 올라감, 2 = 계정에 안 보임, 1 = 확인 못 함(토큰·네트워크).

- 토큰은 이 맥의 `~/WithGod/backend/secrets/instagram.json`(gitignore — 릴스 reel_queue.py 와 같은 파일,
  `WITHGOD_REPO` 로 바꾼다). 읽기만 한다.
- 「카드 준비」(서버 알림에 붙던 「준비된 날」)는 매니페스트로 계산한다. 서버와 같은 코드·매니페스트여야 맞으니
  예약 작업은 전용 클론 `~/.local/share/withgod-ig-post-check/repo` 를 매번 origin/app-develop 로 맞춘 뒤 부른다.
- 앱 말씀 카드가 없어 서버가 다른 말씀을 대신 올렸으면 그것도 알림에 적는다(서버 매니페스트가 낡았다는 뜻).

왜 매일 따로 도는 짧은 예약 작업인가(12/1): 릴스 승인 작업(월수금 21:00)에 붙이면 주 3일뿐이고, 겨울엔 게시 시각과
같은 21:00 이라 너무 이르며, 매일로 늘리면 게시 36시간 안 릴스 승인 요청이 하루 더 반복된다. 13:00 릴스 제작 작업에
붙이면 돈은 안 들지만 16시간 늦다. 21:30 KST 는 서머타임과 무관하게 게시 뒤(겨울 30분·여름 90분)이고, 실행은
명령 하나 + 푸시 하나라 가장 싸다. Graph API 를 쓰는 건 서버가 죽어도 답이 나오고(SSH 불필요) 실제 계정을 보기 때문.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

if __package__ in (None, ""):  # python3 backend/instagram/post_check.py 로 불렀을 때
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from instagram.daily_post import POST_TIME, POST_TZ, available_posts, runway  # noqa: E402
from instagram.graph import DEFAULT_VERSION, FACEBOOK_HOST, GraphError, InstagramClient  # noqa: E402
from instagram.posts import MANIFEST, load_manifest  # noqa: E402
from instagram.selection import app_verse_for  # noqa: E402

SECRET = Path(os.environ.get("WITHGOD_REPO", Path.home() / "WithGod")) / "backend/secrets/instagram.json"
KST = ZoneInfo("Asia/Seoul")
RUNWAY_WARN = 14      # 이보다 적게 남았으면 자동 준비(예약 작업 withgod-ig-dv-prepare, 21일 아래면 만든다)가
                      # 두 번 넘게 못 돈 것 — 사람이 볼 일(12/15, 12/12~14 에 카드가 바닥나 게시가 비었다)
EARLY_GRACE = timedelta(hours=1)    # 손으로 조금 일찍 올린 것도 그날 몫으로 본다
POSTING_GRACE = timedelta(minutes=20)   # 07:00 ET 뒤 이만큼은 아직 올리는 중일 수 있다
FEED_TYPES = ("CAROUSEL_ALBUM", "IMAGE")
WEEKDAY_KO = "월화수목금토일"


@dataclass
class Result:
    status: str          # posted | missing | pending | error
    day: date
    notice: str          # PushNotification 한 줄
    details: list[str]
    permalink: str = ""
    verse_id: str = ""
    expected: str = ""
    runway: int | None = None

    @property
    def exit_code(self) -> int:
        return {"posted": 0, "missing": 2, "pending": 2}.get(self.status, 1)

    def as_json(self) -> dict:
        return {"status": self.status, "day": self.day.isoformat(), "notice": self.notice,
                "permalink": self.permalink, "verse_id": self.verse_id, "expected": self.expected,
                "runway": self.runway, "details": self.details}


def check_day(now: datetime) -> date:
    """확인할 날(미국 동부 날짜) — 07:00 ET 가 지난 가장 최근 날. 앱이 꺼져 있다 다음 날 한국 낮에 돌아도
    (미국은 자정을 넘겼지만 07:00 전) 어제 몫을 본다."""
    local = now.astimezone(POST_TZ)
    return local.date() if local.time() >= POST_TIME else local.date() - timedelta(days=1)


def _when(ts: str) -> datetime:
    return datetime.strptime(ts, "%Y-%m-%dT%H:%M:%S%z")


def find_post(media: list[dict], day: date) -> dict | None:
    """그날 몫의 피드 게시물(릴스 제외) — 07:00 ET 1시간 전부터 다음 날 같은 때까지 중 가장 최근 것."""
    due = datetime.combine(day, POST_TIME, tzinfo=POST_TZ)
    start, end = due - EARLY_GRACE, due + timedelta(days=1) - EARLY_GRACE
    hits = []
    for m in media:
        kind = m.get("media_product_type")
        if (kind and kind != "FEED") or m.get("media_type") not in FEED_TYPES or not m.get("timestamp"):
            continue
        if start <= _when(m["timestamp"]) < end:
            hits.append(m)
    return max(hits, key=lambda m: _when(m["timestamp"]), default=None)


def identify(caption: str, posts: dict[str, dict], prefer: str = "") -> str:
    """캡션으로 매니페스트의 어느 말씀인지 — 장절과 본문 앞부분(40자)이 둘 다 들어 있어야 한다.
    캡션은 12/7 전후로 모양이 다르지만(훅으로 시작 → 말씀으로 시작) 둘 다 본문과 장절을 싣는다."""
    found = [vid for vid, e in posts.items()
             if e.get("display_ref") and e.get("text") and e["display_ref"] in caption
             and e["text"][:40] in caption]
    return prefer if prefer in found else (found[0] if found else "")


def _label(e: dict) -> str:
    ref = e.get("display_ref", "")
    return f"{e.get('ko_reference') or ref}" + (f" ({ref})" if e.get("ko_reference") and ref else "")


def check(client: InstagramClient, manifest: dict, day: date, now: datetime) -> Result:
    due = datetime.combine(day, POST_TIME, tzinfo=POST_TZ)
    when = f"{day.month}/{day.day}({WEEKDAY_KO[day.weekday()]}) 07:00 ET = {due.astimezone(KST):%H:%M} KST"
    posts = available_posts(manifest)
    all_posts = manifest.get("posts", {})
    expected = app_verse_for(day).verse_id
    left = runway(posts, day)
    until = day + timedelta(days=left - 1) if left else None
    ready = (f"카드 준비 {until.month}/{until.day} 까지({left}일)" if until else "카드 준비 0일")
    details = [f"확인한 날: {when}", f"앱 말씀: {expected}" + ("" if expected in posts else " (카드 없음)"), ready]

    try:
        media = client.recent_media(limit=15)
    except Exception as exc:  # noqa: BLE001 — 무엇이든 한 줄로 알린다. 토큰은 지운다
        msg = str(exc).replace(client.token, "***") if client.token else str(exc)
        kind = "Graph API" if isinstance(exc, GraphError) else type(exc).__name__
        return Result("error", day, f"⚠️ 인스타 게시 확인 못 함 — {kind}: {msg[:120]}",
                      details, expected=expected, runway=left)
    post = find_post(media, day)
    if not post:
        if now < due + POSTING_GRACE:
            return Result("pending", day, f"⏳ 인스타 {day.month}/{day.day} 몫은 아직 올리는 중일 수 있음 — 조금 뒤 다시 확인",
                          details, expected=expected, runway=left)
        last = next((m for m in media if m.get("media_product_type") == "FEED"), None)
        if last:
            details.append(f"마지막 피드 게시: {_when(last['timestamp']).astimezone(KST):%m/%d %H:%M} KST {last.get('permalink', '')}")
        return Result("missing", day, f"🚨 오늘 인스타 게시 확인 안 됨 — {when} 몫이 계정에 없습니다",
                      details, expected=expected, runway=left)

    caption = post.get("caption") or ""
    vid = identify(caption, all_posts, prefer=expected)
    title = _label(all_posts[vid]) if vid else (caption.splitlines()[0][:60] if caption else "(캡션 없음)")
    link = post.get("permalink") or post.get("id", "")
    notice = f"✅ 인스타 게시 완료({day.month}/{day.day}) — {title} · {link}"
    details.append(f"게시: {_when(post['timestamp']).astimezone(KST):%m/%d %H:%M} KST · {post.get('media_type')} · {vid or '말씀 모름'}")
    if vid and vid != expected:
        notice += f" · ⚠️ 앱 말씀({_label(all_posts[expected]) if expected in all_posts else expected}) 대신 올라감"
        details.append("앱 말씀 카드가 서버 매니페스트에 없어 대신 올렸다 — 서버 git pull·매니페스트 확인")
    if left < RUNWAY_WARN:
        notice += f" · ⚠️ {ready} — 자동 준비 확인 필요"
    return Result("posted", day, notice, details, permalink=link, verse_id=vid, expected=expected, runway=left)


def client_from_secret(path: Path = SECRET) -> InstagramClient:
    cfg = json.loads(path.read_text(encoding="utf-8"))
    # 이 맥의 파일은 api_host 를 "graph.facebook.com" 처럼 scheme 없이 적어 두었다 — InstagramClient 가 붙인다
    return InstagramClient(cfg["access_token"], str(cfg["ig_user_id"]), version=DEFAULT_VERSION,
                           host=cfg.get("api_host") or FACEBOOK_HOST)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Daily Verse 게시 확인 → Claude 알림 한 줄")
    ap.add_argument("--date", type=date.fromisoformat, help="이 날짜(미국 동부) 몫. 없으면 07:00 ET 가 지난 가장 최근 날")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--secret", type=Path, default=SECRET)
    args = ap.parse_args(argv)

    now = datetime.now(timezone.utc)
    day = args.date or check_day(now)
    try:
        client = client_from_secret(args.secret)
    except (OSError, KeyError, json.JSONDecodeError) as exc:
        res = Result("error", day, f"⚠️ 인스타 게시 확인 못 함 — 토큰 파일({args.secret.name}) 못 읽음: {type(exc).__name__}", [])
    else:
        res = check(client, load_manifest(MANIFEST), day, now)
    if args.json:
        print(json.dumps(res.as_json(), ensure_ascii=False, indent=1))
    else:
        print("알림: " + res.notice)
        for line in res.details:
            print("- " + line)
    return res.exit_code


if __name__ == "__main__":
    sys.exit(main())
