from __future__ import annotations

import json
import re
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from uuid import uuid4

from .models import SessionConfig, StoredLog


DEFAULT_LOGS_ROOT = Path("logs")


def slugify(value: str) -> str:
    normalized = value.strip().lower()
    slug = re.sub(r"[^a-z0-9]+", "-", normalized).strip("-")
    return slug or "untitled"


class LogStore:
    """Writes raw game logs to disk. No parsing or in-memory retention."""

    def __init__(self, logs_root: Path = DEFAULT_LOGS_ROOT) -> None:
        self.logs_root = logs_root
        self._active_deck_name: str | None = None
        self._active_session_id: str | None = None

    def games_dir(self, deck_name: str) -> Path:
        return self.logs_root / slugify(deck_name) / "games"

    def sessions_path(self, deck_name: str) -> Path:
        return self.games_dir(deck_name).parent / "sessions.json"

    def init_session(self, config: SessionConfig) -> Path:
        games_dir = self.games_dir(config.deck_name)
        games_dir.mkdir(parents=True, exist_ok=True)

        session_id = self._new_session_id()
        sessions = self._load_sessions(config.deck_name)
        sessions.append(
            {
                "session_id": session_id,
                "username": config.username,
                "deck_name": config.deck_name,
                "started_at": datetime.now(UTC).isoformat(),
                "ended_at": None,
            }
        )
        self._write_sessions(config.deck_name, sessions)
        self._active_deck_name = config.deck_name
        self._active_session_id = session_id
        return games_dir

    def end_session(self) -> None:
        if self._active_session_id is None or self._active_deck_name is None:
            return

        sessions = self._load_sessions(self._active_deck_name)
        for session in reversed(sessions):
            if session["session_id"] == self._active_session_id:
                session["ended_at"] = datetime.now(UTC).isoformat()
                break

        self._write_sessions(self._active_deck_name, sessions)
        self._active_deck_name = None
        self._active_session_id = None

    def save_log(self, config: SessionConfig, log_text: str) -> StoredLog:
        text = log_text.strip()
        if not text:
            raise ValueError("Log is empty.")

        games_dir = self.games_dir(config.deck_name)
        games_dir.mkdir(parents=True, exist_ok=True)

        game_id = self._new_game_id()
        path = games_dir / f"{game_id}.txt"
        path.write_text(text + "\n", encoding="utf-8")

        return StoredLog(game_id=game_id, path=path)

    def _load_sessions(self, deck_name: str) -> list[dict[str, Any]]:
        sessions_path = self.sessions_path(deck_name)
        legacy_path = sessions_path.with_name("session.json")

        if not sessions_path.exists() and legacy_path.exists():
            legacy_session = json.loads(legacy_path.read_text(encoding="utf-8"))
            sessions = [self._normalize_session_entry(legacy_session)]
            self._write_sessions(deck_name, sessions)
            return sessions

        return self._load_sessions_from_path(sessions_path)

    def _load_sessions_from_path(self, path: Path) -> list[dict[str, Any]]:
        if not path.exists():
            return []

        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, list):
            raise ValueError(f"Expected a JSON array in {path}")

        return [self._normalize_session_entry(session) for session in data]

    def _normalize_session_entry(self, session: dict[str, Any]) -> dict[str, Any]:
        if "session_id" not in session:
            started_at = session.get("started_at", datetime.now(UTC).isoformat())
            session["session_id"] = f"legacy-{started_at}"

        return session

    def _write_sessions(self, deck_name: str, sessions: list[dict[str, Any]]) -> None:
        sessions_path = self.sessions_path(deck_name)
        sessions_path.write_text(
            json.dumps(sessions, indent=2) + "\n",
            encoding="utf-8",
        )

    def _new_session_id(self) -> str:
        timestamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
        return f"{timestamp}-{uuid4().hex[:8]}"

    def _new_game_id(self) -> str:
        timestamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
        return f"{timestamp}-{uuid4().hex[:8]}"
