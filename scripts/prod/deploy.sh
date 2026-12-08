#!/bin/bash
#
# Deploy The Current on rawkit-01.
#
#   ./scripts/prod/deploy.sh                deploy code only (what a push does)
#   ./scripts/prod/deploy.sh --with-deps    also pip install requirements.txt
#
# Code and dependencies move at two speeds on purpose. requirements.txt is where
# dependabot lands bumps that nothing has run against this app, so a push must
# never be able to upgrade a production dependency. Dependencies move when someone
# runs the workflow with "update dependencies" ticked, or passes --with-deps here.
#
# Triggered by .github/workflows/deploy.yml over SSH; safe to run by hand too.

set -euo pipefail

APP_DIR=/var/projects/thecurrent
BRANCH="${BRANCH:-master}"
SERVICE=thecurrent.service
SOCKET=/run/thecurrent.sock
DEPLOY_LOG=/var/log/thecurrent_deploy.log
PUBLIC_URL=https://www.rawk-it.com/api/last_updated

WITH_DEPS=0
if [ "${1:-}" = "--with-deps" ]; then
    WITH_DEPS=1
elif [ -n "${1:-}" ]; then
    echo "deploy: unknown argument '$1' (expected --with-deps or nothing)" >&2
    exit 2
fi

cd "$APP_DIR"

PREV="$(git rev-parse --short HEAD)"
echo "deploy: $APP_DIR branch=$BRANCH from $PREV"

git fetch origin --quiet --prune
git reset --hard --quiet "origin/$BRANCH"
NOW="$(git rev-parse --short HEAD)"
echo "deploy: checked out $NOW  '$(git log -1 --format=%s)'"

if [ "$WITH_DEPS" = 1 ]; then
    echo "deploy: installing requirements.txt into venv"
    source venv/bin/activate
    pip install --quiet -r requirements.txt
    pip check || echo "deploy: warning - pip reported dependency conflicts" >&2
fi

# PrivateTmp=yes means the service gets a fresh /tmp on every start, and
# config.CACHE_DIR is /tmp/thecurrent_cache - so the restart flushes the SQL
# cache for free and the next request repopulates it from Postgres.
echo "deploy: restarting $SERVICE"
systemctl restart "$SERVICE"

ok=0
body=""
for _ in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15; do
    sleep 2
    if body="$(curl -fsS --max-time 10 --unix-socket "$SOCKET" http://localhost/api/last_updated)"; then
        ok=1
        break
    fi
done

if [ "$ok" != 1 ]; then
    echo "deploy: FAILED - $SERVICE is not answering on $SOCKET; HEAD is $NOW" >&2
    systemctl --no-pager --full status "$SERVICE" >&2 || true
    journalctl -u "$SERVICE" -n 40 --no-pager >&2 || true
    echo "$(date -u +%FT%TZ) $PREV -> $NOW with_deps=$WITH_DEPS result=failed" >> "$DEPLOY_LOG"
    exit 1
fi

echo "deploy: healthy via $SOCKET  $body"

# Soft check of the whole path (nginx + TLS + DNS). Non-fatal: a CDN or DNS
# hiccup must not mark a good deploy red.
public="$(curl -fsS --max-time 20 "$PUBLIC_URL" || echo 'UNREACHABLE')"
echo "deploy: public $PUBLIC_URL -> $public"

echo "$(date -u +%FT%TZ) $PREV -> $NOW with_deps=$WITH_DEPS result=ok" >> "$DEPLOY_LOG"
echo "deploy: done $PREV -> $NOW"
