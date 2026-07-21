"""Private SQLite storage foundation for the dating action coach skill."""

import argparse
from contextlib import contextmanager
from datetime import date
import json
import os
from pathlib import Path
import re
import sqlite3
import sys


SCHEMA_VERSION = 1

FORBIDDEN_KEYS = {
    "real_name", "phone", "email", "social_handle", "exact_address",
    "workplace", "url", "photo", "photo_path", "raw_chat", "credentials",
}
SENSITIVE_PATTERNS = [
    re.compile(r"(?<!\d)1[3-9](?:[ -]?\d){9}(?!\d)"),
    re.compile(r"(?<!\d)0\d{2,3}[ -]?\d{7,8}(?!\d)"),
    re.compile(r"(?<!\d)\d{12,}(?!\d)"),
    re.compile(r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}", re.I),
    re.compile(r"https?://|www\.", re.I),
    re.compile(r"(?:微信|WeChat|QQ|小红书|抖音)\s*[:：]\s*[A-Za-z0-9_-]+", re.I),
]


class StoreError(Exception):
    """Base error for dating coach storage."""


class SchemaTooNew(StoreError):
    """The store was created by a newer version of the skill."""


class StoreCorrupt(StoreError):
    """The store cannot provide a valid schema version."""


class PrivacyError(StoreError):
    """A payload contains information that must not be persisted."""


