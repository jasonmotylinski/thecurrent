# Auto-deploy thecurrent from GitHub — design (approach B)

Date: 2026-12-07 · Status: agreed with Jason · Size: small change

## Intent

Pushing a commit to `master` should put that commit on the live site at
rawk-it.com without anyone SSHing into the server. Today deploys are hand-run,
which is why the production checkout sat five months behind master
(`4916aff` Feb 25 vs `c96f711` Jul 23) while the site kept serving happily.

## Why it works this way

`nesbtc-webapp` already does this from inside `.github/workflows/test.yml`: a
`deploy` job gated on the default branch that uses `appleboy/ssh-action` to run
`scripts/prod/deploy.sh` on the box. This repo copies that transport rather than
inventing a new one, so both Hetzner apps deploy the same way and one mental
model covers them.

The one place this repo must differ: nesbtc's script does `git reset --hard`
*and* `pip install -r requirements.txt` on every push. For thecurrent that is
unsafe, because `requirements.txt` is where dependabot lands bumps that nothing
has ever run against this app (prod venv: gunicorn 25.1.0 / gevent 25.9.1 /
dash 4.0.0 / duckdb 1.4.4; master pins: 25.3.0 / 26.4.0 / 4.1.0 / 1.5.2 — and
`git reset --hard` alone would have jumped 13 commits). Code and dependencies
therefore move at two speeds.

## Goals

- `push → master` deploys code, no human step, and the Action log is the deploy log.
- Dependencies upgrade only when explicitly asked for, on a manual run.
- A deploy that leaves the app not answering fails loudly instead of silently.
- `scripts/prod/deploy.sh` becomes safe to run by hand on the box too.

## Non-goals

- No container image, no registry, no Docker (rawkit-01 runs nginx +
  socket-activated gunicorn; there is no Docker anywhere on the Hetzner boxes).
- No automatic rollback, no blue/green, no test job gating the deploy. If this
  ever bites, the gates come later — the previous SHA is printed, so reverting
  is `git reset --hard <sha> && systemctl restart thecurrent.service`.
- No new deploy user, no DNS or Cloudflare changes.

## Anti-goals

- A push that silently upgrades a production dependency.
- A "green" deploy that did not actually change what the site serves.
- Requiring the private key to live anywhere in the repo or in a commit.

## Constraint discovered

The old `deploy.sh` could not have worked: it flushed redis (`redis-cli
flushdb`, but redis was replaced by diskcache in `9d598ec`), ran `alembic
upgrade head` (this repo has no alembic), and restarted `thecurrent.socket`
rather than `thecurrent.service` — gunicorn runs without `--reload`, so the
process keeps serving the old code.

## Approach

- **`.github/workflows/deploy.yml`** — `push` on `master`, plus
  `workflow_dispatch` with an `update_dependencies` boolean. `concurrency` group
  so two pushes can't interleave resets. Runs `appleboy/ssh-action@v1.0.3`
  against `DEPLOY_HOST` / `DEPLOY_USER` / `DEPLOY_SSH_KEY` secrets, `script_stop:
  true` so a non-zero exit on the box turns the run red.
- **`scripts/prod/deploy.sh`** — `set -euo pipefail`; `git fetch --prune` +
  `git reset --hard origin/master`; `--with-deps` opt-in runs
  `pip install -r requirements.txt`; `systemctl restart thecurrent.service`;
  then a hard health check on the gunicorn unix socket and a soft one on the
  public URL. Because the unit is `PrivateTmp=yes`, restart gives the service a
  fresh `/tmp` — and `config.CACHE_DIR` is `/tmp/thecurrent_cache`, so restarting
  flushes the SQL cache for free. Appends one line per deploy to
  `/var/log/thecurrent_deploy.log`.
- **Credentials** — a dedicated ed25519 deploy key, its public half pinned in
  root's `authorized_keys` on rawkit-01 with forwarding disabled, its private
  half only in the repo's Actions secrets. The box's git remote is anonymous
  HTTPS on a public repo, so the deploy needs no GitHub credentials on the
  server.

## Left to the builder

Exact retry count on the health check; whether the public-URL check is fatal
(it is not, so a CDN or DNS hiccup can't mark a good deploy red).

## Open, deliberately not in this change

The nightly luigi `Unfulfilled dependencies` false-negative (ksbr/kwss) and the
seven dead station scrapers are separate investigations.

## Implemented (2026-12-08)

- `864ad60` workflow + rewritten `deploy.sh` + this doc · `b8961ee` script-shape
  fix · `e02b53b` cache-boundary fix, deployed by the action.
- Bootstrap ordering gotcha: the commit that *adds* the workflow cannot be
  deployed by it, because the box still has the old `deploy.sh` until something
  updates it. The first push went red for exactly that reason (old script dies on
  `redis-cli`). The fix is a one-time manual `git fetch && git reset --hard
  origin/master` on the box, after which every push deploys itself.
- `appleboy/ssh-action@v1.0.3` gotcha: a multi-line `script:` using `if/fi` exits
  1 on the server with **no output at all**, and the step's `env:` block is not
  exported into the SSH session (`$UPDATE_DEPS` arrives empty). Pass a single
  line and interpolate the flag with an Actions expression, as nesbtc does.
- Verified live: `/var/log/thecurrent_deploy.log` has one line per deploy, and all
  11 diskcache entries now carry `expire_time` = 02:20 EST rather than 01:05 EST.
