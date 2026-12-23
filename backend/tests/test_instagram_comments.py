"""인스타 댓글 답글(instagram.comments) — 새 댓글 고르기, 답글 규칙, 이중 답글 막기, 승인 흐름."""
from __future__ import annotations

import contextlib
import io
import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from instagram import comments
from instagram.graph import InstagramClient

OWN = "withgod.app"
NOW = datetime(2026, 12, 2, 12, 30, tzinfo=timezone.utc)


def ts(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%dT%H:%M:%S+0000")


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
        if out is None:
            raise AssertionError(f"예상 못 한 호출 {req.get_method()} {path}")
        return FakeResponse(json.dumps(out).encode())

    def posts(self):
        return [c for c in self.calls if c[0] == "POST"]


def msg(cid, user, text, at, **extra):
    return {"id": cid, "username": user, "text": text, "timestamp": ts(at), **extra}


class ReplyRulesTest(unittest.TestCase):
    def test_auto_reply_blocks_prayer_promise_and_promo_but_approval_allows(self):
        pray = "@a Praying for your mom tonight."
        self.assertTrue(comments.check_reply(pray, auto=True))
        self.assertEqual(comments.check_reply(pray, auto=False), [])
        self.assertTrue(comments.check_reply("@a Download the app from the App Store", auto=True))
        # 사용자가 고른 12/2 답글 — 일반적인 바람이라 기도 약속이 아니다
        self.assertEqual(comments.check_reply(
            "@pulpitbase So true. Praying we each get a chance to walk that second mile this week 🙏", auto=True), [])

    def test_links_hashtags_length_and_empty_always_blocked(self):
        self.assertIn("링크", comments.check_reply("@a see www.example.com", auto=False))
        self.assertIn("해시태그", comments.check_reply("@a Amen #blessed", auto=False))
        self.assertTrue(comments.check_reply("@a " + "x" * 400, auto=False))
        self.assertIn("답글이 비었음", comments.check_reply("@a ", auto=False))

    def test_korean_reply_must_be_honorific(self):
        self.assertEqual(comments.check_reply("@a 좋은 말씀 감사합니다 🙏", auto=True), [])
        self.assertTrue(comments.check_reply("@a 좋은 말씀 고마워 🙏", auto=False))

    def test_mention_is_added_once(self):
        self.assertEqual(comments.with_mention("Amen 🙏", "bob"), "@bob Amen 🙏")
        self.assertEqual(comments.with_mention("@Bob Amen", "bob"), "@Bob Amen")


class ScanTest(unittest.TestCase):
    def setUp(self):
        t = NOW - timedelta(hours=10)
        self.threads = [
            # 이미 답함 — 안 나온다
            msg("A", "pulpitbase", "The second mile…", t, replies={"data": [msg("A1", OWN, "@pulpitbase So true.", t + timedelta(hours=1))]}),
            # 새 댓글
            msg("B", "mary", "Needed this today", t),
            # 우리 답글 뒤에 다시 말을 걸었다 → 그 답글에 답한다
            msg("C", "john", "Is this KJV?", t, replies={"data": [
                msg("C2", "john", "thanks!", t + timedelta(hours=3)),
                msg("C1", OWN, "@john It's the WEB.", t + timedelta(hours=2))]}),
            # 숨긴 스팸
            msg("D", "spam", "DM me", t, hidden=True),
            # 너무 오래됨
            msg("E", "old", "Amen", NOW - timedelta(days=20)),
        ]
        media = [{"id": "M1", "comments_count": 6, "caption": "Hook line\nverse", "permalink": "https://ig/p/1/"},
                 {"id": "M2", "comments_count": 0}]
        self.fake = FakeGraph({("GET", "17841/media"): {"data": media},
                               ("GET", "M1/comments"): lambda: {"data": self.threads}})
        self.client = InstagramClient("SECRET", "17841", opener=self.fake)
        self.state = comments.load_state(Path("/nonexistent/state.json"))

    def test_picks_unanswered_comments_only(self):
        items, _ = comments.scan(self.client, OWN, self.state, NOW)
        self.assertEqual([(i.id, i.thread) for i in items], [("B", "B"), ("C2", "C")])
        c2 = items[1]
        self.assertEqual(c2.post, "Hook line / verse")
        self.assertTrue(any("(우리) @withgod.app" in line for line in c2.context))
        self.assertNotIn(("GET", "M2/comments"), [(m, p) for m, p, _ in self.fake.calls])

    def test_done_comments_are_not_shown_again(self):
        self.state["done"]["B"] = {"action": "skipped", "at": NOW.isoformat()}
        items, _ = comments.scan(self.client, OWN, self.state, NOW)
        self.assertEqual([i.id for i in items], ["C2"])

    def test_draft_answered_in_app_is_cleared(self):
        self.state["drafts"]["A"] = {"text": "@pulpitbase …", "why": "질문", "username": "pulpitbase",
                                     "comment": "The second mile…", "at": NOW.isoformat()}
        self.state["drafts"]["B"] = {"text": "@mary Amen", "why": "x", "username": "mary", "comment": "", "at": NOW.isoformat()}
        items, resolved = comments.scan(self.client, OWN, self.state, NOW)
        self.assertNotIn("A", self.state["drafts"])
        self.assertEqual(self.state["done"]["A"]["action"], "answered-in-app")
        self.assertEqual(len(resolved), 1)
        self.assertEqual(next(i for i in items if i.id == "B").draft["text"], "@mary Amen")
        self.assertIn("승인 대기 1개", comments.render_scan(items, resolved))


class ReplyTest(unittest.TestCase):
    def setUp(self):
        self.t = NOW - timedelta(hours=5)
        self.thread_replies = []
        self.routes = {
            ("GET", "C2"): msg("C2", "john", "thanks!", self.t, parent_id="C", media={"permalink": "https://ig/p/1/"}),
            ("GET", "C"): lambda: msg("C", "john", "Is this KJV?", self.t - timedelta(hours=1),
                                      replies={"data": self.thread_replies}),
            ("POST", "C/replies"): {"id": "R1"},
            ("POST", "S"): {"success": True},
            ("GET", "S"): msg("S", "spam", "DM me for followers", self.t),
            ("GET", "O"): msg("O", OWN, "our own comment", self.t),
        }
        self.fake = FakeGraph(self.routes)
        self.client = InstagramClient("SECRET", "17841", opener=self.fake)
        self.state = comments.load_state(Path("/nonexistent/state.json"))

    def test_reply_goes_to_top_level_thread_with_mention(self):
        rid = comments.reply(self.client, OWN, self.state, "C2", "Glad it helped 🙏", auto=True, now=NOW)
        self.assertEqual(rid, "R1")
        self.assertEqual(self.fake.posts(), [("POST", "C/replies", {"message": "@john Glad it helped 🙏", "access_token": "SECRET"})])
        rec = self.state["done"]["C2"]
        self.assertEqual((rec["action"], rec["auto"], rec["permalink"]), ("replied", True, "https://ig/p/1/"))

    def test_no_second_reply_when_already_answered(self):
        self.thread_replies.append(msg("X", OWN, "@john answered in app", self.t + timedelta(minutes=5)))
        with self.assertRaises(comments.AlreadyDone):
            comments.reply(self.client, OWN, self.state, "C2", "Glad it helped", auto=True, now=NOW)
        self.assertEqual(self.fake.posts(), [])
        self.assertEqual(self.state["done"]["C2"]["action"], "answered-in-app")

    def test_older_own_reply_does_not_count(self):
        self.thread_replies.append(msg("X", OWN, "@john earlier answer", self.t - timedelta(minutes=5)))
        comments.reply(self.client, OWN, self.state, "C2", "Glad it helped", auto=True, now=NOW)
        self.assertEqual(len(self.fake.posts()), 1)

    def test_rule_violation_and_own_comment_refused_without_posting(self):
        with self.assertRaises(comments.Refused):
            comments.reply(self.client, OWN, self.state, "C2", "We'll pray for you", auto=True, now=NOW)
        with self.assertRaises(comments.Refused):
            comments.reply(self.client, OWN, self.state, "O", "hi", auto=True, now=NOW)
        self.assertEqual(self.fake.posts(), [])

    def test_auto_cap_per_24h(self):
        for n in range(comments.AUTO_DAILY_CAP):
            self.state["done"][f"z{n}"] = {"action": "replied", "auto": True, "at": (NOW - timedelta(hours=1)).isoformat()}
        with self.assertRaises(comments.Refused):
            comments.reply(self.client, OWN, self.state, "C2", "Amen", auto=True, now=NOW)
        comments.reply(self.client, OWN, self.state, "C2", "Amen", auto=False, now=NOW, approved=True)
        self.assertEqual(len(self.fake.posts()), 1)

    def test_hide_spam(self):
        comments.hide(self.client, OWN, self.state, "S", "팔로워 판매", NOW)
        self.assertEqual(self.fake.posts(), [("POST", "S", {"hide": "true", "access_token": "SECRET"})])
        self.assertEqual(self.state["done"]["S"]["action"], "hidden")


class CliFlowTest(unittest.TestCase):
    """draft → (다음 실행) approve 가 기록 파일로 이어진다."""

    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.state = Path(self.dir.name) / "state.json"
        t = NOW - timedelta(hours=3)
        # 최상위 댓글이라 스레드 조회도 같은 경로(P)다
        self.fake = FakeGraph({
            ("GET", "P"): msg("P", "anna", "Please pray for my dad, he is in surgery", t, media={"permalink": "https://ig/p/2/"}),
            ("POST", "P/replies"): {"id": "R9"},
        })
        self.client = InstagramClient("SECRET", "17841", opener=self.fake)

    def tearDown(self):
        self.dir.cleanup()

    def run_cli(self, *argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = comments.main(["--state", str(self.state), *argv], client=self.client, own=OWN, now=NOW)
        return code, out.getvalue()

    def test_draft_then_approve(self):
        code, out = self.run_cli("draft", "P", "--why", "기도 부탁",
                                 "--text", "Praying for your dad and for steady hands in that surgery room 🙏")
        self.assertEqual(code, 0)
        self.assertIn("✋ 답글 승인 대기 — @anna", out)
        self.assertEqual(self.fake.posts(), [])
        self.assertIn("P", json.loads(self.state.read_text())["drafts"])

        code, out = self.run_cli("approve")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.fake.posts()[0][2]["message"],
                         "@anna Praying for your dad and for steady hands in that surgery room 🙏")
        saved = json.loads(self.state.read_text())
        self.assertEqual(saved["drafts"], {})
        self.assertTrue(saved["done"]["P"]["approved"])
        _, log = self.run_cli("log")
        self.assertIn("답글(승인) @anna", log)

    def test_approve_with_edited_text_and_drop(self):
        self.run_cli("draft", "P", "--why", "기도 부탁", "--text", "first draft")
        code, _ = self.run_cli("approve", "P", "--text", "Holding your family close in prayer tonight.")
        self.assertEqual(code, 0)
        self.assertEqual(self.fake.posts()[0][2]["message"], "@anna Holding your family close in prayer tonight.")

    def test_drop_discards_draft_without_posting(self):
        self.run_cli("draft", "P", "--why", "질문", "--text", "Thanks for asking!")
        code, _ = self.run_cli("drop", "P", "--why", "사용자가 뺌")
        self.assertEqual(code, 0)
        saved = json.loads(self.state.read_text())
        self.assertEqual((saved["drafts"], saved["done"]["P"]["action"]), ({}, "skipped"))
        self.assertEqual(self.fake.posts(), [])


if __name__ == "__main__":
    unittest.main()
