import importlib.util
import io
import json
import os
from contextlib import closing, redirect_stderr, redirect_stdout
from pathlib import Path
import sqlite3
import tempfile
import unittest

MODULE_PATH = Path(__file__).with_name("dating_store.py")
SPEC = importlib.util.spec_from_file_location("dating_store", MODULE_PATH)
store = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(store)


TASK_2_V1_SCHEMA_SQL = """
CREATE TABLE metadata (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

CREATE TABLE profile (
    singleton INTEGER PRIMARY KEY CHECK (singleton = 1),
    goal TEXT,
    weekly_time TEXT,
    channels TEXT,
    style TEXT,
    difficulty TEXT,
    capability_goal TEXT,
    updated_at TEXT
);

CREATE TABLE people (
    id INTEGER PRIMARY KEY,
    alias TEXT,
    channel TEXT,
    stage TEXT,
    summary TEXT,
    status TEXT NOT NULL DEFAULT 'active'
        CHECK (status IN ('active', 'paused', 'not-interested', 'closed')),
    updated_at TEXT
);

CREATE TABLE plans (
    id INTEGER PRIMARY KEY,
    period TEXT,
    action TEXT,
    minimum TEXT,
    fallback TEXT,
    status TEXT NOT NULL DEFAULT 'planned'
        CHECK (status IN ('planned', 'completed', 'skipped')),
    completed_at TEXT,
    result_summary TEXT
);

CREATE TABLE events (
    id INTEGER PRIMARY KEY,
    person_id INTEGER NOT NULL REFERENCES people(id) ON DELETE CASCADE,
    occurred_on TEXT,
    kind TEXT NOT NULL
        CHECK (kind IN ('meeting', 'conversation', 'invitation', 'date', 'rejection', 'boundary', 'other')),
    user_action TEXT,
    observable_response TEXT,
    result TEXT,
    next_step TEXT
);

CREATE TABLE reviews (
    id INTEGER PRIMARY KEY,
    event_id INTEGER NOT NULL REFERENCES events(id) ON DELETE CASCADE,
    keep_doing TEXT,
    improve TEXT,
    one_change TEXT,
    stop_pursuit INTEGER NOT NULL DEFAULT 0 CHECK (stop_pursuit IN (0, 1))
);
"""