class ConfirmationError(StoreError):
    """A destructive operation was not explicitly confirmed."""


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS metadata (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS profile (
    singleton INTEGER PRIMARY KEY CHECK (singleton = 1),
    goal TEXT,
    weekly_time TEXT,
    channels TEXT,
    style TEXT,
    difficulty TEXT,
    capability_goal TEXT,
    updated_at TEXT
);

CREATE TABLE IF NOT EXISTS people (
    id INTEGER PRIMARY KEY,
    alias TEXT,
    channel TEXT,
    stage TEXT,
    summary TEXT,
    status TEXT NOT NULL DEFAULT 'active'
        CHECK (status IN ('active', 'paused', 'not-interested', 'closed')),
    updated_at TEXT
);

CREATE UNIQUE INDEX IF NOT EXISTS people_alias_unique ON people(alias);

CREATE TABLE IF NOT EXISTS plans (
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

CREATE TABLE IF NOT EXISTS events (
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

CREATE TABLE IF NOT EXISTS reviews (
    id INTEGER PRIMARY KEY,
    event_id INTEGER NOT NULL REFERENCES events(id) ON DELETE CASCADE,
    keep_doing TEXT,
    improve TEXT,
    one_change TEXT,
    stop_pursuit INTEGER NOT NULL DEFAULT 0 CHECK (stop_pursuit IN (0, 1))
);
"""


@contextmanager
def _connect(path):
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
    except Exception:
        conn.rollback()
        raise
    else:
        conn.commit()
    finally:
        conn.close()


def _as_dict(row):
    return dict(row) if row is not None else None


def _ensure_people_alias_unique_index(conn):
    try:
        conn.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS people_alias_unique ON people(alias)"
        )
    except sqlite3.IntegrityError as exc:
        raise StoreCorrupt(
            "cannot enforce unique person aliases: duplicate aliases exist"
        ) from exc


def validate_payload(payload):
    """Reject prohibited fields and common sensitive values before storage."""
    def walk(value, path="root"):
        if isinstance(value, dict):
            for key, child in value.items():
                if key in FORBIDDEN_KEYS:
                    raise PrivacyError(f"forbidden field at {path}.{key}")
                walk(child, f"{path}.{key}")
        elif isinstance(value, (list, tuple)):
            for index, child in enumerate(value):
                walk(child, f"{path}[{index}]")
        elif isinstance(value, str):
            for pattern in SENSITIVE_PATTERNS:
                if pattern.search(value):
                    raise PrivacyError(f"possible sensitive value at {path}")

    walk(payload)


def resolve_db_path(explicit):
    if explicit:
        return Path(explicit).expanduser()
    codex_home = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex"))
    return codex_home / "state" / "dating-action-coach" / "dating.db"


def initialize_db(path):
    path = Path(path)
    if path.exists():
        schema_version(path)
    parent_existed = path.parent.exists()
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    if not parent_existed or path == resolve_db_path(None):
        os.chmod(path.parent, 0o700)
    try:
        with _connect(path) as conn:
            conn.executescript(SCHEMA_SQL)
            conn.execute(
                "INSERT OR IGNORE INTO metadata(key, value) VALUES('schema_version', ?)",
                (str(SCHEMA_VERSION),),
            )
    except sqlite3.IntegrityError as exc:
        raise StoreCorrupt(
            "cannot enforce unique person aliases: duplicate aliases exist"
        ) from exc
    os.chmod(path, 0o600)
    return {"database": str(path), "schema_version": schema_version(path)}


def schema_version(path):
    path = Path(path)
    if not path.exists():
        raise StoreCorrupt("database file is missing")

    try:
        with _connect(path) as conn:
            row = conn.execute(
                "SELECT value FROM metadata WHERE key = 'schema_version'"
            ).fetchone()
    except sqlite3.Error as exc:
        raise StoreCorrupt("database metadata is unreadable") from exc

    if row is None:
        raise StoreCorrupt("database schema version metadata is missing")

    try:
        version = int(row[0])
    except (TypeError, ValueError) as exc:
        raise StoreCorrupt("database schema version metadata is invalid") from exc

    if version > SCHEMA_VERSION:
        raise SchemaTooNew(
            f"database schema version {version} is newer than {SCHEMA_VERSION}"
        )
    return version


def _require_current_schema(path):
    """Refuse all reads and writes against a database created by a newer skill."""
    schema_version(path)


def set_profile(path, payload):
    fields = ("goal", "weekly_time", "channels", "style", "difficulty", "capability_goal")
    _require_current_schema(path)
    validate_payload(payload)
    unknown = set(payload) - set(fields)
    if unknown:
        raise StoreError(f"unsupported profile fields: {', '.join(sorted(unknown))}")
    values = tuple(payload.get(field) for field in fields)
    with _connect(path) as conn:
        conn.execute(
            """
            INSERT INTO profile (
                singleton, goal, weekly_time, channels, style, difficulty,
                capability_goal, updated_at
            ) VALUES (1, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(singleton) DO UPDATE SET
                goal = excluded.goal,
                weekly_time = excluded.weekly_time,
                channels = excluded.channels,
                style = excluded.style,
                difficulty = excluded.difficulty,
                capability_goal = excluded.capability_goal,
                updated_at = CURRENT_TIMESTAMP
            """,
            values,
        )
        return _as_dict(conn.execute("SELECT * FROM profile WHERE singleton = 1").fetchone())


def get_profile(path):
    _require_current_schema(path)
    with _connect(path) as conn:
        return _as_dict(conn.execute("SELECT * FROM profile WHERE singleton = 1").fetchone())


def upsert_person(path, alias, channel, stage, summary, status):
    payload = {
        "alias": alias,
        "channel": channel,
        "stage": stage,
        "summary": summary,
        "status": status,
    }
    _require_current_schema(path)
    validate_payload(payload)
    with _connect(path) as conn:
        conn.execute("BEGIN")
        _ensure_people_alias_unique_index(conn)
        conn.execute(
            """
            INSERT INTO people (alias, channel, stage, summary, status, updated_at)
            VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(alias) DO UPDATE SET
                channel = excluded.channel,
                stage = excluded.stage,
                summary = excluded.summary,
                status = excluded.status,
                updated_at = CURRENT_TIMESTAMP
            """,
            (alias, channel, stage, summary, status),
        )
        return _as_dict(conn.execute("SELECT * FROM people WHERE alias = ?", (alias,)).fetchone())


def list_people(path):
    _require_current_schema(path)
    with _connect(path) as conn:
        return [_as_dict(row) for row in conn.execute("SELECT * FROM people ORDER BY id")]


def add_plan(path, period, action, minimum, fallback):
    payload = {"period": period, "action": action, "minimum": minimum, "fallback": fallback}
    _require_current_schema(path)
    validate_payload(payload)
    with _connect(path) as conn:
        cursor = conn.execute(
            "INSERT INTO plans (period, action, minimum, fallback) VALUES (?, ?, ?, ?)",
            (period, action, minimum, fallback),
        )
        return _as_dict(conn.execute("SELECT * FROM plans WHERE id = ?", (cursor.lastrowid,)).fetchone())


def complete_plan(path, plan_id, result_summary):
    _require_current_schema(path)
    validate_payload({"result_summary": result_summary})
    with _connect(path) as conn:
        cursor = conn.execute(
            """
            UPDATE plans
            SET status = 'completed', completed_at = CURRENT_TIMESTAMP, result_summary = ?
            WHERE id = ?
            """,
            (result_summary, plan_id),
        )
        if cursor.rowcount == 0:
            raise StoreError(f"plan {plan_id} not found")
        return _as_dict(conn.execute("SELECT * FROM plans WHERE id = ?", (plan_id,)).fetchone())


def add_event(path, person_id, occurred_on, kind, user_action, observable_response, result, next_step):
    payload = {
        "occurred_on": occurred_on,
        "kind": kind,
        "user_action": user_action,
        "observable_response": observable_response,
        "result": result,
        "next_step": next_step,
    }
    _require_current_schema(path)
    validate_payload(payload)
    with _connect(path) as conn:
        cursor = conn.execute(
            """
            INSERT INTO events (
                person_id, occurred_on, kind, user_action, observable_response,
                result, next_step
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (person_id, occurred_on, kind, user_action, observable_response, result, next_step),
        )
        return _as_dict(conn.execute("SELECT * FROM events WHERE id = ?", (cursor.lastrowid,)).fetchone())


def update_event(path, event_id, payload):
    allowed = {
        "occurred_on", "kind", "user_action", "observable_response", "result", "next_step",
    }
    _require_current_schema(path)
    validate_payload(payload)
    unknown = set(payload) - allowed
    if unknown:
        raise StoreError(f"unsupported event fields: {', '.join(sorted(unknown))}")
    if not payload:
        raise StoreError("event update payload is empty")
    assignments = ", ".join(f"{field} = ?" for field in payload)
    values = tuple(payload.values()) + (event_id,)
    with _connect(path) as conn:
        cursor = conn.execute(f"UPDATE events SET {assignments} WHERE id = ?", values)
        if cursor.rowcount == 0:
            raise StoreError(f"event {event_id} not found")
        return _as_dict(conn.execute("SELECT * FROM events WHERE id = ?", (event_id,)).fetchone())


def delete_event(path, event_id):
    _require_current_schema(path)
    with _connect(path) as conn:
        row = _as_dict(conn.execute("SELECT * FROM events WHERE id = ?", (event_id,)).fetchone())
        if row is None:
            raise StoreError(f"event {event_id} not found")
        conn.execute("DELETE FROM events WHERE id = ?", (event_id,))
        return row


def add_review(path, event_id, keep_doing, improve, one_change, stop_pursuit):
    payload = {
        "keep_doing": keep_doing,
        "improve": improve,
        "one_change": one_change,
        "stop_pursuit": stop_pursuit,
    }
    _require_current_schema(path)
    validate_payload(payload)
    with _connect(path) as conn:
        cursor = conn.execute(
            """
            INSERT INTO reviews (event_id, keep_doing, improve, one_change, stop_pursuit)
            VALUES (?, ?, ?, ?, ?)
            """,
            (event_id, keep_doing, improve, one_change, int(bool(stop_pursuit))),
        )
        return _as_dict(conn.execute("SELECT * FROM reviews WHERE id = ?", (cursor.lastrowid,)).fetchone())


def list_reviews(path, event_id=None):
    _require_current_schema(path)
    with _connect(path) as conn:
        if event_id is None:
            rows = conn.execute("SELECT * FROM reviews ORDER BY id")
        else:
            rows = conn.execute("SELECT * FROM reviews WHERE event_id = ? ORDER BY id", (event_id,))
        return [_as_dict(row) for row in rows]


def list_plans(path):
    _require_current_schema(path)
    with _connect(path) as conn:
        return [_as_dict(row) for row in conn.execute("SELECT * FROM plans ORDER BY id")]


def list_events(path, person_id=None):
    _require_current_schema(path)
    with _connect(path) as conn:
        if person_id is None:
            rows = conn.execute("SELECT * FROM events ORDER BY id")
        else:
            rows = conn.execute(
                "SELECT * FROM events WHERE person_id = ? ORDER BY id", (person_id,)
            )
        return [_as_dict(row) for row in rows]


def forget_person(path, alias):
    _require_current_schema(path)
    validate_payload({"alias": alias})
    with _connect(path) as conn:
        row = conn.execute("SELECT id FROM people WHERE alias = ?", (alias,)).fetchone()
        if row is None:
            return {"deleted_people": 0}
        conn.execute("DELETE FROM people WHERE id = ?", (row["id"],))
        return {"deleted_people": 1}


def purge_all(path, confirmation):
    if confirmation != "DELETE ALL DATING DATA":
        raise ConfirmationError("exact confirmation phrase required")
    _require_current_schema(path)
    with _connect(path) as conn:
        for table in ("reviews", "events", "plans", "people", "profile"):
            conn.execute(f"DELETE FROM {table}")
    return {"purged": True}


def progress_report(path):
    _require_current_schema(path)
    with _connect(path) as conn:
        plans = conn.execute("SELECT COUNT(*) FROM plans").fetchone()[0]
        completed_plans = conn.execute(
            "SELECT COUNT(*) FROM plans WHERE status = 'completed'"
        ).fetchone()[0]
        reviews = conn.execute("SELECT COUNT(*) FROM reviews").fetchone()[0]
        event_rows = conn.execute(
            "SELECT kind, COUNT(*) AS count FROM events GROUP BY kind ORDER BY kind"
        ).fetchall()
        occurred_values = [
            row[0] for row in conn.execute("SELECT occurred_on FROM events ORDER BY id")
        ]

    parsed_dates = []
    for value in occurred_values:
        try:
            parsed = date.fromisoformat(value)
        except (TypeError, ValueError):
            parsed_dates = []
            break
        if value != parsed.isoformat():
            parsed_dates = []
            break
        parsed_dates.append(parsed)
    if parsed_dates and len(parsed_dates) == len(occurred_values):
        time_range = {
            "start": min(parsed_dates).isoformat(),
            "end": max(parsed_dates).isoformat(),
        }
    else:
        time_range = {"start": None, "end": None}
    return {
        "plans": plans,
        "completed_plans": completed_plans,
        "events_by_kind": {row["kind"]: row["count"] for row in event_rows},
        "reviews": reviews,
        "sample_size": len(occurred_values),
        "time_range": time_range,
    }


def _markdown_cell(value):
    if value is None:
        return ""
    return str(value).replace("|", "\\|").replace("\n", " ")


def _markdown_table(lines, title, columns, rows):
    lines.extend((f"## {title}", "| " + " | ".join(columns) + " |", "| " + " | ".join("---" for _ in columns) + " |"))
    for row in rows:
        lines.append("| " + " | ".join(_markdown_cell(row[column]) for column in columns) + " |")
    if not rows:
        lines.append("| " + " | ".join("" for _ in columns) + " |")
    lines.append("")


def export_markdown(path):
    _require_current_schema(path)
    with _connect(path) as conn:
        profile = conn.execute("SELECT * FROM profile WHERE singleton = 1").fetchone()
        people = conn.execute("SELECT * FROM people ORDER BY id").fetchall()
        plans = conn.execute("SELECT * FROM plans ORDER BY id").fetchall()
        events = conn.execute("SELECT * FROM events ORDER BY id").fetchall()
        reviews = conn.execute("SELECT * FROM reviews ORDER BY id").fetchall()

    lines = ["# Dating Action Coach 脱敏导出", ""]
    _markdown_table(
        lines,
        "画像",
        ("goal", "weekly_time", "channels", "style", "difficulty", "capability_goal"),
        [] if profile is None else [profile],
    )
    _markdown_table(lines, "对象", ("alias", "channel", "stage", "summary", "status"), people)
    _markdown_table(lines, "行动计划", ("period", "action", "minimum", "fallback", "status", "completed_at", "result_summary"), plans)
    _markdown_table(lines, "互动事件", ("person_id", "occurred_on", "kind", "user_action", "observable_response", "result", "next_step"), events)
    _markdown_table(lines, "复盘", ("event_id", "keep_doing", "improve", "one_change", "stop_pursuit"), reviews)
    return "\n".join(lines)


class _JsonArgumentParser(argparse.ArgumentParser):
    def error(self, message):
        self._print_message(json.dumps({"error": message}, ensure_ascii=False) + "\n", sys.stderr)
        raise SystemExit(2)


def _build_parser():
    parser = _JsonArgumentParser(prog="dating_store.py")
    parser.add_argument("--db", help="SQLite database path")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("init")

    profile = commands.add_parser("profile").add_subparsers(dest="profile_action", required=True)
    profile.add_parser("show")
    profile_set = profile.add_parser("set")
    for option in ("goal", "weekly_time", "channels", "style", "difficulty", "capability_goal"):
        profile_set.add_argument("--" + option.replace("_", "-"), dest=option, required=True)

    person = commands.add_parser("person").add_subparsers(dest="person_action", required=True)
    person.add_parser("list")
    person_show = person.add_parser("show")
    person_show.add_argument("alias")
    person_upsert = person.add_parser("upsert")
    person_upsert.add_argument("alias")
    person_upsert.add_argument("--channel", required=True)
    person_upsert.add_argument("--stage", required=True)
    person_upsert.add_argument("--summary", required=True)
    person_upsert.add_argument("--status", default="active")
    person_forget = person.add_parser("forget")
    person_forget.add_argument("alias")

    plan = commands.add_parser("plan").add_subparsers(dest="plan_action", required=True)
    plan.add_parser("list")
    plan_add = plan.add_parser("add")
    for option in ("period", "action", "minimum", "fallback"):
        plan_add.add_argument("--" + option.replace("_", "-"), dest=option, required=True)
    plan_complete = plan.add_parser("complete")
    plan_complete.add_argument("plan_id", type=int)
    plan_complete.add_argument("--result-summary", required=True)

    event = commands.add_parser("event").add_subparsers(dest="event_action", required=True)
    event_list = event.add_parser("list")
    event_list.add_argument("--person-id", type=int)
    event_add = event.add_parser("add")
    event_add.add_argument("--person-id", type=int, required=True)
    for option in ("occurred_on", "kind", "user_action", "observable_response", "result", "next_step"):
        event_add.add_argument("--" + option.replace("_", "-"), dest=option, required=True)
    event_update = event.add_parser("update")
    event_update.add_argument("event_id", type=int)
    for option in ("occurred_on", "kind", "user_action", "observable_response", "result", "next_step"):
        event_update.add_argument("--" + option.replace("_", "-"), dest=option)
    event_delete = event.add_parser("delete")
    event_delete.add_argument("event_id", type=int)

    review = commands.add_parser("review").add_subparsers(dest="review_action", required=True)
    review_list = review.add_parser("list")
    review_list.add_argument("--event-id", type=int)
    review_add = review.add_parser("add")
    review_add.add_argument("--event-id", type=int, required=True)
    for option in ("keep_doing", "improve", "one_change"):
        review_add.add_argument("--" + option.replace("_", "-"), dest=option, required=True)
    review_add.add_argument("--stop-pursuit", action="store_true")

    commands.add_parser("progress")
    commands.add_parser("export")
    purge = commands.add_parser("purge")
    purge.add_argument("--confirm", required=True)
    return parser


def _person_by_alias(path, alias):
    _require_current_schema(path)
    with _connect(path) as conn:
        return _as_dict(conn.execute("SELECT * FROM people WHERE alias = ?", (alias,)).fetchone())


def _dispatch(args, db):
    if args.command == "init":
        return initialize_db(db)
    if args.command == "profile":
        if args.profile_action == "show":
            return {"profile": get_profile(db)}
        return {"profile": set_profile(db, {field: getattr(args, field) for field in (
            "goal", "weekly_time", "channels", "style", "difficulty", "capability_goal"
        )})}
    if args.command == "person":
        if args.person_action == "list":
            return {"people": list_people(db)}
        if args.person_action == "show":
            return {"person": _person_by_alias(db, args.alias)}
        if args.person_action == "forget":
            return forget_person(db, args.alias)
        return {"person": upsert_person(db, args.alias, args.channel, args.stage, args.summary, args.status)}
    if args.command == "plan":
        if args.plan_action == "list":
            return {"plans": list_plans(db)}
        if args.plan_action == "complete":
            return {"plan": complete_plan(db, args.plan_id, args.result_summary)}
        return {"plan": add_plan(db, args.period, args.action, args.minimum, args.fallback)}
    if args.command == "event":
        if args.event_action == "list":
            return {"events": list_events(db, args.person_id)}
        if args.event_action == "delete":
            return {"event": delete_event(db, args.event_id)}
        if args.event_action == "update":
            fields = ("occurred_on", "kind", "user_action", "observable_response", "result", "next_step")
            return {"event": update_event(db, args.event_id, {field: getattr(args, field) for field in fields if getattr(args, field) is not None})}
        return {"event": add_event(db, args.person_id, args.occurred_on, args.kind, args.user_action,
                                    args.observable_response, args.result, args.next_step)}
    if args.command == "review":
        if args.review_action == "list":
            return {"reviews": list_reviews(db, args.event_id)}
        return {"review": add_review(db, args.event_id, args.keep_doing, args.improve, args.one_change,
                                      args.stop_pursuit)}
    if args.command == "progress":
        return progress_report(db)
    if args.command == "export":
        return export_markdown(db)
    return purge_all(db, args.confirm)


def main(argv=None):
    parser = _build_parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return int(exc.code)

    try:
        result = _dispatch(args, resolve_db_path(args.db))
    except (StoreError, sqlite3.Error, OSError, ValueError) as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1

    if args.command == "export":
        print(result)
    else:
        print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
