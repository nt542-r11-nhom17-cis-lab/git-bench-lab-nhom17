#!/usr/bin/env bash
set -euo pipefail

[[ $# -ge 2 ]] || { echo 'Usage: monitor-build.sh REPORT COMMAND [ARG ...]' >&2; exit 2; }
report=$1
shift
threshold=${CIS_RESOURCE_THRESHOLD:-85}
[[ $threshold =~ ^([1-9][0-9]?|100)$ ]] || { echo 'Invalid resource threshold' >&2; exit 2; }
cpu_sample() {
    awk 'NR==1 {for (i=2;i<=9;i++) total+=$i; print total, $5+$6}' /proc/stat
}

sample() {
    local total idle cpu memory disk
    read -r total idle < <(cpu_sample)
    cpu=$(awk -v total="$(( total - previous_total ))" -v idle="$(( idle - previous_idle ))" \
        'BEGIN {printf "%d", (total > 0 ? 100*(total-idle)/total : 0)}')
    memory=$(awk '/^MemTotal:/{total=$2} /^MemAvailable:/{free=$2} END{printf "%d", 100*(total-free)/total}' /proc/meminfo)
    disk=$(df -P "$PWD" | awk 'NR==2{gsub("%","",$5); print $5}')
    printf '%s\t%s\t%s\t%s\n' "$(date -u +%FT%TZ)" "$cpu" "$memory" "$disk" | tee -a "$report"
    if (( cpu >= threshold || memory >= threshold || disk >= threshold )); then
        echo "::warning title=Build resource threshold exceeded::CPU=$cpu RAM=$memory disk=$disk threshold=$threshold"
    fi
    previous_total=$total
    previous_idle=$idle
}

printf 'time_utc\tcpu_percent\tram_percent\tdisk_percent\n' >"$report"
read -r previous_total previous_idle < <(cpu_sample)
"$@" &
child=$!
trap 'kill "$child" 2>/dev/null || true' INT TERM
while kill -0 "$child" 2>/dev/null; do
    sleep 1
    sample
done
status=0
wait "$child" || status=$?
if [[ $(wc -l < "$report") -eq 1 ]]; then
    sample
fi
exit "$status"
