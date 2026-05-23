from __future__ import annotations

from pathlib import Path

from .models import SessionConfig
from .storage import DEFAULT_LOGS_ROOT, LogStore

QUIT_COMMANDS = frozenset({"quit", "exit", "q"}) # Commands to exit the session.
END_MARKER = "END" # Ends the current game log.


def run_session(logs_root: Path = DEFAULT_LOGS_ROOT) -> None:
    print("PTCG Stats — log ingestion")
    print("Type quit at any prompt to exit.\n")

    config = _prompt_session_config()
    if config is None:
        return

    store = LogStore(logs_root)
    games_dir = store.init_session(config)
    print("\nSession started.")
    print(f"  Player: {config.username}")
    print(f"  Deck:   {config.deck_name}")
    print(f"  Folder: {games_dir}")
    print(f"\nPaste a game log, then type {END_MARKER} on its own line to save.")
    print("Commands: quit\n")

    try:
        while True:
            log_text = _read_game_log()
            if log_text is None:
                print("Goodbye.")
                return

            try:
                stored = store.save_log(config, log_text)
            except ValueError as error:
                print(f"Not saved: {error}\n")
                continue

            print(f"Saved: {stored.path}\n")
    finally:
        store.end_session()


def _prompt_session_config() -> SessionConfig | None:
    print("--- Session setup ---")

    username = _prompt_required("Your PTCG Live username")
    if username is None:
        return None

    deck_name = _prompt_required("Deck name")
    if deck_name is None:
        return None

    return SessionConfig(username=username, deck_name=deck_name)


def _prompt_required(label: str) -> str | None:
    while True:
        value = input(f"{label}: ").strip()
        if not value:
            print(f"{label} is required.")
            continue
        if value.lower() in QUIT_COMMANDS:
            return None
        return value


def _read_game_log() -> str | None:
    print("--- Paste game log below ---")
    lines: list[str] = []

    while True:
        try:
            line = input()
        except EOFError:
            break

        if line.strip() == END_MARKER:
            break

        if not lines and line.strip().lower() in QUIT_COMMANDS:
            return None

        lines.append(line)

    if not lines:
        return None

    return "\n".join(lines)


def main() -> None:
    run_session()
