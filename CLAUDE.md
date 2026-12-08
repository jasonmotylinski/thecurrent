# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**The Current** (rawk-it.com) aggregates radio playlist data from 15 stations - 89.3 The
Current (kcmp), KEXP, KUTX, WXPN, WFUV, KCRW, KUOM, KKXT, WEHM, WNXP, WYEP, WFMU, KSBR,
KWSS, WEXT - normalizes it into one `songs` table, and serves analytics through a Flask
dashboard.

Each station publishes from a different upstream, and those upstreams change without
notice. Most outages in this repo have been an upstream moving, not a bug here - see
"Station upstreams" below before assuming the pipeline is broken.

## Common Commands

```bash
# Environment setup
virtualenv venv && source venv/bin/activate
pip install -r requirements.txt
export PYTHONPATH=.

# Running Luigi pipelines (from project root)
luigi --module pipelines.kexp.json_tasks SaveDayJsonToLocal --date=2024-01-01 --local-scheduler
luigi --module pipelines.kexp.csv_tasks ConvertDayJsonToCsv --date=2024-01-01 --local-scheduler
luigi --module pipelines.kexp.json_tasks SaveMonthJsonToLocal --year=2024 --month=1 --local-scheduler

# For The Current (HTML-based scraping)
luigi --module pipelines.thecurrent.html_tasks SaveDayHtmlToLocal --date=2024-01-01 --local-scheduler
luigi --module pipelines.thecurrent.csv_tasks ConvertDayHtmlToCsv --date=2024-01-01 --local-scheduler

# Re-scrape / backfill a date range for one station (see "Backfilling a station")
luigi --module pipelines InsertDayRangeData --start-date 2026-09-08 --end-date 2026-12-06 \
  --service-name kkxt --local-scheduler

# Rebuild the Postgres read models from SQLite after any backfill
./scripts/server01/run_transforms.sh

# Dashboard
python dashboard/server.py

# Tests
pytest
```

## Architecture

```
station APIs → Luigi (server01) → thecurrent.sqlite3:songs → transform.py/duckdb → Postgres → Flask (rawkit-01)
  (JSON/HTML)   save JSON, write CSV, insert      (source of truth)   sql/transforms/*.sql    read models   dashboard
```

### Key Layers

1. **Pipeline Layer** (`pipelines/`): Luigi-based ETL tasks
   - Base classes in `pipelines/__init__.py`: `BaseSaveDayJsonToLocal`, `BaseConvertDayJsonToCsv`
   - Each station has its own subdirectory with `json_tasks.py` and `csv_tasks.py`
   - Pattern: Fetch JSON → Parse to CSV → Insert to database

2. **Configuration** (`config.py`): Service definitions with API URLs, file paths, service IDs
   - Each service is a class (e.g., `KEXP`, `KUTX`) with constants
   - `SERVICES` dict maps service names to their config classes
   - Service IDs are load-bearing (they appear in every `songs.id`): 1 kcmp, 2 kexp,
     3 kutx, 4 wxpn, 5 wfuv, 6 kcrw, 7 kuom, 8 kkxt, 9 wehm, 10 wnxp, 11 wyep,
     12 wfmu, 13 ksbr, 14 kwss, 15 wext

3. **Dashboard** (`dashboard/`): Flask web app
   - `routes.py`: REST endpoints
   - `data.py`: queries via `get_data(filename, cache_expire_secs, params)`, results
     cached as JSON in diskcache until `next_cache_boundary_secs()` (the next 02:20 US
     Eastern - after the 01:05 ingest and 01:45 transforms, so a page does not go stale
     mid-day). `search_songs` uses 30 s instead.
   - `db.py`: singleton SQLAlchemy engine + diskcache handles
   - SQL queries stored in `sql/` directory (files use `%(name)s` filled by Python `%`
     formatting, *not* bound parameters)

4. **Metadata Enrichment**: Separate pipelines for MusicBrainz, Spotify, Wikipedia, Discogs, Every Noise

### Database

- **Ingest store:** SQLite `thecurrent.sqlite3` on server01. Main table `songs`
  (id, artist, title, album, played_at, service_id, 30+ fields). This is the source of
  truth - Postgres is rebuilt from it.
