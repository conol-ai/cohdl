#!/bin/sh
# Measure Espressif module STEPs in our land frames, a chunk at a time.
#
# Usage: tools/measure_esp32.sh VENV_PYTHON JOBS.tsv STEP_DIR OUT.jsonl [COUNT]
#
# JOBS.tsv rows: land <TAB> STEP file <TAB> "ox oy oz" <TAB> "rx ry rz" (the
# offset/rotation of Espressif's own footprint `(model …)` clause at the pinned
# commit). Lands already in OUT.jsonl are skipped; at most COUNT (default 5)
# new lands are measured per run, each appended as one JSON line. Reads local
# files only; fetching the STEPs is a separate, explicit step.
set -eu
py=$1 jobs=$2 dir=$3 out=$4 count=${5:-5}
here=$(dirname "$0")
done_n=0
touch "$out"
while IFS="$(printf '\t')" read -r land file off rot; do
    grep -q "\"land\":\"$land\"" "$out" && continue
    [ "$done_n" -ge "$count" ] && break
    m=$("$py" "$here/measure_models.py" "$dir/$file" "$off" "$rot")
    printf '{"land":"%s","file":"%s","offset":"%s","rotate":"%s","m":%s}\n' "$land" "$file" "$off" "$rot" "$m" >> "$out"
    echo "measured $land"
    done_n=$((done_n + 1))
done < "$jobs"
echo "$(wc -l < "$out") of $(wc -l < "$jobs") lands measured"
