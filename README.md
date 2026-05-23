# PTCG Stats

Local tooling for storing Pokemon TCG Live game logs before turning them into playtesting stats.

## Ingest Logs

Start an interactive session:

```powershell
python cli.py
```

At startup you will be asked once for your username and deck name. Then paste each game log and type `END` on its own line to save it.

Logs are stored as plain text under:

```text
logs/<deck-slug>/games/<game-id>.txt
```

Each deck also keeps a `sessions.json` file listing every CLI session (start/end times, username) for that deck.

Type `quit` to exit the session.