- **Serving store:** PostgreSQL (`config.DB_PG_CONN`), holding only derived tables that
  `sql/transforms/*.sql` rebuilds wholesale with `CREATE OR REPLACE TABLE postgres.x AS
  SELECT ... FROM sqlite.x`:
  `songs_day_of_week_hour` (the main one - **`played_at` is a `date` here, not a
  timestamp**), `songs_min_played_at`, `artists` (547,981 rows), `calendar`,
  `artist_genres`. A backfill is invisible to the site until transforms run.
  - Legacy tables no transform writes and no app code reads:
    `artists_day_of_week_hour`, `songs_alltime_top`, `songs_alltime_top_timeseries`.
- **Cache:** `diskcache` (not Redis) on disk at `config.CACHE_DIR`
  (`/tmp/thecurrent_cache`; the systemd unit uses `PrivateTmp=yes`, so restarting the
  service flushes it).
- `id` is `sha256(played_at + artist + title + service_id)` (`create_id` in
  `pipelines/__init__.py`), which is also the dedup key. Keep the exact `played_at`
  string a station's parser produces, or a re-run duplicates history instead of skipping.
- See `datamodel.md` for the full ER diagram.

## Adding a New Radio Station

1. Add service class to `config.py` with API URL, paths, service ID
2. Create `pipelines/[service_name]/` directory
3. Implement `json_tasks.py` extending `BaseSaveDayJsonToLocal`
4. Implement `csv_tasks.py` extending `BaseConvertDayJsonToCsv`
5. Add to `SERVICES` dict in config.py

## Linting

Ruff is configured in `pyproject.toml` (ignores E501 long lines).

## Production: server01

The live Spotify playlist is updated on **server01** by cron (`crontab -l` under user `jason`):

```
*/2 * * * * /home/jason/code/thecurrent/scripts/server01/run_playlists_live.sh  >> /var/log/thecurrent/thecurrent_run_playlists_live.log 2>&1
5 1  * * *  .../run_daily_pipeline.sh  >> /var/log/thecurrent/thecurrent_daily_pipeline.log 2>&1
45 1 * * *  .../run_transforms.sh      >> /var/log/thecurrent/transforms.log 2>&1
5 2  * * *  .../run_playlists.sh        >> /var/log/thecurrent/playlists.log 2>&1
```

`run_playlists_live.sh` activates the venv and runs `playlist_kcmp_last100played.py`
(scrapes thecurrent.org → updates Spotify playlist `3PolUEn6bpV7PPQO8EKkAc`). Code lives at
`/home/jason/code/thecurrent` (a git checkout — check `git log` there for the deployed commit).

If the symptom is "a station is missing or stale on the site" instead, start at
"Station upstreams" and "Backfilling a station" below - that has been every outage so far.

### Troubleshooting "playlist stopped updating"

Diagnose on the box, don't guess from the code. SSH in and check the log + token, not just recent commits.

1. **Log:** `tail -60 /var/log/thecurrent/thecurrent_run_playlists_live.log`
   - The script configures logging *after* `from rawkit_playlist import playlist` (line 8), and that
     import calls `spotify.current_user()` at module load. So an auth failure crashes **before** any
     JSON log line is written — the last JSON timestamp in the log marks when it last worked.

2. **Most common cause — Spotify OAuth token can't refresh.** spotipy falls back to the interactive
   flow ("Enter the URL you were redirected to:") and cron has no TTY, so it dies with
   `EOFError: EOF when reading a line`. Inspect the token cache:
   ```
   cd /home/jason/code/thecurrent
   python3 -c "import json; d=json.load(open('.cache')); print(sorted(d)); print('refresh:', bool(d.get('refresh_token')))"
   ```
   If `refresh_token` is **False/missing**, that's the bug — access tokens last ~1h and can't self-renew.
   **Fix:** re-auth once interactively so a refresh token is written, then cron self-heals:
   ```
   cd /home/jason/code/thecurrent && source venv/bin/activate && python playlist_kcmp_last100played.py
   ```
   Paste the redirect URL when prompted, then re-run the key check to confirm `refresh_token` is present.

