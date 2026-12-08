# Pipeline repairs and backfills (2026-12-07)

## What was broken

`rawk-it.com` only showed 8 of 15 stations because the nightly ingest quietly stopped
for several of them. Three separate causes, none of them logged in a way that made
noise:

| Symptom | Cause | Evidence |
| --- | --- | --- |
| No plays after 2026-08-25 for kcrw | KCRW's tracklist API now rejects `page_size` > 500; `config.py` asked for 2000 | `400 {"error": "page_size may not exceed 500"}`, saved as a 47-byte `output/kcrw/json/by_day/.../playlist_*.json` |
| No plays after 2026-08-18 for wfuv | WFUV rebuilt its `on_air_playlist` Drupal view: the table left command index 3 of the `views/ajax` payload, and columns were renamed (`created` -> `air_time` on 2026-10-26, `field-artist` -> `artist`) | parser read `[3]['data']`, found no `<tbody>`, wrote header-only CSVs |
| 15,408 tracebacks in `thecurrent_daily_pipeline.log` | `InsertDayData` had no `output()`, and luigi 3.x reports `complete() == False` for output-less tasks, so `BackfillLastXDaysData` kept re-queueing its dependencies and failed with `RuntimeError: Unfulfilled dependencies at run time` | `venv/bin/python`: a no-output task returns `output() == []`, `complete() == False` |

Five more stations (wext, wyep, wehm, kkxt, wnxp) stopped for upstream reasons outside
our code: the NPR Composer widget stopped exposing `tracks` (`playlist: null`, last
real payload 2026-06-15) and TuneGenie's `/api/v1/brand/nowplaying/` returns
`404 {"meta":{"status":404,"error":"Not Found"}}` (kkxt/wehm/wnxp dead since Apr-Jun).

## Fixes (commits `f1849b5`, `a332893`, `9c535a0`)

- `config.py`: KCRW `page_size=500`.
- `parsers/wfuv.py`: scan the commands for the `<tbody>` instead of assuming index 3,
  accept both the old and new column names, raise when the table is missing instead of
  silently yielding zero rows.
- `pipelines/__init__.py`, `pipelines/thecurrent/db_tasks.py`: `InsertDayData` now writes
  a sentinel `output/<station>/inserted/<YYYYMMDD>.done`, so completion is real and a
  loaded day is never re-scanned; `InsertDayRangeData`/`BackfillLastXDaysData` became
  `luigi.WrapperTask`; one sqlite connection per day instead of per row; the per-row
  `print(t)` of every INSERT statement is gone.
- `scripts/server01/run_transforms.sh`: timestamped start/end plus the exit code
  (`transform.py` had last run in February 2026 and nothing said so).
- `scripts/server01/logrotate.thecurrent`: weekly, 8 rotations, compressed,
  `su jason jason` (required: `/var/log/thecurrent` is 0777). Install with
  `sudo cp scripts/server01/logrotate.thecurrent /etc/logrotate.d/thecurrent`.
  `/var/log/thecurrent` went from 2.3 GB to 241 MB on the first forced rotation.

These live on server01 (the scraper box), not rawkit-01: the GitHub Action only deploys
the web app. Deploy with `cd /home/jason/code/thecurrent && git pull --ff-only`.

## Backfill procedure

Sources differ per station. KCRW re-fetches history from its API (~1 year available);
WFUV's gap was recoverable from the JSON already on disk (the scrapers kept saving the
payload, only the parser was blind to it).

1. Delete the artifacts that hide the real work — an empty CSV makes
   `ConvertDayJsonToCsv` "complete", an error-body JSON makes `SaveDayJsonToLocal`
   "complete":

   ```sh
   cd /home/jason/code/thecurrent
   find output/wfuv/csv/2026/{08,09,10,11,12} -name '*.csv' -size -400c -delete           # header-only CSVs
   find output/kcrw/json/by_day/2026/{08,09,10,11,12} -name 'playlist_*.json' -size -1024c -delete  # error bodies
   find output/kcrw/csv/2026/{08,09,10,11,12} -name '*.csv' -size -400c -delete
   ```

   Note `-size -1024c`, not `-size -1k`: `find` rounds up to blocks, so `-size -1k`
   matches only empty files and a 47-byte error body slips through.
2. Also delete the load sentinels for any date being re-run on purpose:
   `rm output/<station>/inserted/<YYYYMMDD>.done`.
3. Run the range:

   ```sh
   export PYTHONPATH=.            # the luigi CLI needs the repo root on sys.path
   source venv/bin/activate
   luigi --module pipelines InsertDayRangeData \
     --start-date 2026-08-18 --end-date 2026-12-06 --service-name wfuv --local-scheduler
   ```

4. Refresh the site's read models (Postgres) with `scripts/server01/run_transforms.sh`
   and confirm the `postgres.*` transform tables contain the backfilled dates.

Done on 2026-12-07: wfuv 2026-08-18..2026-12-06 (111 days, 39,333 plays since Aug 1) and
kcrw 2026-08-25..2026-12-06 (104 days, 14,358 plays), zero blank artist/title rows.
