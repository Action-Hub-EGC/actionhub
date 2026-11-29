#!/usr/bin/env bash
# ---------------------------------------------------------------------------
# Smoke test for a deployed ActionHub (staging on Render, or any other host).
#
# Usage:
#   scripts/smoke_test.sh <base_url> [expected_sha]
#
#   base_url      e.g. https://actionhub-staging.onrender.com
#   expected_sha  optional; /health must report this commit (full or short SHA)
#
# Environment (all optional):
#   SMOKE_TIMEOUT          seconds to wait for /health to come up (default 300).
#                          Render's free plan puts idle services to sleep and the
#                          first request wakes them up, which takes a while.
#   SMOKE_INTERVAL         seconds between attempts while waiting (default 10)
#   SMOKE_REQUEST_TIMEOUT  seconds a single request may take (default 60)
#   FAKENODO_URL           when set, <FAKENODO_URL>/health must answer too
#
# Needs only bash and curl. Exits 0 when every check passes, 1 otherwise and
# 2 on a usage error.
# ---------------------------------------------------------------------------

set -uo pipefail

usage() {
    echo "Usage: $0 <base_url> [expected_sha]" >&2
    exit 2
}

if [ $# -lt 1 ] || [ $# -gt 2 ] || [ -z "$1" ]; then
    usage
fi

BASE_URL=${1%/}
EXPECTED_SHA=$(printf '%s' "${2:-}" | tr '[:upper:]' '[:lower:]')
TIMEOUT=${SMOKE_TIMEOUT:-300}
INTERVAL=${SMOKE_INTERVAL:-10}
REQUEST_TIMEOUT=${SMOKE_REQUEST_TIMEOUT:-60}
FAKENODO_URL=${FAKENODO_URL:-}
FAKENODO_URL=${FAKENODO_URL%/}

ERROR_FILE=$(mktemp)
trap 'rm -f "$ERROR_FILE"' EXIT

FAILURES=0
STATUS=""
BODY=""
REASON=""

pass() { echo "  OK    $*"; }
fail() {
    echo "  FAIL  $*"
    FAILURES=$((FAILURES + 1))
}

# fetch <url>: sets STATUS (000 when curl could not get a response) and BODY.
# The body and the status both come through stdout, the status on the last
# line, so no file path has to be shared with curl (on Git Bash it may see
# paths differently from bash).
fetch() {
    local output
    output=$(curl -sS -w '\n%{http_code}' --max-time "$REQUEST_TIMEOUT" \
        -H 'Cache-Control: no-cache' "$1" 2>"$ERROR_FILE")
    STATUS=${output##*$'\n'}
    BODY=${output%$'\n'*}
    case "$STATUS" in [0-9][0-9][0-9]) ;; *) STATUS=000 ;; esac
}

# json_field <name>: value of a top-level string field in BODY, "null" when it
# is null, empty when it is missing. Enough for the flat JSON /health returns.
json_field() {
    printf '%s' "$BODY" \
        | sed -n -E 's/.*"'"$1"'"[[:space:]]*:[[:space:]]*("[^"]*"|null).*/\1/p' \
        | head -n 1 | tr -d '"'
}

curl_error() {
    tr '\n' ' ' <"$ERROR_FILE" | sed -E 's/^curl: \([0-9]+\) //; s/[[:space:]]+$//'
}

# sha_matches <sha>: true when it and EXPECTED_SHA name the same commit, one
# being a prefix of the other, so a short SHA works on either side.
sha_matches() {
    local actual
    actual=$(printf '%s' "$1" | tr '[:upper:]' '[:lower:]')
    [ -n "$actual" ] && [ "$actual" != null ] || return 1
    case "$actual" in "$EXPECTED_SHA"*) return 0 ;; esac
    case "$EXPECTED_SHA" in "$actual"*) return 0 ;; esac
    return 1
}

# app_is_healthy: checks the last /health response, explaining why in REASON.
app_is_healthy() {
    local db commit
    db=$(json_field db)
    commit=$(json_field commit)
    if [ "$STATUS" = 000 ]; then
        REASON="no response ($(curl_error))"
    elif [ "$STATUS" != 200 ]; then
        REASON="HTTP $STATUS, db=${db:-?}"
    elif [ "$db" != ok ]; then
        REASON="db=${db:-missing}"
    elif [ -n "$EXPECTED_SHA" ] && ! sha_matches "$commit"; then
        REASON="commit ${commit:-missing}, expected $EXPECTED_SHA"
    else
        REASON="db=ok, commit=${commit:-null}"
        return 0
    fi
    return 1
}

fakenodo_is_healthy() {
    local status
    status=$(json_field status)
    if [ "$STATUS" = 000 ]; then
        REASON="no response ($(curl_error))"
    elif [ "$STATUS" != 200 ] || [ "$status" != ok ]; then
        REASON="HTTP $STATUS, status=${status:-missing}"
    else
        REASON="status=ok"
        return 0
    fi
    return 1
}

# wait_until <label> <url> <check>: polls <url> until <check> passes or
# TIMEOUT seconds go by.
wait_until() {
    local label=$1 url=$2 check=$3 attempt=0
    local deadline=$((SECONDS + TIMEOUT))
    while :; do
        attempt=$((attempt + 1))
        fetch "$url"
        if "$check"; then
            pass "$label: $REASON (attempt $attempt)"
            return 0
        fi
        if [ $((SECONDS + INTERVAL)) -ge "$deadline" ]; then
            fail "$label: $REASON (gave up after $attempt attempts, ${TIMEOUT}s)"
            return 1
        fi
        echo "        $label: $REASON; retrying in ${INTERVAL}s"
        sleep "$INTERVAL"
    done
}

# check_page <path>: one GET that must answer 200 with an HTML page.
check_page() {
    local path=$1
    fetch "$BASE_URL$path"
    if [ "$STATUS" = 000 ]; then
        fail "GET $path: no response ($(curl_error))"
    elif [ "$STATUS" != 200 ]; then
        fail "GET $path: HTTP $STATUS, expected 200"
    elif ! printf '%s' "$BODY" | grep -qi '<html'; then
        fail "GET $path: HTTP 200 but the body is not an HTML page"
    else
        pass "GET $path: HTTP 200"
    fi
}

echo "Smoke test against $BASE_URL"
[ -z "$EXPECTED_SHA" ] || echo "Expected commit: $EXPECTED_SHA"

if ! wait_until "GET /health" "$BASE_URL/health" app_is_healthy; then
    echo "The application is not healthy; skipping the remaining checks."
    exit 1
fi

if [ -n "$FAKENODO_URL" ]; then
    wait_until "fakenodo GET /health" "$FAKENODO_URL/health" fakenodo_is_healthy
fi

# Pages that render from an empty database: no seeded data needed.
check_page /
check_page /explore
check_page /login

if [ "$FAILURES" -gt 0 ]; then
    echo "Smoke test FAILED: $FAILURES check(s) failed."
    exit 1
fi
echo "Smoke test passed."
