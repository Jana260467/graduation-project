#!/usr/bin/env bash
set -euo pipefail
umask 077
bundle=$(realpath -- "${1:?Usage: bash restore-test.sh BACKUP_DIR VERIFIED_SCRATCH_MOUNT [--inspect]}")
inspect=${3:-}
[[ -z "$inspect" || "$inspect" == --inspect ]]
scratch=$(realpath -- "${2:?Specify an IT-approved private encrypted scratch mount}")
[[ -d "$scratch" && -w "$scratch" ]]
cd -- "$(dirname -- "$0")"
backup_dir=$PWD
stage=$(mktemp -d "$scratch/week2-restore.XXXXXXXX")
project="ai-examiner-restore-${stage##*.}"
project=${project,,}
cd ../base-services

# Use a fresh project plus disposable secrets. Publish only to loopback.
export LAN_IP=127.0.0.1 POSTGRES_PORT=15432 MINIO_PORT=19000
export MINIO_CONSOLE_PORT=19001 KEYCLOAK_PORT=18080 SECRETS_DIR="$stage/secrets"
mkdir "$SECRETS_DIR"
for secret in pg_admin keycloak_db keycloak_admin minio_password; do
  value=$(openssl rand -hex 24 | tr -d '\r\n')
  printf '%s' "$value" > "$SECRETS_DIR/$secret"
done
value=$(openssl rand -hex 8 | tr -d '\r\n')
printf '%s' "$value" > "$SECRETS_DIR/minio_user"
unset value
chmod 0444 "$SECRETS_DIR"/*
compose=(docker compose -p "$project")
cleanup() {
  local result=$?
  if (( result )); then
    printf 'Restore check failed. Isolated project %s and private scratch %s retained for inspection.\n' "$project" "$stage" >&2
  fi
  exit "$result"
}
trap cleanup EXIT

(cd "$bundle" && sha256sum --check --quiet SHA256SUMS)
realm=$(python3 "$backup_dir/check-realm.py" "$bundle/realm.json")

"${compose[@]}" up -d --wait postgres minio
"${compose[@]}" exec -T postgres pg_restore -U postgres -d ai_examiner \
  --no-owner --no-privileges --exit-on-error --single-transaction < "$bundle/ai_examiner.dump"
"${compose[@]}" exec -T postgres psql -X -qAt -v ON_ERROR_STOP=1 -U postgres -d ai_examiner -f - \
  < "$backup_dir/pg-counts.sql" > "$stage/restored-row-counts.tsv"
diff "$bundle/row-counts.tsv" "$stage/restored-row-counts.tsv"
[[ -s "$stage/restored-row-counts.tsv" ]] || echo 'Schema has no tables; record that row-count coverage is empty.'

export MC_HOST_week2restore="http://$(cat "$SECRETS_DIR/minio_user"):$(cat "$SECRETS_DIR/minio_password")@127.0.0.1:$MINIO_PORT"
for bucket in speech-raw transcripts; do
  mc mb "week2restore/$bucket"
  mkdir -p "$stage/objects/$bucket"
  mc mirror "$bundle/objects/$bucket" "week2restore/$bucket"
  mc mirror "week2restore/$bucket" "$stage/objects/$bucket"
done
(cd "$bundle" && find objects -type f -print0 | LC_ALL=C sort -z | xargs -0 -r sha256sum) > "$stage/source-objects.sha256"
(cd "$stage" && find objects -type f -print0 | LC_ALL=C sort -z | xargs -0 -r sha256sum) > "$stage/restored-objects.sha256"
diff "$stage/source-objects.sha256" "$stage/restored-objects.sha256"
[[ -s "$stage/restored-objects.sha256" ]] || echo 'Buckets are empty; record that object-level coverage is empty.'

"${compose[@]}" run --rm --no-deps -T keycloak import < "$bundle/realm.json"
"${compose[@]}" up -d --wait keycloak
curl -fsS "http://127.0.0.1:$KEYCLOAK_PORT/realms/$realm/.well-known/openid-configuration" |
  python3 -c 'import json,sys; d=json.load(sys.stdin); sys.exit(not d["issuer"].endswith("/realms/"+sys.argv[1]))' "$realm"
if [[ "$inspect" == --inspect ]]; then
  printf 'Review roles with Student 4 at http://127.0.0.1:%s/ in the isolated project.\n' "$KEYCLOAK_PORT"
  read -r -p 'Press Enter when the authorized review is complete. '
fi
"${compose[@]}" stop keycloak
"${compose[@]}" run --rm --no-deps -T keycloak export --realm "$realm" </dev/null > "$stage/restored-realm.json"
python3 "$backup_dir/check-realm.py" "$stage/restored-realm.json" "$realm" >/dev/null
"${compose[@]}" down --volumes
printf 'Restore checks passed for %s. Fill the restore record and clear private scratch %s with IT.\n' "$realm" "$stage"
