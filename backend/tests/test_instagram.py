"""인스타그램 Daily Verse 자동 게시 (이슈 #62) — 캡션 규칙·말씀 고르기·토큰·게시 흐름·매니페스트."""

import io
import json
import os
import stat
import tempfile
import unittest
import urllib.error
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

from instagram import daily_post, post_check
from instagram.caption import (
    APP_LINE, CAPTION_MAX, TOPIC_PAIRS, build_caption, display_ref, find_caption_problems, find_post_problems,
)
from instagram.graph import INSTAGRAM_HOST, GraphError, InstagramClient, TokenStore
from instagram.posts import COPY_JSON, MANIFEST, card_text, load_copy, load_daily_verses
from instagram.selection import REPEAT_WINDOW_DAYS, app_verse_for, pick_verse_id
from notifications.verse_provider import _HOLIDAY_ONLY, text_fingerprint


class CaptionTest(unittest.TestCase):
    """캡션 — 말씀이 먼저, 앱 풀이는 그 아래, AI 표기·훅·요청 줄 없음(12/7 성경 지면으로 바꾸며)."""

    def test_caption_shape(self):
        caption = build_caption(verse_text="Don’t be afraid.", ref="Isaiah 41:10", note="A note.", topic="#courage")
        self.assertEqual(caption, "“Don’t be afraid.”\nIsaiah 41:10 (WEB)\n\nWhat it can mean today:\nA note.\n\n"
                                  "#bibleverse #dailybibleverse #courage #bebrave #christianencouragement")
        self.assertEqual(find_caption_problems(caption), [])
        for gone in ("written with AI", "Swipe", "Save this", "WithGod"):
            self.assertNotIn(gone, caption)
        self.assertTrue(find_caption_problems(caption + "x" * CAPTION_MAX))
        with self.assertRaises(ValueError):
            build_caption(verse_text="t", ref="r", note="n", topic="#nope")

    def test_app_line_goes_before_hashtags(self):
        caption = build_caption(verse_text="Rest.", ref="Psalm 4:8", note="N.", topic="#rest", app_line=APP_LINE)
        self.assertTrue(caption.endswith(f"N.\n\n{APP_LINE}\n\n#bibleverse #dailybibleverse #rest #burnout "
                                         "#christianencouragement"))
        self.assertEqual(find_caption_problems(caption), [])

    def test_long_verse_first_line_is_fine(self):
        # 말씀으로 시작하니 첫 줄이 125자를 넘어도 된다(피드가 접을 뿐)
        caption = build_caption(verse_text="w " * 90, ref="Isaiah 58:6", note="N.", topic="#hope")
        self.assertEqual(find_caption_problems(caption), [])

    def test_hashtags_five_with_bibleverse(self):
        caption = build_caption(verse_text="Rest.", ref="Psalm 4:8", note="N.", topic="#rest")
        tags = caption.rsplit("\n", 1)[1].split()
        self.assertEqual(len(tags), 5)
        self.assertEqual(tags[0], "#bibleverse")
        three = caption.rsplit("\n", 1)[0] + "\n#bibleverse #dailybibleverse #rest"
        self.assertTrue(any("해시태그 3개" in p for p in find_caption_problems(three)))
        six = caption + " #faith"
        self.assertTrue(any("해시태그 6개" in p for p in find_caption_problems(six)))
        no_bv = caption.replace("#bibleverse", "#scripture")
        self.assertIn("#bibleverse 없음", find_caption_problems(no_bv))

    def test_ads_and_self_harm_are_caught(self):
        for note in ("Daily verses, no ads.", "For when you want to die.", "Rest — then rise."):
            caption = build_caption(verse_text="Rest.", ref="Psalm 4:8", note=note, topic="#rest")
            self.assertTrue(find_caption_problems(caption), note)

    def test_dash_inside_scripture_quote_is_allowed(self):
        # WEB 원문의 줄표(고전 13:13)는 그대로 — 줄표 검사는 풀이·안내 줄만
        verse = "But now faith, hope, and love remain—these three. The greatest of these is love."
        caption = build_caption(verse_text=verse, ref="1 Corinthians 13:13", note="Love lasts.", topic="#love")
        self.assertEqual(find_caption_problems(caption), [])
        caption = build_caption(verse_text=verse, ref="1 Corinthians 13:13", note="Love — lasts.", topic="#love")
        self.assertIn("긴 줄표(—)", find_caption_problems(caption))

    def test_post_needs_a_note(self):
        e = {"text": "Rest.", "display_ref": "Psalm 4:8", "note": "", "topic": "#rest", "alt_text": "a"}
        self.assertIn("풀이 없음", find_post_problems(e))
        e["note"] = "N."
        self.assertEqual(find_post_problems(e), [])

    def test_display_ref_and_card_text(self):
        self.assertEqual(display_ref("Psalms 34:18"), "Psalm 34:18")
        self.assertEqual(display_ref("Psalms 40:1-2"), "Psalm 40:1–2")
        self.assertEqual(display_ref("1 John 4:18"), "1 John 4:18")
        self.assertEqual(card_text("They don’t toil, neither do they spin,"),
                         "They don’t toil, neither do they spin…")
        self.assertEqual(card_text("and slow to anger;"), "and slow to anger…")
        self.assertEqual(card_text("Rest."), "Rest.")


