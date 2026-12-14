#!/bin/bash
# Kept as it ran: below this header, the file is as last saved where it ran (2026-12-05 03:05 UTC), with one path
# masked: <scratch> stands for the folder it ran from.
# It started most Modal runs: `watched_run.sh <log> <app> <seconds> <modal run arguments>` runs `modal run` and stops
# the app on a container startup failure or past the time limit.
# It cannot run from here as it stands: D names the folder it ran from.
# watched_run.sh <log> <app-name> <limit-seconds> <modal args...>: stop the client and its app on any startup failure.
log=$1; name=$2; limit=$3; shift 3
D="<scratch>"
cd $D && $D/withenv.sh ~/.local/bin/modal run "$@" > "$log" 2>&1 &
client=$!
stop_apps() {
  $D/withenv.sh ~/.local/bin/modal app list --json 2>/dev/null \
    | jq -r --arg n "$name" '.[] | select((.Description // .description) == $n and (.State // .state) != "stopped") | (.["App ID"] // .app_id)' \
    | while read -r app; do $D/withenv.sh ~/.local/bin/modal app stop "$app" >/dev/null 2>&1; echo "stopped $app" >> "$log"; done
}
start=$(date +%s)
while kill -0 $client 2>/dev/null; do
  if grep -qE 'crash-looping|failed during startup' "$log"; then
    echo "WATCHDOG: container startup failure, stopping" >> "$log"; kill $client; sleep 3; stop_apps; exit 3
  fi
  if [ $(( $(date +%s) - start )) -gt "$limit" ]; then
    echo "WATCHDOG: over $limit s, stopping" >> "$log"; kill $client; sleep 3; stop_apps; exit 4
  fi
  sleep 10
done
wait $client; rc=$?; echo "exit $rc" >> "$log"; exit $rc