3. **Log bloat:** every-2-min crashes append full tracebacks and the log grew to ~1 GB
   per file. Fixed 2026-12-07: `scripts/server01/logrotate.thecurrent`, installed as
   `/etc/logrotate.d/thecurrent` (weekly, 8 rotations, compress, and `su jason jason`
   - logrotate refuses to touch logs in the 0777 `/var/log/thecurrent` without it).

Note: the `America/New_York` vs `America/Chicago` timezone in `get_recent_songs()` has churned across
commits (`8464ce7` even introduced `'America/New York'` with a space — an invalid pytz name). Verify
the deployed commit, but it's rarely the cause of a full outage — auth is.

## Two production boxes

| Box | Role | Deploy |
| --- | --- | --- |
| **server01** | scraper / ETL host: `/home/jason/code/thecurrent`, SQLite `thecurrent.sqlite3`, the four cron jobs, Postgres at 100.75.242.34:5432 | `git pull --ff-only` in that checkout (manual) |
| **rawkit-01** | the web app: `/var/projects/thecurrent`, systemd `thecurrent.service` (gunicorn on unix socket `/run/thecurrent.sock`) behind Caddy at https://www.rawk-it.com | automatic: push to `master` runs `.github/workflows/deploy.yml` (`appleboy/ssh-action` → `scripts/prod/deploy.sh`) |

So a change to `config.py` or `pipelines/` needs a pull on server01, and a change to
`dashboard/` deploys itself. Design + gotchas for the deploy path:
`docs/superpowers/specs/2026-12-07-auto-deploy-design.md`. Repo default branch is
`master`, not `main`.

## Station upstreams

Three families, all unauthenticated, all discovered by reading the station's own page:

- **NPR Composer widget** - `GET api.composer.nprstations.org/v1/widget/<widget_id>/day?date=YYYY-MM-DD&format=json`.
  Still used by kexp `505edae9e1c8915b50b44af9`, kutx `50c5f686a93e91b014000004`,
  wxpn `512b7798a93e913ec600bd94`. Rows arrive under `onToday[].playlist` with
  `artistName`/`trackName` and `_start_time` formatted `MM-DD-YYYY HH:MM:SS`, no offset -
  the parsers guess one, which is why the revived stations below had to change files.
  **`playlist: null` on every block means the station stopped publishing to Composer;
  there is no API-side flag that brings it back** (that is how WYEP/WEXT died).
- **NPR Cadence** - `POST https://cadence.nprstations.org/api/cadence/widget/` with
  `{"channelId": "<uuid>", "startDate": D, "endDate": D, "from": 0, "size": 1000,
  "includeProgramDetails": true, "includeSongs": true}` (JSON body, `Accept:
  application/json`; GET works with no params, GET with query params is 405, `size>1000`
  is 400). WYEP `d969d497-6e65-4dba-9da9-637bb8006c44`, WEXT
  `40a54b80-8f93-418b-8141-44ad19daf42e`. Rows at `episodes[].episode.songs[]` with
  `title`, **`artist` as a list**, `album`, `duration` (ms) and
  `start.{utc,local,timezone}` - `start.local` is ISO *with* the station offset, so no
  guessing. **`includeSongs` is required** or a dated query returns episode shells with no
  tracks. History runs back ~13 years (a 30-day batch is ~1.4 s / 3 MB).
- **TuneGenie v2** - `GET https://api.tunegenie.com/v2/brand/nowplaying/?apiid=m2g_bar&b=<callsign>&since=<ISO-UTC>&until=<ISO-UTC>`.
  `apiid` is mandatory (missing → 403, wrong value → 403 `No such user`), brand is a
  param now (kkxt, wehm, wnxp). Response is a **bare list** (v1 wrapped it in
  `{"response": [...]}`), newest first, fields `sid, sslg, aslg, song, artist,
  played_at, played_at_display` - no album (second call
  `/v2/music/track/?apiid=m2g_bar&b=X&sid=N&sslg=&aslg=`) and no duration at all.
  **Retention is a rolling ~90 days and an out-of-window date answers `200 []`**, so
  `get_json()` raises on empty rather than writing a silent zero-play day. Ranges over
  ~30 days can 502 → query per day. The old `https://<brand>.tunegenie.com/api/v1/...`
  host is retired entirely (404 "you need a software update").