class SelectionTest(unittest.TestCase):
    def setUp(self):
        self.items = load_daily_verses()
        self.all_ids = {i["verse_id"] for i in self.items}

    def test_same_as_app_verse(self):
        for d in (date(2026, 11, 10), date(2026, 11, 26), date(2027, 3, 3)):
            vid, reason = pick_verse_id(d, {}, self.all_ids)
            self.assertEqual((vid, reason), (app_verse_for(d).verse_id, "app"))

    def test_holiday_only_verse_only_on_its_day(self):
        self.assertEqual(pick_verse_id(date(2026, 12, 25), {}, self.all_ids)[0], "luk-2-14")
        start = date(2026, 1, 1)
        picked = {pick_verse_id(start + timedelta(n), {}, self.all_ids)[0] for n in range(400)
                  if (start + timedelta(n)).timetuple()[1:3] != (12, 25)}
        self.assertFalse(picked & _HOLIDAY_ONLY)

    def test_recent_verse_is_posted_anyway(self):
        # 런칭 게시물 등으로 최근에 올렸어도 앱 말씀을 그대로 올린다(11/12 사용자 결정)
        d = date(2026, 11, 12)
        app = app_verse_for(d).verse_id
        recent = {app: (d - timedelta(days=1)).isoformat()}
        self.assertEqual(pick_verse_id(d, recent, self.all_ids), (app, "app"))

    def test_missing_from_manifest(self):
        d = date(2026, 11, 12)
        app = app_verse_for(d).verse_id
        vid, reason = pick_verse_id(d, {}, self.all_ids - {app})
        self.assertEqual(reason, f"missing:{app}")
        self.assertIn(vid, self.all_ids)
        # 대신 올릴 말씀은 반 바퀴쯤 떨어진 것 — 다음 날 앱 말씀은 그대로 다음 차례
        rotation = [i["verse_id"] for i in self.items if i["verse_id"] not in _HOLIDAY_ONLY]
        gap = (rotation.index(vid) - rotation.index(app)) % len(rotation)
        self.assertGreater(min(gap, len(rotation) - gap), REPEAT_WINDOW_DAYS)
        nxt = d + timedelta(days=1)
        self.assertEqual(pick_verse_id(nxt, {vid: d.isoformat()}, self.all_ids - {app}),
                         (app_verse_for(nxt).verse_id, "app"))
        # 최근에 올린 말씀은 대신 올릴 후보에서 빠진다
        self.assertNotEqual(pick_verse_id(d, {vid: d.isoformat()}, self.all_ids - {app})[0], vid)

    def test_missing_never_borrows_an_upcoming_verse(self):
        # 2주치만 준비됐을 때 오늘 말씀이 빠지면, 곧 차례가 올 말씀을 당겨 쓰지 않고 실패한다
        d = date(2026, 11, 12)
        soon = {app_verse_for(d + timedelta(days=k)).verse_id for k in range(1, 15)}
        with self.assertRaises(RuntimeError):
            pick_verse_id(d, {}, soon)


# ── Graph API 가짜 ──────────────────────────────────────────────

class FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


class FakeGraph:
    """urlopen 대역 — (메서드, 경로) 별 응답을 돌려주고 호출을 모은다."""

    def __init__(self, routes):
        self.routes = routes
        self.calls = []

    def __call__(self, req, timeout=None):
        from urllib.parse import parse_qs, urlparse

        u = urlparse(req.full_url)
        params = parse_qs(u.query or (req.data or b"").decode())
        path = u.path.split("/", 2)[-1] if u.path.startswith("/v") else u.path.lstrip("/")
        self.calls.append((req.get_method(), path, {k: v[0] for k, v in params.items()}))
        out = self.routes.get((req.get_method(), path))
        if callable(out):
            out = out()
        if isinstance(out, Exception):
            raise out
        if out is None:
            raise AssertionError(f"예상 못 한 호출 {req.get_method()} {path}")
        return FakeResponse(json.dumps(out).encode())


def http_error(code, message, token="SECRET"):
    body = json.dumps({"error": {"message": f"{message} {token}", "code": 190}}).encode()
    return urllib.error.HTTPError("u", code, "err", {}, io.BytesIO(body))


