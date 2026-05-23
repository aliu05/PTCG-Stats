from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class SessionConfig:
    username: str
    deck_name: str


@dataclass(frozen=True)
class StoredLog:
    game_id: str
    path: Path
