#!/usr/bin/env python3
"""Daily Verse 인스타 카드를 미리 만든다 — 성경 지면 렌더 + 캡션 검사 + S3 업로드 + 매니페스트 (이슈 #62).

이 맥에서만 돈다(Chrome 헤드리스로 카드를 찍는다). 운영 서버는 결과물(매니페스트 + S3 이미지)만 쓴다.

    python scripts/build_ig_daily_posts.py --only pro-10-25,mat-6-28   # 몇 개만 찍고 캡션 출력(시험)
    python scripts/build_ig_daily_posts.py                              # 카피가 있는 말씀 전부 + 매니페스트
    python scripts/build_ig_daily_posts.py --upload                     # + S3 에 없는 카드 올리기
    python scripts/build_ig_daily_posts.py --only jas-1-5 --grid        # + 프로필 그리드 미리보기(build/grid.jpg)

한 게시물 = 성경 지면 한 장(12/7 사용자 결정 — card.py). 앱 풀이는 캡션에 싣는다(caption.build_caption).
재료: 목록(daily_verses.json) · 영어 본문(앱과 같은 변환) · WEB 원문 앞뒤 절 · 영어 풀이 검토본 ·
주제 해시태그(instagram/copy_en.json — 말씀마다 `topic` 하나).
카드는 `instagram/build/slides/` 에 쌓인다. S3 키는 카드 내용 지문이라 바뀐 장만 새로 올라간다.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from instagram.caption import build_caption, find_post_problems  # noqa: E402
from instagram.posts import (  # noqa: E402
    MANIFEST, en_note, image_key, load_copy, load_daily_verses, localize_all, manifest_entry, page_context,
)

INSTAGRAM = Path(__file__).resolve().parent.parent / "instagram"
BUILD_DIR = INSTAGRAM / "build"
SLIDES_DIR = BUILD_DIR / "slides"
# 카드 틀(card.py 의 CSS·HTML)을 바꾸면 올린다 — 지문이 바뀌어 모든 장을 다시 올린다.
TEMPLATE_VERSION = "6"
DEFAULT_BUCKET = "with-god-ig-cards"
S3_REGION = "ap-northeast-2"


def page_slide(entry: dict) -> dict:
    """매니페스트 항목 → 성경 지면 한 장(card.slide_html 의 재료)."""
    ctx = page_context(entry["ref"])
    return {"kind": "page", "head": ctx["head"], "ref": entry["display_ref"],
            "prev": ctx["prev"], "main": ctx["main"], "next": ctx["next"]}


def slide_digest(slide: dict) -> str:
    h = hashlib.sha256((TEMPLATE_VERSION + json.dumps(slide, sort_keys=True, ensure_ascii=False)).encode())
    return h.hexdigest()


def upload(files: dict[str, Path], bucket: str) -> int:
    """{S3 키: 로컬 파일} 중 S3 에 없는 것만 올린다."""
    import boto3
    from botocore.exceptions import ClientError

    s3 = boto3.client("s3", region_name=S3_REGION)
    sent = 0
    for key, path in files.items():
        try:
            s3.head_object(Bucket=bucket, Key=key)
            continue  # 같은 지문 = 같은 장이 이미 있다
        except ClientError as exc:
            if exc.response.get("Error", {}).get("Code") not in ("404", "NoSuchKey", "NotFound"):
                raise
        s3.upload_file(str(path), bucket, key,
                       ExtraArgs={"ContentType": "image/jpeg", "CacheControl": "public, max-age=31536000"})
        sent += 1
    return sent


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--only", help="쉼표로 구분한 verse_id 만(매니페스트는 건드리지 않는다)")
    ap.add_argument("--upload", action="store_true", help="S3 에 없는 카드를 올린다")
    ap.add_argument("--bucket", default=os.environ.get("IG_S3_BUCKET", DEFAULT_BUCKET))
    ap.add_argument("--no-render", action="store_true", help="이미 찍어 둔 카드를 쓴다")
    ap.add_argument("--grid", action="store_true", help="프로필 그리드 미리보기(build/grid.jpg, 목록 순서 9개까지)")
    args = ap.parse_args()

    items = load_daily_verses()
    copies = load_copy()
    only = [v.strip() for v in args.only.split(",")] if args.only else None
    if only:
        unknown = set(only) - {i["verse_id"] for i in items}
        if unknown:
            raise SystemExit(f"목록에 없는 verse_id: {sorted(unknown)}")
    stale = set(copies) - {i["verse_id"] for i in items}
    if stale:
        print(f"참고: 목록에서 빠진 말씀의 카피 {len(stale)}개 — {sorted(stale)[:5]}")
    targets = [i for i in items if (not only or i["verse_id"] in only) and i["verse_id"] in copies]
    en = localize_all(targets)
    intl = json.loads((Path(__file__).resolve().parent.parent / "notifications" /
                       "daily_interpretations_intl.json").read_text(encoding="utf-8"))

    entries, jobs, files, problems = {}, [], {}, []
    for item in targets:
        vid = item["verse_id"]
        note = en_note(vid, item["text"], intl)
        if not note:
            problems.append(f"{vid} 영어 풀이 없음")
            continue
        e = manifest_entry(item, en[vid], copies[vid], note)
        problems += [f"{vid} {p}" for p in find_post_problems(e)]
        try:
            slide = page_slide(e)
        except ValueError as exc:
            problems.append(f"{vid} 지면: {exc}")
            continue
        key = image_key(f"{vid}-1", slide_digest(slide))
        path = SLIDES_DIR / f"{vid}-1.jpg"
        jobs.append((slide, path))
        files[key] = path
        e["images"], e["alt_texts"] = [key], [e["alt_text"]]
        entries[vid] = e
    if problems:
        print(f"문제 {len(problems)}건:")
        for p in problems[:60]:
            print("  ", p)
        return 1

    if not args.no_render:
        from instagram.card import render_slides

        print(f"{len(entries)}개 게시물 렌더 → {SLIDES_DIR}")
        render_slides(jobs)
    if args.grid:
        from instagram.card import grid_preview

        print("그리드:", grid_preview([p for _, p in jobs][:9], BUILD_DIR / "grid.jpg"))

    if args.upload:
        print(f"S3 업로드 {upload(files, args.bucket)}장 (s3://{args.bucket}/cards/)")
    if only:
        for vid, e in entries.items():
            print(f"\n===== {vid} · {e['display_ref']}")
            print(build_caption(verse_text=e["text"], ref=e["display_ref"], note=e["note"], topic=e["topic"]))
        return 0

    MANIFEST.write_text(json.dumps({
        "version": 3,
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "template_version": TEMPLATE_VERSION,
        "posts": entries,
    }, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"매니페스트 {len(entries)}개(목록 {len(items)}개 중) → {MANIFEST}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