class GraphClientTest(unittest.TestCase):
    def test_publish_flow(self):
        statuses = iter([{"status_code": "IN_PROGRESS"}, {"status_code": "FINISHED"}])
        fake = FakeGraph({
            ("GET", "me"): {"user_id": "17841", "username": "withgod.app"},
            ("POST", "17841/media"): {"id": "C1"},
            ("GET", "C1"): lambda: next(statuses),
            ("POST", "17841/media_publish"): {"id": "M1"},
            ("GET", "M1"): {"permalink": "https://www.instagram.com/p/x/"},
        })
        sleeps = []
        c = InstagramClient("SECRET", host=INSTAGRAM_HOST, opener=fake, sleep=sleeps.append)
        cid = c.create_image_container("https://img/x.jpg", "cap", "alt")
        self.assertEqual(c.wait_until_finished(cid), "FINISHED")
        self.assertEqual(c.publish(cid), "M1")
        self.assertEqual(c.permalink("M1"), "https://www.instagram.com/p/x/")
        create = next(call for call in fake.calls if call[1] == "17841/media")
        self.assertEqual(create[2]["image_url"], "https://img/x.jpg")
        self.assertEqual(create[2]["alt_text"], "alt")
        self.assertEqual(sleeps, [5])

    def test_container_error_and_token_scrubbed(self):
        fake = FakeGraph({("GET", "C1"): {"status_code": "ERROR", "status": "2207026"},
                          ("POST", "1/media"): http_error(400, "bad image")})
        c = InstagramClient("SECRET", "1", opener=fake, sleep=lambda s: None)
        with self.assertRaises(GraphError):
            c.wait_until_finished("C1")
        with self.assertRaises(GraphError) as ctx:
            c.create_image_container("u", "c")
        self.assertNotIn("SECRET", str(ctx.exception))
        self.assertEqual(ctx.exception.status, 400)

    def test_me_accepts_data_array(self):
        fake = FakeGraph({("GET", "me"): {"data": [{"user_id": "9", "username": "w"}]}})
        self.assertEqual(InstagramClient("t", host=INSTAGRAM_HOST, opener=fake).me(),
                         {"user_id": "9", "username": "w"})

    def test_facebook_host_reads_account_by_id(self):
        fake = FakeGraph({("GET", "17841"): {"id": "17841", "username": "withgod.app", "media_count": 0}})
        c = InstagramClient("t", "17841", opener=fake)
        self.assertEqual(c.me()["username"], "withgod.app")
        with self.assertRaises(GraphError):
            InstagramClient("t", opener=fake).me()  # Facebook 경로는 id 가 필요하다

    def test_carousel(self):
        n = iter(range(10))
        fake = FakeGraph({
            ("POST", "17841/media"): lambda: {"id": f"K{next(n)}"},
            **{("GET", f"K{i}"): {"status_code": "FINISHED"} for i in range(10)},
        })
        c = InstagramClient("t", "17841", opener=fake, sleep=lambda s: None)
        parent = c.create_carousel(["https://a", "https://b", "https://c"], "cap", ["alt a"])
        posts = [call for call in fake.calls if call[1] == "17841/media"]
        self.assertEqual([p[2].get("is_carousel_item") for p in posts[:3]], ["true"] * 3)
        self.assertEqual(posts[0][2]["alt_text"], "alt a")
        self.assertEqual(posts[3][2]["media_type"], "CAROUSEL")
        self.assertEqual(posts[3][2]["children"], "K0,K1,K2")
        self.assertEqual(parent, "K3")
        with self.assertRaises(GraphError):
            c.create_carousel(["https://a"], "cap")


class TokenStoreTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.path = Path(self.dir.name) / "token.json"
        self.clock = [datetime(2026, 11, 20, tzinfo=timezone.utc)]

    def tearDown(self):
        self.dir.cleanup()

    def store(self, env="ENV1"):
        return TokenStore(self.path, env, now=lambda: self.clock[0])

    def test_seed_refresh_and_reseed(self):
        st = self.store().load()
        self.assertEqual(st.access_token, "ENV1")
        self.assertEqual(stat.S_IMODE(os.stat(self.path).st_mode), 0o600)
        self.assertFalse(self.store().needs_refresh(st))  # 받은 지 24시간 전
        self.clock[0] += timedelta(hours=25)
        self.assertTrue(self.store().needs_refresh(st))
        fake = FakeGraph({("GET", "refresh_access_token"): {"access_token": "NEW", "expires_in": 5184000}})
        client = InstagramClient("ENV1", host=INSTAGRAM_HOST, opener=fake)
        new = self.store().refresh(st, client)
        self.assertEqual((new.access_token, client.token), ("NEW", "NEW"))
        again = self.store().load()  # 같은 env 토큰이면 갱신본을 그대로 쓴다
        self.assertEqual(again.access_token, "NEW")
        self.assertFalse(self.store().needs_refresh(again))
        self.clock[0] += timedelta(days=8)
        self.assertTrue(self.store().needs_refresh(again))  # 마지막 갱신 뒤 7일
        self.assertEqual(self.store("ENV2").load().access_token, "ENV2")  # env 토큰을 바꾸면 새로

    def test_no_token(self):
        self.assertIsNone(TokenStore(self.path, "").load())


# ── 실행기 ──────────────────────────────────────────────────────

def fake_manifest(path: Path) -> None:
    posts = {}
    for item in load_daily_verses():
        posts[item["verse_id"]] = {
            "ko_reference": item["reference"], "ko_fp": text_fingerprint(item["text"]),
            "ref": "Psalms 1:1", "display_ref": "Psalm 1:1", "text": "Blessed is the man.",
            "topic": "#hope", "note": "A short note.", "alt_text": "A Bible page.",
            "images": [f"cards/{item['verse_id']}-1-0123456789.jpg"],
        }
    path.write_text(json.dumps({"version": 1, "posts": posts}), encoding="utf-8")


class RunTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        root = Path(self.dir.name)
        fake_manifest(root / "m.json")
        self.cfg = daily_post.Config(mode="dry-run", state_dir=root / "state", manifest=root / "m.json",
                                     token="", user_id="17841", tg_token="t", tg_chats=["1"])
        self.sent = []
        self.graph_routes = {
            ("GET", "17841"): {"id": "17841", "username": "withgod.app"},
            ("POST", "17841/media"): {"id": "C1"},
            ("GET", "C1"): {"status_code": "FINISHED"},
            ("POST", "17841/media_publish"): {"id": "M1"},
            ("GET", "M1"): {"permalink": "https://www.instagram.com/p/x/"},
        }
        self.fake = FakeGraph(self.graph_routes)
        # 2026-11-12 07:00 EST = 12:00 UTC
        self.now = datetime(2026, 11, 12, 12, 1, tzinfo=timezone.utc)
        self.deps = daily_post.Deps(
            presign=lambda b, r, k, s: f"https://s3.example/{k}?sig=1",
            probe=lambda url: (206, "image/jpeg", 120_000),
            telegram=lambda cfg, text, photos: self.sent.append((text, photos)) or True,
            client_factory=lambda cfg, token: InstagramClient(token, cfg.user_id, host=cfg.api_host,
                                                              opener=self.fake, sleep=lambda s: None),
            now=lambda: self.now,
        )

    def tearDown(self):
        self.dir.cleanup()

    def test_dry_run_sends_preview_without_publishing(self):
        out = daily_post.run(self.cfg, self.deps)
        self.assertEqual(out["status"], "dry-run")
        self.assertEqual(out["verse_id"], app_verse_for(date(2026, 11, 12)).verse_id)
        self.assertTrue(self.sent[0][1][0].startswith("https://s3.example/cards/"))
        self.assertIn("dry-run", self.sent[0][0])
        self.assertIn("토큰: 없음", self.sent[0][0])
        self.assertEqual(self.fake.calls, [])
        self.assertFalse((self.cfg.state_dir / "posted.json").exists())

    def test_dry_run_checks_token_but_does_not_post(self):
        self.cfg.token = "T"
        daily_post.run(self.cfg, self.deps)
        self.assertEqual([c[1] for c in self.fake.calls], ["17841"])
        self.assertFalse((self.cfg.state_dir / "token.json").exists())  # 시스템 사용자 토큰은 따로 저장하지 않는다
        self.assertIn("정상 @withgod.app", self.sent[0][0])

    def test_live_posts_once(self):
        self.cfg.mode, self.cfg.token = "live", "T"
        out = daily_post.run(self.cfg, self.deps)
        self.assertEqual((out["status"], out["media_id"]), ("posted", "M1"))
        rows = json.loads((self.cfg.state_dir / "posted.json").read_text())
        self.assertEqual(rows[0]["date"], "2026-11-12")
        self.assertEqual(rows[0]["permalink"], "https://www.instagram.com/p/x/")
        self.assertFalse((self.cfg.state_dir / "pending.json").exists())
        self.assertEqual(self.sent, [])  # 게시 완료는 텔레그램 X(12/1) — 맥의 post_check 가 Claude 로 알린다
        self.assertEqual(out["runway"], 60)
        with self.assertRaises(daily_post.Skip):
            daily_post.run(self.cfg, self.deps)  # 같은 날 두 번째 실행
        create = next(c for c in self.fake.calls if c[1] == "17841/media")
        self.assertIn("#bibleverse", create[2]["caption"])

    def test_live_carousel(self):
        self.cfg.mode, self.cfg.token = "live", "T"
        manifest = json.loads(self.cfg.manifest.read_text())
        for e in manifest["posts"].values():
            k = e["images"][0]
            e["images"] = [k, k.replace(".jpg", "-2.jpg"), k.replace(".jpg", "-3.jpg")]
        self.cfg.manifest.write_text(json.dumps(manifest))
        n = iter(range(10))
        self.graph_routes[("POST", "17841/media")] = lambda: {"id": f"K{next(n)}"}
        for i in range(10):
            self.graph_routes[("GET", f"K{i}")] = {"status_code": "FINISHED"}
        self.graph_routes[("POST", "17841/media_publish")] = {"id": "M1"}
        out = daily_post.run(self.cfg, self.deps)
        self.assertEqual(out["status"], "posted")
        publish = next(c for c in self.fake.calls if c[1] == "17841/media_publish")
        self.assertEqual(publish[2]["creation_id"], "K3")

    def test_live_recovers_published_pending_container(self):
        self.cfg.mode, self.cfg.token = "live", "T"
        state = daily_post.State(self.cfg.state_dir)
        state.set_pending({"date": "2026-11-12", "verse_id": "x", "container": "C0"})
        self.graph_routes[("GET", "C0")] = {"status_code": "PUBLISHED"}
        out = daily_post.run(self.cfg, self.deps)
        self.assertEqual(out["media_id"], "unknown")
        self.assertFalse(any(c[1] == "17841/media" for c in self.fake.calls))

    def test_live_without_token_fails(self):
        self.cfg.mode = "live"
        with self.assertRaises(RuntimeError):
            daily_post.run(self.cfg, self.deps)

    def test_too_late_is_skipped(self):
        self.now = datetime(2026, 11, 12, 19, 30, tzinfo=timezone.utc)  # 14:30 ET
        with self.assertRaises(daily_post.Skip):
            daily_post.run(self.cfg, self.deps)
        self.assertEqual(daily_post.run(self.cfg, self.deps, day=date(2026, 11, 12))["status"], "dry-run")

    def test_unreachable_image_fails(self):
        self.deps.probe = lambda url: (403, "application/xml", 0)
        with self.assertRaises(RuntimeError):
            daily_post.run(self.cfg, self.deps)

    def test_app_line_only_on_sunday(self):
        self.assertEqual(daily_post.app_line_for(date(2026, 11, 15)), APP_LINE)  # 일
        self.assertEqual(daily_post.app_line_for(date(2026, 11, 11)), "")  # 수(12/7 전엔 수·일)
        self.assertEqual(daily_post.app_line_for(date(2026, 11, 12)), "")

    def test_one_page_with_the_note_in_the_caption(self):
        state = daily_post.State(self.cfg.state_dir)
        sun = daily_post.plan(self.cfg, date(2026, 11, 15), state)
        thu = daily_post.plan(self.cfg, date(2026, 11, 19), state)
        self.assertEqual((len(sun["images"]), len(thu["images"])), (1, 1))  # 앱 안내 장은 붙이지 않는다
        self.assertIn(APP_LINE, sun["caption"])
        self.assertNotIn(APP_LINE, thu["caption"])
        self.assertIn("What it can mean today:\nA short note.", thu["caption"])
        self.assertTrue(thu["caption"].startswith("“Blessed is the man.”\nPsalm 1:1 (WEB)"))

    def test_runway_counts_ready_days(self):
        manifest = json.loads(self.cfg.manifest.read_text())
        day = date(2026, 11, 12)
        third = app_verse_for(day + timedelta(days=2)).verse_id
        posts = {k: v for k, v in manifest["posts"].items() if k != third}
        self.assertEqual(daily_post.runway(posts, day), 2)
        self.assertEqual(daily_post.runway(manifest["posts"], day, limit=5), 5)
        daily_post.run(self.cfg, self.deps)
        self.assertIn("준비된 날", self.sent[0][0])

    def test_manual_posts_do_not_change_the_verse(self):
        day = date(2026, 11, 12)
        app = app_verse_for(day).verse_id
        daily_post.mark_posted(self.cfg, [app], day - timedelta(days=2))
        self.assertEqual(daily_post.run(self.cfg, self.deps)["verse_id"], app)

    def test_start_date_skips_earlier_days(self):
        self.cfg.mode, self.cfg.token = "live", "T"
        self.cfg.start_date = date(2026, 11, 13)
        with self.assertRaises(daily_post.Skip):
            daily_post.run(self.cfg, self.deps)  # 11/12
        self.assertEqual(self.fake.calls, [])
        cfg = daily_post.Config.from_env({"IG_START_DATE": "2026-11-13"})
        self.assertEqual(cfg.start_date, date(2026, 11, 13))

    def test_env_config(self):
        cfg = daily_post.Config.from_env({"IG_MODE": "live", "STATE_DIRECTORY": "/var/lib/with-god-ig",
                                          "TG_CHAT_IDS": "1, 2", "IG_LATE_LIMIT_HOURS": "3"})
        self.assertEqual((cfg.mode, cfg.tg_chats, cfg.late_limit), ("live", ["1", "2"], timedelta(hours=3)))
        self.assertEqual(cfg.api_host, "https://graph.facebook.com")
        with self.assertRaises(ValueError):
            daily_post.Config.from_env({"IG_MODE": "yes"})

    # ── main: 텔레그램은 실패만(사용자 12/1) ──
    def _main(self, *argv, **env):
        base = {"IG_MODE": self.cfg.mode, "IG_STATE_DIR": str(self.cfg.state_dir), "IG_MANIFEST": str(self.cfg.manifest),
                "IG_ACCESS_TOKEN": self.cfg.token, "IG_USER_ID": "17841", "TG_TOKEN": "t", "TG_CHAT_IDS": "1"}
        with patch.dict(os.environ, {**base, **env}, clear=True):
            return daily_post.main(list(argv), deps=self.deps)

    def test_main_live_success_sends_no_telegram(self):
        self.cfg.mode, self.cfg.token = "live", "T"
        self.assertEqual(self._main(), 0)
        self.assertEqual(len(json.loads((self.cfg.state_dir / "posted.json").read_text())), 1)
        self.assertEqual(self.sent, [])

    def test_main_skips_send_no_telegram(self):
        self.cfg.mode, self.cfg.token = "live", "T"
        self._main()
        self.assertEqual(self._main(), 0)  # 이미 올린 날
        self.now = datetime(2026, 11, 13, 19, 30, tzinfo=timezone.utc)  # 11/13 14:30 ET — 너무 늦음
        self.assertEqual(self._main(), 0)
        self.assertEqual(self.sent, [])
        self.assertEqual(len(json.loads((self.cfg.state_dir / "posted.json").read_text())), 1)

    def test_main_failure_is_the_only_telegram(self):
        self.cfg.mode = "live"  # 토큰 없음 → 실패
        self.assertEqual(self._main(), daily_post.EXIT_REPORTED_FAILURE)
        self.assertEqual(len(self.sent), 1)
        self.assertTrue(self.sent[0][0].startswith("🚨 인스타 게시 실패(live)"))
        self.sent.clear()
        self.assertEqual(self._main("--no-telegram"), 1)  # 알리지 않았으니 systemd OnFailure 가 알린다
        self.assertEqual(self.sent, [])
        self.deps.telegram = lambda cfg, text, photos: False  # 알림까지 실패
        self.assertEqual(self._main(), 1)

    def test_main_dry_run_preview_unchanged(self):
        self.assertEqual(self._main("--date", "2026-11-12"), 0)
        self.assertEqual(len(self.sent), 2)  # 손으로 돌린 dry-run 은 카드·캡션 미리보기
        self.assertIn("dry-run", self.sent[0][0])
        self.sent.clear()
        self.assertEqual(self._main("--date", "2026-11-12", "--no-telegram"), 0)
        self.assertEqual(self.sent, [])


