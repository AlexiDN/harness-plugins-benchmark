#!/usr/bin/env bash
# statusLine wrapper: saves the JSON Claude Code sends (rate_limits.five_hour, seven_day)
# to a file the benchmark reads before each run, then forwards the same input to the
# tiles-statusline plugin so the display does not change.
set -u
QUOTA_FILE="${BENCH_QUOTA_FILE:-$HOME/.cache/benchmark/quota.json}"
mkdir -p "$(dirname "$QUOTA_FILE")"
in=$(cat)
tmp="$QUOTA_FILE.tmp.$$"
printf '%s' "$in" | jq --arg ts "$(date +%s)" '. + {captured_at: ($ts | tonumber)}' > "$tmp" 2>/dev/null \
  && mv -f "$tmp" "$QUOTA_FILE"
rm -f "$tmp"
# history: one line per status refresh (time, 5 h %, 5 h reset, 7 d %) for quota analysis
printf '%s' "$in" | jq -r --arg ts "$(date '+%F %T')" \
  '[$ts, (.rate_limits.five_hour.used_percentage // "-"), (.rate_limits.five_hour.resets_at // "-"), (.rate_limits.seven_day.used_percentage // "-")] | @tsv' \
  >> "$(dirname "$QUOTA_FILE")/quota-history.tsv" 2>/dev/null || true
plugin=$(ls -d "$HOME"/.claude/plugins/cache/place-du-marche/tiles-statusline/*/statusline.sh 2>/dev/null | sort -V | tail -n 1)
if [[ -n $plugin ]]; then
  printf '%s' "$in" | bash "$plugin"
else
  printf '%s' "$in" | jq -r '"5h " + ((.rate_limits.five_hour.used_percentage // "?") | tostring) + "%"'
fi