class InitializationTests(unittest.TestCase):
    def test_explicit_database_path_wins(self):
        self.assertEqual(store.resolve_db_path("/tmp/custom-dating.db"), Path("/tmp/custom-dating.db"))

    def test_codex_home_sets_default_state_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            old = os.environ.get("CODEX_HOME")
            os.environ["CODEX_HOME"] = tmp
            try:
                expected = Path(tmp) / "state" / "dating-action-coach" / "dating.db"
                self.assertEqual(store.resolve_db_path(None), expected)
            finally:
                if old is None:
                    os.environ.pop("CODEX_HOME", None)
                else:
                    os.environ["CODEX_HOME"] = old

    def test_initialize_creates_schema_and_private_permissions(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "private" / "dating.db"
            result = store.initialize_db(db)
            self.assertEqual(result["schema_version"], 1)
            self.assertEqual(store.schema_version(db), 1)
            self.assertEqual(db.parent.stat().st_mode & 0o777, 0o700)
            self.assertEqual(db.stat().st_mode & 0o777, 0o600)

    def test_initialize_preserves_existing_custom_parent_permissions(self):
        with tempfile.TemporaryDirectory() as tmp:
            parent = Path(tmp) / "shared"
            parent.mkdir(mode=0o755)
            os.chmod(parent, 0o755)
            db = parent / "dating.db"

            store.initialize_db(db)

            self.assertEqual(parent.stat().st_mode & 0o777, 0o755)
            self.assertEqual(db.stat().st_mode & 0o777, 0o600)

    def test_newer_schema_is_read_only_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "dating.db"
            store.initialize_db(db)
            with closing(sqlite3.connect(db)) as conn:
                with conn:
                    conn.execute("UPDATE metadata SET value = '99' WHERE key = 'schema_version'")
            with self.assertRaises(store.SchemaTooNew):
                store.schema_version(db)

    def test_missing_database_check_does_not_create_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "missing.db"
            with self.assertRaises(store.StoreCorrupt):
                store.schema_version(db)
            self.assertFalse(db.exists())

    def test_upsert_person_migrates_task_2_v1_database_without_rebuilding(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "task-2-v1.db"
            with closing(sqlite3.connect(db)) as conn:
                with conn:
                    conn.executescript(TASK_2_V1_SCHEMA_SQL)
                    conn.execute(
                        "INSERT INTO metadata(key, value) VALUES('schema_version', '1')"
                    )
                    conn.execute(
                        """
                        INSERT INTO people (alias, channel, stage, summary, status)
                        VALUES (?, ?, ?, ?, ?)
                        """,
                        ("保留代号", "朋友活动", "认识", "既有脱敏摘要", "active"),
                    )
            original_inode = db.stat().st_ino

            person = store.upsert_person(
                db, "徒步女生", "兴趣活动", "刚认识", "聊过一次徒步", "active"
            )

            self.assertEqual(person["alias"], "徒步女生")
            self.assertEqual(db.stat().st_ino, original_inode)
            with closing(sqlite3.connect(db)) as conn:
                existing = conn.execute(
                    "SELECT summary FROM people WHERE alias = ?", ("保留代号",)
                ).fetchone()
                index = conn.execute(
                    "SELECT name FROM sqlite_master WHERE type = 'index' AND name = ?",
                    ("people_alias_unique",),
                ).fetchone()
            self.assertEqual(existing[0], "既有脱敏摘要")
            self.assertIsNotNone(index)


class CrudTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = Path(self.tmp.name) / "dating.db"
        store.initialize_db(self.db)

    def tearDown(self):
        self.tmp.cleanup()

    def run_cli(self, *args):
        stdout = io.StringIO()
        stderr = io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            exit_code = store.main(["--db", str(self.db), *args])
        return exit_code, stdout.getvalue(), stderr.getvalue()

    def test_rejects_forbidden_keys_and_sensitive_text(self):
        with self.assertRaises(store.PrivacyError):
            store.validate_payload({"real_name": "李小雨"})
        for value in ["13800138000", "x@y.com", "https://example.com", "微信：xiaoyu88"]:
            with self.subTest(value=value), self.assertRaises(store.PrivacyError):
                store.validate_payload({"summary": value})

    def test_rejects_separated_phones_landlines_and_long_numeric_identifiers(self):
        sensitive_values = [
            "01012345678",
            "010-12345678",
            "138 0013 8000",
            "6222021234567890",
        ]
        for value in sensitive_values:
            with self.subTest(value=value):
                with self.assertRaisesRegex(
                    store.PrivacyError, r"^possible sensitive value at root\.summary$"
                ):
                    store.validate_payload({"summary": value})

        for value in ["2026-07-21", "2026-W30"]:
            with self.subTest(value=value):
                store.validate_payload({"period": value})

    def test_profile_and_person_round_trip(self):
        profile = {
            "goal": "建立稳定关系",
            "weekly_time": "每周两个晚上",
            "channels": "朋友活动、兴趣社群",
            "style": "真诚直接",
            "difficulty": "扩大社交圈",
            "capability_goal": "自然邀约",
        }
        store.set_profile(self.db, profile)
        self.assertEqual(store.get_profile(self.db)["goal"], "建立稳定关系")
        person = store.upsert_person(
            self.db, "徒步女生", "兴趣活动", "刚认识", "聊过一次徒步", "active"
        )
        self.assertEqual(person["alias"], "徒步女生")
        self.assertEqual(len(store.list_people(self.db)), 1)

    def test_plan_event_and_review_round_trip(self):
        person = store.upsert_person(
            self.db, "徒步女生", "兴趣活动", "刚认识", "聊过一次徒步", "active"
        )
        plan = store.add_plan(self.db, "2026-W30", "参加一次徒步活动", "到场并认识一人", "散步群活动")
        completed = store.complete_plan(self.db, plan["id"], "到场并完成一次自我介绍")
        self.assertEqual(completed["status"], "completed")
        event = store.add_event(
            self.db, person["id"], "2026-07-20", "conversation",
            "询问她常走的路线", "她分享了两个路线", "对话自然结束", "下次活动当面继续聊"
        )
        review = store.add_review(
            self.db, event["id"], "问题具体", "分享自己太少", "补充一个自己的经历", False
        )
        self.assertEqual(review["event_id"], event["id"])
        self.assertEqual(len(store.list_reviews(self.db, event["id"])), 1)

    def test_missing_cli_mutations_return_one_json_error(self):
        cases = [
            ("plan", "complete", "999", "--result-summary", "无记录"),
            ("event", "update", "999", "--next-step", "无记录"),
            ("event", "delete", "999"),
        ]
        for args in cases:
            with self.subTest(args=args):
                exit_code, stdout, stderr = self.run_cli(*args)
                self.assertNotEqual(exit_code, 0)
                self.assertEqual(stdout, "")
                error = json.loads(stderr)
                self.assertEqual(set(error), {"error"})

    def test_forget_person_cascades_events_and_reviews(self):
        person = store.upsert_person(
            self.db, "徒步女生", "兴趣活动", "刚认识", "一次对话", "active"
        )
        event = store.add_event(
            self.db, person["id"], "2026-07-20", "conversation", "打招呼", "回应", "结束", "复盘"
        )
        store.add_review(self.db, event["id"], "礼貌", "太短", "多问一个开放问题", False)

        result = store.forget_person(self.db, "徒步女生")

        self.assertEqual(result["deleted_people"], 1)
        self.assertEqual(store.list_people(self.db), [])
        self.assertEqual(store.list_reviews(self.db), [])

    def test_export_and_progress_are_sample_size_honest(self):
        report = store.progress_report(self.db)

        self.assertEqual(report["sample_size"], 0)
        self.assertNotIn("success_rate", report)
        exported = store.export_markdown(self.db)
        self.assertIn("# Dating Action Coach 脱敏导出", exported)
        self.assertNotIn("手机号", exported)

    def test_progress_hides_time_range_when_any_event_date_is_not_iso(self):
        person = store.upsert_person(
            self.db, "徒步女生", "兴趣活动", "刚认识", "一次对话", "active"
        )
        for occurred_on in ["昨天", "2026-07-21"]:
            store.add_event(
                self.db, person["id"], occurred_on, "conversation",
                "打招呼", "回应", "结束", "复盘",
            )

        report = store.progress_report(self.db)

        self.assertEqual(report["sample_size"], 2)
        self.assertEqual(report["time_range"], {"start": None, "end": None})

    def test_progress_reports_time_range_when_all_event_dates_are_iso(self):
        person = store.upsert_person(
            self.db, "徒步女生", "兴趣活动", "刚认识", "一次对话", "active"
        )
        for occurred_on in ["2026-07-21", "2026-07-19"]:
            store.add_event(
                self.db, person["id"], occurred_on, "conversation",
                "打招呼", "回应", "结束", "复盘",
            )

        report = store.progress_report(self.db)

        self.assertEqual(report["sample_size"], 2)
        self.assertEqual(
            report["time_range"], {"start": "2026-07-19", "end": "2026-07-21"}
        )

    def test_purge_requires_exact_confirmation(self):
        with self.assertRaises(store.ConfirmationError):
            store.purge_all(self.db, "yes")

        result = store.purge_all(self.db, "DELETE ALL DATING DATA")

        self.assertTrue(result["purged"])

    def test_corrupt_database_is_not_overwritten(self):
        self.db.write_bytes(b"not a sqlite database")
        before = self.db.read_bytes()

        with self.assertRaises(store.StoreCorrupt):
            store.schema_version(self.db)

        self.assertEqual(self.db.read_bytes(), before)

    def test_cli_help_is_available(self):
        self.assertEqual(store.main(["--help"]), 0)


if __name__ == "__main__":
    unittest.main()