class PostCheckTest(unittest.TestCase):
    """맥의 Claude 예약 작업이 부르는 게시 확인 — 계정 최근 게시물로 그날 몫이 올라갔는지."""

    DAY = date(2026, 11, 12)  # 07:00 EST = 12:00 UTC = 21:00 KST

    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        fake_manifest(Path(self.dir.name) / "m.json")
        self.manifest = json.loads((Path(self.dir.name) / "m.json").read_text())
        self.expected = app_verse_for(self.DAY).verse_id
        e = self.manifest["posts"][self.expected]
        e.update(display_ref="Psalm 34:18", text="The LORD is near to those who have a broken heart.")
        self.caption = f"“{e['text']}”\n{e['display_ref']} (WEB)\n\nWhat it can mean today:\nA note.\n\n#bibleverse"
        self.media = []
        self.fake = FakeGraph({("GET", "17841/media"): lambda: {"data": self.media}})
        self.client = InstagramClient("SECRET", "17841", opener=self.fake, sleep=lambda s: None)
        self.now = datetime(2026, 11, 12, 12, 31, tzinfo=timezone.utc)

    def tearDown(self):
        self.dir.cleanup()

    def item(self, ts, caption="", media_type="CAROUSEL_ALBUM", product="FEED", link="https://www.instagram.com/p/x/"):
        return {"id": "M", "caption": caption, "media_type": media_type, "media_product_type": product,
                "permalink": link, "timestamp": ts}

    def check(self):
        return post_check.check(self.client, self.manifest, self.DAY, self.now)

    def test_check_day_is_latest_7am_et(self):
        utc = lambda *a: datetime(*a, tzinfo=timezone.utc)  # noqa: E731
        self.assertEqual(post_check.check_day(utc(2026, 12, 1, 12, 30)), date(2026, 12, 1))   # 21:30 KST
        self.assertEqual(post_check.check_day(utc(2026, 12, 2, 4, 0)), date(2026, 12, 1))    # 다음 날 13:00 KST(23:00 ET)
        self.assertEqual(post_check.check_day(utc(2026, 12, 2, 6, 0)), date(2026, 12, 1))    # 미국 자정 넘김, 07:00 전
        self.assertEqual(post_check.check_day(utc(2026, 7, 1, 11, 30)), date(2026, 7, 1))    # 서머타임 07:30 EDT

    def test_posted(self):
        self.media = [self.item("2026-11-12T20:00:00+0000", "Story.", "VIDEO", "REELS"),  # 릴스는 빼고
                      self.item("2026-11-12T12:00:27+0000", self.caption),
                      self.item("2026-11-11T12:00:20+0000", self.caption, link="https://www.instagram.com/p/old/")]
        res = self.check()
        self.assertEqual((res.status, res.exit_code, res.verse_id), ("posted", 0, self.expected))
        ko = self.manifest["posts"][self.expected]["ko_reference"]
        self.assertEqual(res.notice, f"✅ 인스타 게시 완료(11/12) — {ko} (Psalm 34:18) · https://www.instagram.com/p/x/")
        self.assertLessEqual(len(res.notice), 200)
        call = self.fake.calls[0]
        self.assertEqual(call[2]["limit"], "15")
        self.assertIn("media_product_type", call[2]["fields"])

    def test_old_caption_is_still_identified(self):
        # 12/7 전 캡션은 훅으로 시작했다 — 본문과 장절이 들어 있으면 같은 말씀으로 안다
        e = self.manifest["posts"][self.expected]
        old = f"For the days you look fine.\n\n“{e['text']}” {e['display_ref']} (WEB)\n\nSwipe for the note.\n\n#bibleverse"
        self.assertEqual(post_check.identify(old, self.manifest["posts"], prefer=self.expected), self.expected)
        self.assertEqual(post_check.identify("Another verse.\nPsalm 34:18", self.manifest["posts"]), "")

    def test_runway_warning_and_substitute(self):
        third = app_verse_for(self.DAY + timedelta(days=3)).verse_id
        del self.manifest["posts"][third]
        other = next(v for v in self.manifest["posts"] if v != self.expected)
        self.manifest["posts"][other].update(display_ref="Isaiah 41:10", text="Don’t you be afraid, for I am with you.")
        self.media = [self.item("2026-11-12T12:00:27+0000", "“Don’t you be afraid, for I am with you.”\nIsaiah 41:10 (WEB)")]
        res = self.check()
        self.assertEqual((res.status, res.verse_id, res.runway), ("posted", other, 3))
        self.assertIn("대신 올라감", res.notice)
        self.assertIn("카드 준비 11/14 까지(3일) — 자동 준비 확인 필요", res.notice)

    def test_missing(self):
        self.media = [self.item("2026-11-12T20:00:00+0000", "Story.", "VIDEO", "REELS"),
                      self.item("2026-11-11T12:00:20+0000", self.caption)]
        res = self.check()
        self.assertEqual((res.status, res.exit_code), ("missing", 2))
        self.assertTrue(res.notice.startswith("🚨 오늘 인스타 게시 확인 안 됨 — 11/12(목) 07:00 ET = 21:00 KST"))
        self.now = datetime(2026, 11, 12, 12, 5, tzinfo=timezone.utc)  # 07:05 ET — 아직 올리는 중일 수 있다
        self.assertEqual(self.check().status, "pending")

    def test_api_error_hides_token(self):
        self.fake.routes[("GET", "17841/media")] = http_error(400, "Invalid OAuth access token")
        res = self.check()
        self.assertEqual((res.status, res.exit_code), ("error", 1))
        self.assertNotIn("SECRET", res.notice)
        self.assertTrue(res.notice.startswith("⚠️ 인스타 게시 확인 못 함 — Graph API"))

    def test_host_without_scheme(self):
        # 이 맥의 secrets/instagram.json 은 api_host 가 "graph.facebook.com" — 그대로 쓰면 urllib 가 토큰 든 URL 을 예외로 찍었다
        self.assertEqual(InstagramClient("T", host="graph.facebook.com").host, "https://graph.facebook.com")
        self.assertTrue(InstagramClient("T", host="graph.instagram.com").instagram_login)
        secret = Path(self.dir.name) / "s.json"
        secret.write_text(json.dumps({"access_token": "T", "ig_user_id": 17841, "api_host": "graph.facebook.com"}))
        client = post_check.client_from_secret(secret)
        self.assertEqual((client.host, client.user_id), ("https://graph.facebook.com", "17841"))


