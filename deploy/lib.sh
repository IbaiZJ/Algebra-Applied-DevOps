# Functions shared by the deployment scripts. Source this file, do not run it.

# wait_healthy CONTAINER: waits up to 30 seconds for its health check to pass
wait_healthy() {
  for _ in $(seq 1 30); do
    [ "$(docker inspect --format '{{.State.Health.Status}}' "$1" 2>/dev/null)" = healthy ] && return 0
    sleep 1
  done
  return 1
}

# smoke URL: uses the application as a visitor with an invalid session, 5 times.
# The web asks the API, the API asks the database, and the answer must be to go to the sign-in page.
smoke() {
  for _ in $(seq 1 5); do
    [[ "$(curl -fsS -m 5 -H 'Cookie: hospital_session=smoke-test' "$1")" == *"url=/login"* ]] || return 1
  done
}