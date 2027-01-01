#!/usr/bin/env bash
# Acts as a user during a deployment: asks for the application again and again until Ctrl+C, and then shows a summary.
# Usage: ./probe.sh <url>
# Output per request: <build of the web> <ok | error | no-answer>
#   ok         the web, the API and the database answered (the same check as the smoke test)
#   error      there was an answer, but it was not the correct one
#   no-answer  nobody answered
URL="${1:?usage: ./probe.sh <url>}"
RESULTS="$(mktemp)"

now() { local t="${EPOCHREALTIME/,/.}"; echo "${t%.*}${t#*.}"; }   # microseconds
LAST_OK="" DOWN="" INTERRUPTIONS=()

STOP=""
trap 'STOP=yes' INT TERM

while [ -z "$STOP" ]; do
  PAGE="$(curl -s -m 5 -H 'Cookie: hospital_session=smoke-test' "$URL")"
  [ -z "$STOP" ] || break
  # Next.js writes in each page the identifier of its build, so it shows which version answers
  if [[ "$PAGE" =~ \"b\\\":\\\"([A-Za-z0-9_-]+) ]]; then BUILD="${BASH_REMATCH[1]:0:6}"; else BUILD="-"; fi
  if [[ "$PAGE" == *"url=/login"* ]]; then
    T="$(now)"
    if [ -n "$DOWN" ] && [ -n "$LAST_OK" ]; then INTERRUPTIONS+=("$((T - LAST_OK))"); fi
    LAST_OK="$T" DOWN="" RESULT=ok
  else
    DOWN=yes
    if [ -z "$PAGE" ]; then RESULT=no-answer; else RESULT=error; fi
  fi
  echo "$BUILD $RESULT" | tee -a "$RESULTS"
  sleep 0.1
done

echo "--- summary (build, result) ---"
sort "$RESULTS" | uniq -c | sort -rn
echo "--- interruptions: ${#INTERRUPTIONS[@]} ---"
for i in "${INTERRUPTIONS[@]}"; do awk -v us="$i" 'BEGIN { printf "%.1f s without service\n", us / 1000000 }'; done
[ -z "$DOWN" ] || echo "the service was still down at the end"
rm -f "$RESULTS"