@unittest.skipUnless(MANIFEST.exists(), "매니페스트 없음(scripts/build_ig_daily_posts.py)")
class ManifestDataTest(unittest.TestCase):
    """레포의 매니페스트가 지금 목록·풀이·영어 변환과 맞는지. 목록이나 풀이를 고치면 여기서 걸린다
    → scripts/build_ig_daily_posts.py --upload 로 다시 만든다."""

    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        cls.items = load_daily_verses()

    def test_entries_are_current_daily_verses(self):
        # 카피·그림은 2주치씩 앞서 만들어서 목록 전부를 덮지 않는다. 있는 항목은 지금 목록·본문과 맞아야 한다.
        posts = self.manifest["posts"]
        current = {i["verse_id"]: text_fingerprint(i["text"]) for i in self.items}
        self.assertEqual(sorted(set(posts) - set(current)), [])
        stale = [vid for vid, e in posts.items() if e["ko_fp"] != current[vid]]
        self.assertEqual(stale, [])

    def test_notes_match_reviewed_interpretations(self):
        from instagram.posts import en_note

        drift = [i["verse_id"] for i in self.items
                 if i["verse_id"] in self.manifest["posts"]
                 and self.manifest["posts"][i["verse_id"]]["note"] != en_note(i["verse_id"], i["text"])]
        self.assertEqual(drift, [])

    def test_texts_match_app_localization(self):
        from instagram.posts import localize_all

        en = localize_all([i for i in self.items if i["verse_id"] in self.manifest["posts"]])
        wrong = [(vid, e["text"][:30]) for vid, e in self.manifest["posts"].items()
                 if e["text"] != card_text(en[vid]["text"]) or e["ref"] != en[vid]["ref"]]
        self.assertEqual(wrong, [])

    def test_copy_and_captions_pass_rules(self):
        bad = {vid: p for vid, e in self.manifest["posts"].items() if (p := find_post_problems(e))}
        self.assertEqual(bad, {})

    def test_one_page_each_with_alt_text(self):
        keys = [k for e in self.manifest["posts"].values() for k in e["images"]]
        self.assertEqual(len(keys), len(set(keys)))
        for vid, e in self.manifest["posts"].items():
            self.assertEqual(len(e["images"]), 1, vid)  # 성경 지면 한 장(12/7)
            self.assertEqual(e["alt_texts"], [e["alt_text"]], vid)
            self.assertIn(e["display_ref"], e["alt_text"], vid)
        self.assertNotIn("app_slide", self.manifest)  # 앱 안내 장은 없앴다

    def test_every_post_has_a_page(self):
        from instagram.posts import page_context

        for vid, e in self.manifest["posts"].items():
            ctx = page_context(e["ref"])
            self.assertTrue(ctx["main"], vid)
            self.assertTrue(ctx["prev"] or ctx["next"], vid)


