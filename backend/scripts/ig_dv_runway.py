#!/usr/bin/env python3
"""Daily Verse 카드가 며칠 남았는지 보고, 다음 묶음에 넣을 말씀을 뽑는다 (이슈 #62).

카드는 한 번에 다 만들지 않고 몇 주치씩 미리 만든다(12/15 사용자 결정). 남은 날이 바닥나기 전에
이 맥의 예약 작업 `withgod-ig-dv-prepare`(월·목 14:00 KST)가 다음 묶음을 만든다 — 12/12~14 에
준비분이 떨어져 사흘 동안 게시가 비었던 일 때문이다.

    python scripts/ig_dv_runway.py status          # 남은 날 + (모자라면) 주제를 정할 말씀 목록
    python scripts/ig_dv_runway.py status --json
    python scripts/ig_dv_runway.py add pro-15-1=#peace mat-7-1=#love

status 종료 코드: 0 = 넉넉함(--min-days 이상), 3 = 다음 묶음을 만들 때.
다음 묶음 = 오늘부터 --min-days + --batch-days 일 안에 앱 차례인 말씀 중 카드가 없는 것(절기 고정 말씀 포함 —
app_verse_for 가 앱과 같은 규칙으로 고른다). 주제(topic)가 이미 있는 말씀은 다시 빌드만 하면 된다.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from instagram.caption import TOPIC_PAIRS  # noqa: E402
from instagram.daily_post import POST_TZ, available_posts, runway  # noqa: E402
from instagram.posts import COPY_JSON, MANIFEST, en_note, load_daily_verses, load_manifest  # noqa: E402
from instagram.selection import app_verse_for  # noqa: E402

MIN_DAYS = 21      # 이보다 적게 남으면 다음 묶음 — 월·목 실행이라 한 번 걸러도 17일은 남는다
BATCH_DAYS = 28    # 한 번에 4주치쯤 더


def plan(today: date, manifest: dict, copy: dict, min_days: int = MIN_DAYS,
         batch_days: int = BATCH_DAYS) -> dict:
    """{today, runway, until, due, needs: [{date, verse_id, has_topic}]} — needs 는 말씀마다 처음 나오는 날 하나."""
    posts = available_posts(manifest)
    left = runway(posts, today, limit=400)
    needs, seen = [], set()
    for k in range(min_days + batch_days):
        day = today + timedelta(days=k)
        vid = app_verse_for(day).verse_id
        if vid in posts or vid in seen:
            continue
        seen.add(vid)
        needs.append({"date": day.isoformat(), "verse_id": vid, "has_topic": vid in copy})
    until = today + timedelta(days=left - 1) if left else None
    return {"today": today.isoformat(), "runway": left, "until": until.isoformat() if until else None,
            "due": left < min_days, "needs": needs}


def _describe(needs: list[dict]) -> list[dict]:
    """주제를 고를 재료 — 영어 본문(앱과 같은 변환)과 앱 영어 풀이 앞부분."""
    from instagram.posts import localize_all

    items = {i["verse_id"]: i for i in load_daily_verses()}
    todo = [items[n["verse_id"]] for n in needs if n["verse_id"] in items]
    en = localize_all(todo) if todo else {}
    intl = json.loads((Path(__file__).resolve().parent.parent / "notifications" /
                       "daily_interpretations_intl.json").read_text(encoding="utf-8"))
    out = []
    for n in needs:
        item, e = items.get(n["verse_id"]), en.get(n["verse_id"], {})
        note = en_note(n["verse_id"], item["text"], intl) if item else ""
        out.append({**n, "ref": e.get("ref") or (item or {}).get("reference", ""),
                    "text": e.get("text", ""), "note": note[:300]})
    return out


def cmd_status(args: argparse.Namespace) -> int:
    today = args.today or datetime.now(POST_TZ).date()
    copy = json.loads(COPY_JSON.read_text(encoding="utf-8")) if COPY_JSON.exists() else {}
    p = plan(today, load_manifest(MANIFEST), copy, args.min_days, args.batch_days)
    if p["due"]:
        p["needs"] = _describe(p["needs"])
    if args.json:
        print(json.dumps(p, ensure_ascii=False, indent=1))
        return 3 if p["due"] else 0
    until = date.fromisoformat(p["until"]) if p["until"] else None
    ready = f"{until.month}/{until.day} 까지({p['runway']}일)" if until else "0일"
    if not p["due"]:
        print(f"넉넉함: 카드 준비 {ready} — 기준 {args.min_days}일")
        return 0
    print(f"다음 묶음 만들 때: 카드 준비 {ready} — 기준 {args.min_days}일. 준비할 말씀 {len(p['needs'])}개")
    print(f"주제는 이 안에서 하나씩: {' '.join(TOPIC_PAIRS)}")
    for n in p["needs"]:
        mark = "(주제 있음 — 빌드만)" if n["has_topic"] else ""
        print(f"\n## {n['date']} {n['verse_id']} · {n['ref']} {mark}\n   {n['text']}\n   풀이: {n['note']}")
    return 3


def cmd_add(args: argparse.Namespace) -> int:
    copy = json.loads(COPY_JSON.read_text(encoding="utf-8")) if COPY_JSON.exists() else {}
    known = {i["verse_id"] for i in load_daily_verses()}
    problems, new = [], {}
    for pair in args.pairs:
        vid, _, topic = pair.partition("=")
        vid, topic = vid.strip(), topic.strip()
        if not topic.startswith("#"):
            topic = "#" + topic
        if vid not in known:
            problems.append(f"목록에 없는 verse_id: {vid}")
        elif topic not in TOPIC_PAIRS:
            problems.append(f"{vid}: 모르는 주제 {topic} — {' '.join(TOPIC_PAIRS)}")
        elif vid in copy and not args.replace:
            problems.append(f"{vid}: 이미 주제 {copy[vid]['topic']} (바꾸려면 --replace)")
        else:
            new[vid] = topic
    if problems:
        print("\n".join(problems))
        return 1
    for vid, topic in new.items():
        copy[vid] = {"topic": topic}
    COPY_JSON.write_text(json.dumps(copy, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"주제 {len(new)}개 → {COPY_JSON.name} (모두 {len(copy)}개)")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    st = sub.add_parser("status", help="남은 날과 다음 묶음에 넣을 말씀")
    st.add_argument("--json", action="store_true")
    st.add_argument("--min-days", type=int, default=MIN_DAYS)
    st.add_argument("--batch-days", type=int, default=BATCH_DAYS)
    st.add_argument("--today", type=date.fromisoformat, help="기준 날짜(미국 동부). 없으면 지금")
    ad = sub.add_parser("add", help="말씀에 주제 넣기 — verse_id=#topic …")
    ad.add_argument("pairs", nargs="+")
    ad.add_argument("--replace", action="store_true")
    args = ap.parse_args(argv)
    return cmd_status(args) if args.cmd == "status" else cmd_add(args)


if __name__ == "__main__":
    raise SystemExit(main())