Others: `tracklist-api.kcrw.com` (a KCRW day is ~90 plays; **`page_size` must be ≤ 500**
or every date 400s), WFUV's Drupal `views/ajax` (a list of commands; find the one whose
`data` contains a `<tbody>`, columns `views-field-air-time` / `-title` / `-artist`, old
files say `created` / `field-artist`), and station-specific HTML/JSON for kcmp, wfmu,
ksbr, kwss, kuom.

## Backfilling a station

`output/` artifacts are luigi's completion evidence, so dead ones must be deleted first:
an existing (even zero-row) CSV makes `ConvertDayJsonToCsv` complete, and an existing
(error-body) JSON makes `SaveDayJsonToLocal` complete. Load completion is the sentinel
`output/<station>/inserted/YYYYMMDD.done`.

```sh
cd /home/jason/code/thecurrent && export PYTHONPATH=. && source venv/bin/activate
rm -f output/kkxt/inserted/2026{09,10,11,12}*.done
find output/kkxt/csv/2026/{09,10,11,12} -name '*.csv' -size -400c -delete
find output/kkxt/json/by_day/2026/{09,10,11,12} -name 'playlist_*.json' -size -1024c -delete
luigi --module pipelines InsertDayRangeData --start-date 2026-09-08 --end-date 2026-12-06 \
  --service-name kkxt --local-scheduler
./scripts/server01/run_transforms.sh   # ~5 min, this is what makes it visible on the site
```

- Paths: `output/<station>/json/by_day/YYYY/MM/playlist_YYYYMMDD.json`,
  `output/<station>/csv/YYYY/MM/YYYYMMDD.csv`.
- `find -size -1k` matches only *empty* files (sizes round up to 1 KB blocks) - use
  `-size -1024c`.
- The luigi CLI fails with `ModuleNotFoundError: No module named 'pipelines'` without
  `PYTHONPATH=.`.

## Hazards and known issues

- **Luigi completion contract:** a Task with no `output()` is never complete, so its
  parent re-queues it and then dies with `RuntimeError: Unfulfilled dependencies at run
  time`. This produced 15,408 tracebacks in the daily log (fixed `a332893`). Any new
  terminal task needs an output sentinel.
- **Silence is the failure mode here.** Every parser should raise on an empty/unparseable
  day; three stations lost months of data to a zero-row CSV that looked like success.
- **SQL is `%`-interpolated, not parameterized** (`get_data()` / `_execute_sql_with_wildcards()`
  build the statement from `sql/*.sql` + `params`), and `routes.py` passes URL values
  (`artist`, `day_of_week`, `hour`, the search term) straight in. Only manual escaping in
  `search_songs`. Fix before exposing this to untrusted traffic.
- **Slowest cold queries** (measured prod, 2026-12-07): `get_artist_top_songs_timeseries`
  12.6 s, `get_top_100_songs_timeseries` 8.7 s, `get_popular_all_time_timeseries` 5.3 s,
  `get_song_analytics` 4.2 s. Cached until the next boundary, so it is a first-hit cost.
  `search_songs` parallel-seq-scans the 547,981-row `artists` table (~127 ms) because
  `pg_trgm` is not installed - `sql/CREATE_INDEX_trgm_artist.sql` exists but was never
  applied to the serving database.
- **The nightly cron jobs are time-sliced, not chained** (01:05 pipeline → 01:45
  transforms → 02:05 playlists). The pipeline has over-run its slot (Nov 12 2026:
  01:05→02:09), so transforms and Spotify updates can read half-updated data.
- `get_artist_titles_from_yesterday()` uses `datetime.now()`, so "yesterday" depends on
  the host timezone (server01 is US Eastern; rawkit-01 is UTC).
- Old WEXT/WYEP rows are stamped `-06:00` (Central) though both stations are Eastern -
  the pre-Cadence parsers hardcoded it. Left alone: `played_at` is part of `songs.id`.
- WEHM's upstream stopped publishing playlists on 2026-10-22; it stays in the nightly run
  as a canary and will keep raising `TuneGenie returned no plays` until the station resumes.
- WYEP/WEXT/KKXT/WNXP have an **unrecoverable hole** (TuneGenie's 90-day window; the
  Composer gap) - KKXT/WNXP Apr 27 → Sep 7 cannot be refilled.
