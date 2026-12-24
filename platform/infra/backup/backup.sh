#!/usr/bin/env bash
set -euo pipefail
umask 077
target=${1:?Usage: bash backup.sh IT_TARGET BACKUP_MC_ALIAS [REALM]}
source_alias=${2:?Specify the read-only backup mc alias}
realm=${3:-ai-examiner}
[[ "$target" = /* && -d "$target" && -w "$target" ]]
[[ "$source_alias" =~ ^[a-zA-Z][a-zA-Z0-9_-]*$ && "$realm" =~ ^[a-zA-Z0-9._-]+$ ]]
[[ "${WRITES_PAUSED:-}" == yes ]] || { echo 'Pause database and bucket writes first'; exit 2; }
cd -- "$(dirname -- "$0")"
backup_dir=$PWD
target=$(realpath -- "$target")
if git -C "$target" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  echo 'Choose an IT backup target outside Git' >&2
  exit 2
fi
cd ../base-services
project=${WEEK2_COMPOSE_PROJECT:-ai-examiner-week2}
[[ "$project" =~ ^[a-z0-9][a-z0-9_-]*$ ]]
compose=(docker compose -p "$project")
"${compose[@]}" exec -T postgres pg_isready -U postgres -d ai_examiner >/dev/null
stage=$(mktemp -d "$target/.week2-incomplete.XXXXXXXX")
restart_keycloak=no

cleanup() {
  local result=$?
  if [[ "$restart_keycloak" == yes ]]; then
    "${compose[@]}" up -d --wait keycloak >&2 || result=1
  fi
  if (( result )); then printf 'Backup incomplete at %s\n' "$stage" >&2; fi
  exit "$result"
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

psql_counts=("${compose[@]}" exec -T postgres psql -X -qAt -v ON_ERROR_STOP=1 -U postgres -d ai_examiner -f -)
"${psql_counts[@]}" < "$backup_dir/pg-counts.sql" > "$stage/row-counts.tsv"
"${compose[@]}" exec -T postgres pg_dump -Fc -U postgres ai_examiner > "$stage/ai_examiner.dump"
"${psql_counts[@]}" < "$backup_dir/pg-counts.sql" | diff - "$stage/row-counts.tsv"
for bucket in speech-raw transcripts; do
  mkdir -p "$stage/objects/$bucket"
  mc mirror "$source_alias/$bucket" "$stage/objects/$bucket"
done

# The Week 2 installation has one Keycloak node. Record the maintenance window.
[[ -n "$("${compose[@]}" ps --status running -q keycloak)" ]]
restart_keycloak=yes
"${compose[@]}" stop keycloak
"${compose[@]}" run --rm --no-deps -T keycloak export --realm "$realm" </dev/null > "$stage/realm.json"
"${compose[@]}" up -d --wait keycloak
restart_keycloak=no
python3 "$backup_dir/check-realm.py" "$stage/realm.json" "$realm" >/dev/null
(
  cd "$stage"
  find ai_examiner.dump row-counts.tsv realm.json objects -type f -print0 |
    LC_ALL=C sort -z | xargs -0 sha256sum > SHA256SUMS
)
final="$target/week2-$(date -u +%Y%m%dT%H%M%SZ)-${stage##*.}"
mv -T -- "$stage" "$final"
printf 'Backup completed at %s\n' "$final"
