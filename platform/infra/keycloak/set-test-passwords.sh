#!/usr/bin/env bash
# Set the three Week 2 test users' passwords from files in the secret folder (never from Git or the command line).
# Usage (x86 server, after the realm import):  SECRETS_DIR=/srv/ai-examiner/secrets ./set-test-passwords.sh
set -euo pipefail
: "${SECRETS_DIR:?Set the secret folder}" "${KC_URL:=http://127.0.0.1:8080}" "${COMPOSE_PROJECT:=ai-examiner-week2}"
kc() { docker compose -p "$COMPOSE_PROJECT" exec -T keycloak /opt/keycloak/bin/kcadm.sh "$@"; }
kc config credentials --server http://localhost:8080 --realm master --user admin \
  --password "$(cat "$SECRETS_DIR/keycloak_admin")" >/dev/null
for u in test-examinee-01 test-examiner-01 test-admin-01; do
  f="$SECRETS_DIR/$u"
  [[ -s "$f" ]] || { echo "missing $f (one password per file)"; exit 2; }
  kc set-password -r ai-examiner --username "$u" --new-password "$(cat "$f")"
  echo "password set for $u"
done
echo "Now check each login gets its role: ./check-login.sh"