@unittest.skipUnless(COPY_JSON.exists(), "카피 없음")
class CopyDataTest(unittest.TestCase):
    """instagram/copy_en.json — 말씀마다 주제 해시태그 하나(12/7 부터 그것뿐)."""

    def test_copy_is_topic_only(self):
        copies = load_copy()
        ids = {i["verse_id"] for i in load_daily_verses()}
        self.assertEqual(sorted(set(copies) - ids), [])
        bad = {vid: c for vid, c in copies.items() if set(c) != {"topic"} or c["topic"] not in TOPIC_PAIRS}
        self.assertEqual(bad, {})


class RunwayPlanTest(unittest.TestCase):
    """scripts/ig_dv_runway.py — 카드가 바닥나기 전에 다음 묶음(예약 작업 withgod-ig-dv-prepare, 12/15)."""

    @classmethod
    def setUpClass(cls):
        import importlib.util

        path = Path(__file__).resolve().parent.parent / "scripts" / "ig_dv_runway.py"
        spec = importlib.util.spec_from_file_location("ig_dv_runway", path)
        cls.mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.mod)
        cls.real = json.loads(MANIFEST.read_text(encoding="utf-8"))

    def _manifest(self, start: date, days: int) -> dict:
        keep = {app_verse_for(start + timedelta(days=k)).verse_id for k in range(days)}
        posts = {vid: e for vid, e in self.real["posts"].items() if vid in keep}
        self.assertEqual(len(posts), len(keep))  # 12/15~12/24 는 레포 매니페스트에 있다
        return {"posts": posts}

    def test_enough_cards_is_quiet(self):
        p = self.mod.plan(date(2026, 12, 15), self._manifest(date(2026, 12, 15), 10), {}, min_days=7, batch_days=7)
        self.assertEqual((p["runway"], p["until"], p["due"]), (10, "2026-12-24", False))

    def test_low_runway_lists_next_verses_including_feast_days(self):
        p = self.mod.plan(date(2026, 12, 15), self._manifest(date(2026, 12, 15), 10), {"rom-13-10": {}},
                          min_days=21, batch_days=7)
        self.assertTrue(p["due"])
        self.assertEqual(p["needs"][0], {"date": "2026-12-25", "verse_id": "luk-2-14", "has_topic": False})  # 성탄절
        ids = [n["verse_id"] for n in p["needs"]]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertIn("jer-29-11", ids)  # 새해 고정 말씀
        self.assertTrue(next(n for n in p["needs"] if n["verse_id"] == "rom-13-10")["has_topic"])


