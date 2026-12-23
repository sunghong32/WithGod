"""인스타 댓글 답글 — 매일 21:30 예약 작업(`withgod-ig-post-check`)이 새 댓글을 모아 규칙대로 처리한다.

사용자 결정(12/2, 「섞어서」): 평범한 공감·칭찬 댓글은 바로 자동 답글, 기도 부탁·힘든 사연·비판·질문 같은 건
답글 초안만 만들어 Claude 알림으로 승인(「올려」)을 받고, 스팸은 숨긴다. 어느 쪽인지는 Claude 가 `COMMENTS.md`
를 보고 판단한다. 이 스크립트는 읽기·답글·숨김·기록과, 기계로 잡을 수 있는 규칙(링크·해시태그·홍보·기도 약속·
한국어 존댓말·길이)만 맡는다.

    cd backend && python3 -m instagram.comments scan                     # 새 댓글 + 승인 대기 초안
    cd backend && python3 -m instagram.comments reply <id> --auto --text "…"
    cd backend && python3 -m instagram.comments draft <id> --why "기도 부탁" --text "…"
    cd backend && python3 -m instagram.comments approve [<id>…] [--text "고친 답글"]
    cd backend && python3 -m instagram.comments drop <id> --why "…"       # 초안 버림(답글 안 함)
    cd backend && python3 -m instagram.comments hide <id> --why "스팸 링크"
    cd backend && python3 -m instagram.comments skip <id> --why "친구 태그만"
    cd backend && python3 -m instagram.comments log                      # 최근 7일 처리 기록

- 토큰은 post_check 와 같은 이 맥의 `backend/secrets/instagram.json`(`WITHGOD_REPO`). 권한 instagram_manage_comments.
- 기록은 `~/.local/share/withgod-ig-comments/state.json`(`IG_COMMENTS_STATE`) — 예약 작업 클론은 매번
  origin 으로 맞춰지니 밖에 둔다. `done`(답글·숨김·넘김한 댓글 id)과 `drafts`(승인 대기)를 담는다.
- 답글은 최상위 댓글에만 달 수 있어서, 스레드 안 답글에 답할 때는 그 최상위 댓글에 `@아이디` 로 단다.
  모든 답글은 `@아이디 ` 로 시작한다(앱에서 답글 달 때와 같다 — 없으면 붙인다).
- 답글 직전에 스레드를 다시 읽어, 그 댓글 뒤에 우리 답글이 이미 있으면(앱에서 손으로 단 경우) 달지 않는다.
- 종료 코드 0 = 됨, 1 = 오류·규칙 위반으로 거절, 3 = 이미 답한 댓글.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from dataclasses import asdict, dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

if __package__ in (None, ""):  # python3 backend/instagram/comments.py 로 불렀을 때
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from instagram.graph import GraphError, InstagramClient  # noqa: E402
from instagram.post_check import SECRET, client_from_secret  # noqa: E402

STATE = Path(os.environ.get("IG_COMMENTS_STATE", Path.home() / ".local/share/withgod-ig-comments/state.json"))
KST = ZoneInfo("Asia/Seoul")
OWN_DEFAULT = "withgod.app"
MEDIA_LIMIT = 30                 # 최근 게시물 몇 개까지 볼지(하루 1~2개 → 2주 남짓)
LOOKBACK = timedelta(days=14)    # 이보다 오래된 댓글엔 새로 답하지 않는다(늦은 답글은 어색하다)
AUTO_DAILY_CAP = 15              # 24시간 자동 답글 상한 — 넘으면 스팸 몰림·판단 오류 신호라 초안(승인)으로 돌린다
MAX_LEN = 300                    # 인스타 한도는 2,200자지만 답글은 한두 문장이다

_LINK = re.compile(r"https?://|www\.|\b[\w-]+\.(?:com|app|io|net|org|ly|me|co)\b", re.I)
_HASHTAG = re.compile(r"(?<![\w&])#\w")
_PROMO = re.compile(r"download|app ?store|play ?store|google play|link in (?:my |our )?bio|withgod", re.I)
# 실제로 기도하는 사람이 없는데 계정이 기도한다고 말하는 것 — 자동으로는 쓰지 않는다(사용자 승인 때만)
_PRAY_PROMISE = re.compile(
    r"\bpray(?:ing)? (?:for|with|over)\b|\b(?:will|'ll|’ll|we're|we’re|we are|i'm|i’m|i am) pray"
    r"|\bin (?:our|my) prayers\b|기도할게|기도하겠|기도드릴게|기도드리겠|기도하고 있", re.I)
_HANGUL = re.compile(r"[가-힣]")
_MENTION = re.compile(r"@[\w.]+")
_NOT_TEXT = re.compile(r"[^\w\s.,!?'\"’“”…~-]")   # 존댓말 검사 전에 이모지를 뺀다


class Refused(Exception):
    """규칙·상황 때문에 하지 않음(종료 코드 1)."""


class AlreadyDone(Exception):
    """이미 우리 답글이 있음(종료 코드 3)."""


# ── 규칙 검사 ─────────────────────────────────────────────────────

def check_reply(text: str, *, auto: bool) -> list[str]:
    """답글 문구의 결함. 빈 리스트면 통과. auto=True 면 자동 답글 전용 금지(홍보·기도 약속)도 본다."""
    body = _MENTION.sub("", text).strip()
    problems = []
    if not body:
        problems.append("답글이 비었음")
    if len(text) > MAX_LEN:
        problems.append(f"너무 김({len(text)}자 > {MAX_LEN})")
    if _LINK.search(body):
        problems.append("링크")
    if _HASHTAG.search(body):
        problems.append("해시태그")
    if _HANGUL.search(body):
        from notifications.interpretation import find_problems  # 한국어일 때만 — 사용자 대상 한국어는 존댓말
        problems += find_problems(_NOT_TEXT.sub("", body))
    if auto:
        if _PROMO.search(body):
            problems.append("앱 홍보·다운로드 언급(자동 답글 금지)")
        if _PRAY_PROMISE.search(body):
            problems.append("기도하겠다는 말(자동 답글 금지 — 초안으로 승인받을 것)")
    return problems


def with_mention(text: str, username: str) -> str:
    text = text.strip()
    if username and not text.lower().startswith(f"@{username.lower()}"):
        text = f"@{username} {text}"
    return text


# ── 기록 ──────────────────────────────────────────────────────────

def load_state(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        data = {}
    data.setdefault("done", {})
    data.setdefault("drafts", {})
    return data


def save_state(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(path)


def auto_replies_since(state: dict, since: datetime) -> int:
    return sum(1 for d in state["done"].values()
               if d.get("action") == "replied" and d.get("auto") and datetime.fromisoformat(d["at"]) >= since)


# ── 새 댓글 모으기 ────────────────────────────────────────────────

def _ts(s: str) -> datetime:
    return datetime.strptime(s, "%Y-%m-%dT%H:%M:%S%z")


def _kst(s: str) -> str:
    return f"{_ts(s).astimezone(KST):%m/%d %H:%M} KST"


def _short(s: str, n: int = 60) -> str:
    s = " ".join((s or "").split())
    return s if len(s) <= n else s[:n - 1] + "…"


@dataclass
class Item:
    id: str              # 답할 댓글(최상위 또는 스레드 안 답글)
    thread: str          # 답글을 달 최상위 댓글
    username: str
    text: str
    timestamp: str
    permalink: str
    post: str            # 게시물 캡션 앞부분 — 무슨 게시물에 단 댓글인지
    context: list[str] = field(default_factory=list)   # 같은 스레드의 다른 말(시간순)
    draft: dict | None = None


def waiting_in_thread(top: dict, own: str) -> tuple[dict | None, list[dict]]:
    """스레드에서 우리 마지막 말 뒤에 남이 쓴 가장 최근 말(답할 것)과 스레드 전체(시간순)."""
    msgs = [top] + sorted((top.get("replies") or {}).get("data") or [], key=lambda m: m.get("timestamp", ""))
    if top.get("hidden"):
        return None, msgs
    last_own = max((i for i, m in enumerate(msgs) if m.get("username") == own), default=-1)
    waiting = [m for m in msgs[last_own + 1:] if m.get("username") != own and not m.get("hidden")]
    return (waiting[-1] if waiting else None), msgs


def scan(client: InstagramClient, own: str, state: dict, now: datetime) -> tuple[list[Item], list[str]]:
    """(답할 댓글들, 앱에서 이미 답해 정리한 초안 알림들). state 의 drafts 를 정리하니 부른 뒤 저장한다."""
    items: list[Item] = []
    seen: set[str] = set()
    for m in client.recent_media(limit=MEDIA_LIMIT):
        if not m.get("comments_count"):
            continue
        post = _short((m.get("caption") or "").replace("\n", " / "), 160)
        for top in client.media_comments(m["id"]):
            target, msgs = waiting_in_thread(top, own)
            seen.update(x["id"] for x in msgs)
            if not target or target["id"] in state["done"]:
                continue
            draft = state["drafts"].get(target["id"])
            if not draft and now - _ts(target["timestamp"]) > LOOKBACK:
                continue
            context = [f"{'(우리) ' if x.get('username') == own else ''}@{x.get('username')} · {_kst(x['timestamp'])}: "
                       f"{_short(x.get('text', ''), 200)}" for x in msgs if x is not target]
            items.append(Item(target["id"], top["id"], target.get("username", ""), target.get("text", ""),
                              target["timestamp"], m.get("permalink", ""), post, context, draft))
    # 초안을 기다리던 댓글에 우리 답글이 생겼으면(앱에서 직접 답함) 끝난 것으로 옮긴다
    open_ids = {i.id for i in items}
    resolved = []
    for cid in list(state["drafts"]):
        if cid in seen and cid not in open_ids:
            d = state["drafts"].pop(cid)
            state["done"][cid] = {**d, "action": "answered-in-app", "at": now.isoformat()}
            resolved.append(f"@{d.get('username')} 「{_short(d.get('comment', ''), 40)}」 — 앱에서 이미 답해 초안을 치움")
    return items, resolved


def render_scan(items: list[Item], resolved: list[str]) -> str:
    new = [i for i in items if not i.draft]
    drafts = [i for i in items if i.draft]
    lines = [f"새 댓글 {len(new)}개 · 승인 대기 {len(drafts)}개" if items else "새 댓글 없음 · 승인 대기 없음"]
    for n, i in enumerate(new, 1):
        lines.append(f"\n[새 {n}] id={i.id} · {i.permalink}")
        lines.append(f"  게시물: {i.post}")
        lines += [f"  (스레드) {c}" for c in i.context]
        lines.append(f"  ▶ @{i.username} · {_kst(i.timestamp)}: {i.text}")
    for n, i in enumerate(drafts, 1):
        d = i.draft or {}
        lines.append(f"\n[승인 대기 {n}] id={i.id} · {i.permalink} · 이유: {d.get('why', '')}")
        lines += [f"  (스레드) {c}" for c in i.context]
        lines.append(f"  ▶ @{i.username} · {_kst(i.timestamp)}: {i.text}")
        lines.append(f"  초안: {d.get('text', '')}")
    lines += [f"\n정리: {r}" for r in resolved]
    return "\n".join(lines)


# ── 처리 ──────────────────────────────────────────────────────────

def _record(target: dict, **extra) -> dict:
    return {"username": target.get("username", ""), "comment": target.get("text", ""),
            "permalink": (target.get("media") or {}).get("permalink", ""), **extra}


def reply(client: InstagramClient, own: str, state: dict, cid: str, text: str, *, auto: bool,
          now: datetime, approved: bool = False, force: bool = False) -> str:
    """답글을 단다 → 답글 id. 규칙 위반·우리 댓글·숨긴 댓글이면 Refused, 이미 답했으면 AlreadyDone."""
    target = client.comment(cid)
    if target.get("username") == own:
        raise Refused("우리 계정의 댓글이다")
    if target.get("hidden"):
        raise Refused("숨긴 댓글이다")
    thread_id = target.get("parent_id") or cid
    thread = client.comment(thread_id, replies=True)
    after = _ts(target["timestamp"])
    for r in (thread.get("replies") or {}).get("data") or []:
        if r.get("username") == own and _ts(r["timestamp"]) >= after:
            state["drafts"].pop(cid, None)
            state["done"][cid] = _record(target, action="answered-in-app", text=r.get("text", ""), at=now.isoformat())
            raise AlreadyDone(f"이미 답함({_kst(r['timestamp'])}): {_short(r.get('text', ''))}")
    text = with_mention(text, target.get("username", ""))
    problems = [] if force else check_reply(text, auto=auto)
    if problems:
        raise Refused("답글 규칙: " + ", ".join(problems))
    if auto and auto_replies_since(state, now - timedelta(hours=24)) >= AUTO_DAILY_CAP:
        raise Refused(f"24시간 자동 답글 {AUTO_DAILY_CAP}개를 넘김 — 초안(draft)으로 승인받을 것")
    reply_id = client.reply_comment(thread_id, text)
    state["drafts"].pop(cid, None)
    state["done"][cid] = _record(target, action="replied", auto=auto, approved=approved, text=text,
                                 reply_id=reply_id, at=now.isoformat())
    return reply_id


def draft(client: InstagramClient, own: str, state: dict, cid: str, text: str, why: str, now: datetime) -> str:
    """승인 대기 초안을 남긴다 → 알림 한 줄."""
    target = client.comment(cid)
    if target.get("username") == own:
        raise Refused("우리 계정의 댓글이다")
    text = with_mention(text, target.get("username", ""))
    problems = check_reply(text, auto=False)
    if problems:
        raise Refused("답글 규칙: " + ", ".join(problems))
    state["drafts"][cid] = _record(target, text=text, why=why, at=now.isoformat())
    return f"✋ 답글 승인 대기 — @{target.get('username')} 「{_short(target.get('text', ''), 50)}」({why})"


def hide(client: InstagramClient, own: str, state: dict, cid: str, why: str, now: datetime) -> None:
    target = client.comment(cid)
    if target.get("username") == own:
        raise Refused("우리 계정의 댓글이다")
    client.hide_comment(cid)
    state["drafts"].pop(cid, None)
    state["done"][cid] = _record(target, action="hidden", why=why, at=now.isoformat())


def skip(client: InstagramClient, state: dict, cid: str, why: str, now: datetime) -> None:
    d = state["drafts"].pop(cid, None)
    rec = d or _record(client.comment(cid))
    state["done"][cid] = {**rec, "action": "skipped", "why": why, "at": now.isoformat()}


def render_log(state: dict, since: datetime) -> str:
    rows = sorted(((datetime.fromisoformat(d["at"]), cid, d) for cid, d in state["done"].items()
                   if datetime.fromisoformat(d["at"]) >= since), key=lambda r: r[0])
    label = {"replied": "답글", "hidden": "숨김", "skipped": "넘김", "answered-in-app": "앱에서 답함"}
    lines = []
    for at, cid, d in rows:
        kind = label.get(d.get("action"), d.get("action"))
        if d.get("action") == "replied":
            kind += "(자동)" if d.get("auto") else "(승인)"
        lines.append(f"{at.astimezone(KST):%m/%d %H:%M} {kind} @{d.get('username')} 「{_short(d.get('comment', ''), 40)}」"
                     + (f" → {_short(d.get('text', ''), 80)}" if d.get("text") else "")
                     + (f" ({d['why']})" if d.get("why") else ""))
    for cid, d in state["drafts"].items():
        lines.append(f"승인 대기 id={cid} @{d.get('username')} 「{_short(d.get('comment', ''), 40)}」 → {_short(d.get('text', ''), 80)}")
    return "\n".join(lines) or "기록 없음"


# ── CLI ──────────────────────────────────────────────────────────

def load_client(secret: Path) -> tuple[InstagramClient, str]:
    cfg = json.loads(secret.read_text(encoding="utf-8"))
    return client_from_secret(secret), str(cfg.get("username") or OWN_DEFAULT)


def main(argv: list[str] | None = None, *, client: InstagramClient | None = None, own: str = "",
         now: datetime | None = None) -> int:
    ap = argparse.ArgumentParser(description="인스타 댓글 답글(자동·승인·숨김)")
    ap.add_argument("--state", type=Path, default=STATE)
    ap.add_argument("--secret", type=Path, default=SECRET)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("scan", help="새 댓글과 승인 대기 초안")
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("reply", help="답글 달기")
    p.add_argument("id")
    p.add_argument("--text", required=True)
    p.add_argument("--auto", action="store_true", help="자동 답글(자동 전용 금지 규칙·24시간 상한을 본다)")
    p = sub.add_parser("draft", help="승인 대기 초안")
    p.add_argument("id")
    p.add_argument("--text", required=True)
    p.add_argument("--why", required=True)
    p = sub.add_parser("approve", help="초안 승인 → 답글 (id 없으면 모든 초안)")
    p.add_argument("ids", nargs="*")
    p.add_argument("--text", help="고친 답글(초안 하나일 때만)")
    p.add_argument("--force", action="store_true", help="문구 규칙 검사를 건너뜀(사용자가 그 문구를 직접 준 경우만)")
    for name, help_ in (("drop", "초안 버림(답글 안 함)"), ("hide", "숨기기(스팸·욕설)"), ("skip", "답글 없이 넘김")):
        p = sub.add_parser(name, help=help_)
        p.add_argument("id")
        p.add_argument("--why", required=True)
    p = sub.add_parser("log", help="최근 처리 기록")
    p.add_argument("--days", type=int, default=7)
    args = ap.parse_args(argv)

    now = now or datetime.now(timezone.utc)
    state = load_state(args.state)
    if args.cmd == "log":
        print(render_log(state, now - timedelta(days=args.days)))
        return 0
    try:
        if client is None:
            client, own = load_client(args.secret)
        own = own or OWN_DEFAULT
    except (OSError, KeyError, json.JSONDecodeError) as exc:
        print(f"⚠️ 인스타 댓글 확인 못 함 — 토큰 파일({args.secret.name}) 못 읽음: {type(exc).__name__}")
        return 1

    code = 0
    try:
        if args.cmd == "scan":
            items, resolved = scan(client, own, state, now)
            if args.json:
                print(json.dumps({"items": [asdict(i) for i in items], "resolved": resolved}, ensure_ascii=False, indent=1))
            else:
                print(render_scan(items, resolved))
        elif args.cmd == "reply":
            rid = reply(client, own, state, args.id, args.text, auto=args.auto, now=now)
            print(f"답글 달림 id={rid} ({'자동' if args.auto else '수동'})")
        elif args.cmd == "draft":
            print(draft(client, own, state, args.id, args.text, args.why, now))
        elif args.cmd == "approve":
            ids = args.ids or list(state["drafts"])
            if not ids:
                print("승인 대기 초안 없음")
            if args.text and len(ids) != 1:
                raise Refused("--text 는 초안 하나에만 쓸 수 있다 — id 를 하나 주세요")
            for cid in ids:
                d = state["drafts"].get(cid)
                if not d and not args.text:
                    print(f"⚠️ id={cid}: 초안 없음(--text 로 답글을 주거나 scan 으로 id 확인)")
                    code = 1
                    continue
                try:
                    rid = reply(client, own, state, cid, args.text or d["text"], auto=False, now=now,
                                approved=True, force=args.force)
                    print(f"답글 달림 id={rid} · @{(d or {}).get('username', '')}")
                except AlreadyDone as exc:
                    print(f"id={cid}: {exc}")
                    code = code or 3
                except Refused as exc:
                    print(f"⚠️ id={cid}: {exc}")
                    code = 1
        elif args.cmd == "drop":
            skip(client, state, args.id, f"초안 버림: {args.why}", now)
            print(f"초안 버림 id={args.id}")
        elif args.cmd == "hide":
            hide(client, own, state, args.id, args.why, now)
            print(f"숨김 id={args.id} ({args.why})")
        elif args.cmd == "skip":
            skip(client, state, args.id, args.why, now)
            print(f"넘김 id={args.id} ({args.why})")
    except AlreadyDone as exc:
        print(str(exc))
        code = 3
    except Refused as exc:
        print(f"⚠️ {exc}")
        code = 1
    except GraphError as exc:  # 메시지는 토큰을 지운 것만 담는다
        print(f"⚠️ 인스타 댓글 API 오류 — {exc}")
        code = 1
    finally:
        save_state(args.state, state)
    return code


if __name__ == "__main__":
    sys.exit(main())
