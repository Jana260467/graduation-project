#!/usr/bin/env bash
set -euo pipefail
admin_alias=${1:?Usage: bash setup-storage.sh ADMIN_MC_ALIAS}
[[ "$admin_alias" =~ ^[a-zA-Z][a-zA-Z0-9_-]*$ ]]
cd -- "$(dirname -- "$0")"
for bucket in speech-raw transcripts; do
  mc mb --ignore-existing "$admin_alias/$bucket"
  mc anonymous set none "$admin_alias/$bucket"
done
for policy in speech-uploader transcript-editor backup-reader; do
  mc admin policy create "$admin_alias" "week2-$policy" "policies/$policy.json"
done