class PageSlideTest(unittest.TestCase):
    """성경 지면 한 장 — 머리말(책·장), 오늘의 절은 진하게, 앞뒤 절은 흐리게(12/7 사용자 결정)."""

    def test_page_context(self):
        from instagram.posts import page_context

        ctx = page_context("James 1:5")
        self.assertEqual(ctx["head"], "JAMES 1")
        self.assertEqual([n for n, _ in ctx["prev"]], [3, 4])
        self.assertEqual([n for n, _ in ctx["next"]], [6, 7])
        self.assertTrue(ctx["main"][0][1].startswith("But if any of you lacks wisdom"))
        psalm = page_context("Psalms 37:23-24")
        self.assertEqual((psalm["head"], [n for n, _ in psalm["main"]]), ("PSALM 37", [23, 24]))
        half = page_context("John 8:11b")  # 하반절도 지면에는 절 전체
        self.assertEqual([n for n, _ in half["main"]], [11])
        first = page_context("Genesis 1:1")
        self.assertEqual(first["prev"], [])
        with self.assertRaises(ValueError):
            page_context("Not a ref")
        with self.assertRaises(ValueError):
            page_context("James 1:99")

    def load(self):
        import importlib.util

        path = Path(__file__).resolve().parent.parent / "scripts" / "build_ig_daily_posts.py"
        spec = importlib.util.spec_from_file_location("build_ig_daily_posts", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod

    def test_page_html(self):
        from instagram.card import slide_html

        slide = self.load().page_slide({"ref": "Hebrews 13:5", "display_ref": "Hebrews 13:5"})
        self.assertEqual((slide["kind"], slide["head"], slide["ref"]), ("page", "HEBREWS 13", "Hebrews 13:5"))
        doc = slide_html(slide)
        self.assertIn('<p class="main"><sup>5</sup>Be free from the love of money', doc)
        self.assertIn('<p class="nb"><sup>4</sup>', doc)
        self.assertIn('<div class="ref">Hebrews 13:5</div>', doc)
        for gone in ("Daily Bible Verse", "written with AI", "WEB", "<mark>", "ghost"):
            self.assertNotIn(gone, doc)
        with self.assertRaises(ValueError):
            slide_html({"kind": "cover"})
