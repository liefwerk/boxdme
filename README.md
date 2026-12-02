# boxdMe

Local single-page HTMX app that fetches a public Letterboxd watchlist, enriches each movie with TMDB metadata, and groups it by mood/theme.

## Requirements

- Python 3.11+
- A TMDB API key from <https://www.themoviedb.org/settings/api>

## Setup

1. Copy `.env.example` to `.env`.
2. Set `TMDB_API_KEY` in `.env`.
3. Optional: set `PERSIST_USERNAME` to your Letterboxd username if you want your watchlist saved to disk.
4. Install dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Run

```bash
uvicorn app.main:app --reload
```

Open <http://127.0.0.1:8000>.

## Deploy

Every push to `main` deploys automatically through Woodpecker (`.woodpecker.yaml`):

1. The `test` step runs `pytest`; a failure stops the deploy.
2. The `deploy` step copies `app/`, `deploy/`, `pyproject.toml` and `README.md` into
   `/<path_to_root_folder>/boxdme` (`.env`, `.venv` and `boxdme.sqlite3` are left alone)
   and touches `.deploy-trigger`.
3. On the server, `boxdme-deploy.path` sees the trigger and runs `boxdme-deploy.service`, which
   fixes file ownership, runs `pip install -e .`, reloads systemd and restarts `boxdme.service`.

The Woodpecker repo must be **trusted** (with volumes allowed) for the host mount to work.

### One-time server setup

The units are linked rather than copied, so later changes to `deploy/` arrive with the next deploy:

```bash
sudo systemctl link /<path_to_root_folder>/boxdme/deploy/boxdme-deploy.service
sudo systemctl enable --now /<path_to_root_folder>/boxdme/deploy/boxdme-deploy.path
```

### Changing the units

- **`boxdme-deploy.service`**: a change takes effect one deploy late. The deploy that ships it
  still runs the previous version, which reloads systemd at the end; the next deploy uses the new
  one. To apply it right away, `touch .deploy-trigger` once after the pipeline finishes.
- **`boxdme-deploy.path`**: picked up by that same reload (if the watched path changes, check
  `systemctl status boxdme-deploy.path` afterwards).
- **A new unit file in `deploy/`**: not linked automatically; run `systemctl link` /
  `systemctl enable` for it once, like in the setup above.
- **`boxdme.service`** (the app itself) is not in the repo; edit it on the server as usual.

### Check or force a deploy

```bash
touch /<path_to_root_folder>/boxdme/.deploy-trigger           # redeploy what is on disk
sudo journalctl -u boxdme-deploy.service -n 20 --no-pager  # last deploy log
systemctl show boxdme.service -p ActiveEnterTimestamp      # when the app last restarted
```

## Storage and privacy

| Variable | Default | Meaning |
|----------|---------|---------|
| `PERSIST_USERNAME` | (empty) | If set, only this Letterboxd username is written to `boxdme.sqlite3`. |
| `WATCHLIST_RETENTION_HOURS` | `24` | Inactivity window before purging in-memory guest watchlists (the `PERSIST_USERNAME` data is kept indefinitely). |

- **Owner (`PERSIST_USERNAME`)**: watchlist, films and moods are stored in SQLite **indefinitely**; the retention purge never deletes them. Each sync replaces the owner's watchlist, and film metadata no longer linked to it is removed (followed by `VACUUM`). Rows left by any other username (e.g. a previous `PERSIST_USERNAME`) are still purged after the retention window.
- **Everyone else**: watchlists live **in server memory only** (not written to `users` / `user_films`). Entries are dropped after the same retention window without a sync. TMDB metadata already on disk from the owner may be **read** to speed up enrichment; guest syncs do not write new rows.
- If `PERSIST_USERNAME` is empty, **no** watchlist is persisted to disk (all usernames are session-only).

The UI labels each result as **Local cache** or **Session only**.

**Multi-worker note:** session cache is per process. Running multiple uvicorn workers without sticky sessions means guests may not hit the same memory between requests.

## Notes

- Only public Letterboxd watchlists are supported.
- Re-syncing the same user skips TMDB lookups when cached metadata is still valid.
