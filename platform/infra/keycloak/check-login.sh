#!/usr/bin/env bash
# Acceptance for exit item 7 (Keycloak): each test user logs in and its token carries exactly its realm role.
set -euo pipefail
: "${SECRETS_DIR:?Set the secret folder}" "${KC_URL:=http://127.0.0.1:8080}"
for pair in test-examinee-01:examinee test-examiner-01:examiner test-admin-01:admin; do
  u=${pair%%:*}; role=${pair##*:}
  tok=$(curl -fsS "$KC_URL/realms/ai-examiner/protocol/openid-connect/token" \
        -d grant_type=password -d client_id=ai-examiner-web -d username="$u" \
        --data-urlencode password@"$SECRETS_DIR/$u" | python3 -c 'import sys,json;print(json.load(sys.stdin)["access_token"])')
  roles=$(python3 - "$tok" <<'PY'
import base64, json, sys
p = sys.argv[1].split(".")[1]; p += "=" * (-len(p) % 4)
r = json.loads(base64.urlsafe_b64decode(p)).get("realm_access", {}).get("roles", [])
print(",".join(sorted(x for x in r if x in {"examinee", "examiner", "admin"})))
PY
)
  [[ "$roles" == "$role" ]] && echo "OK   $u -> $roles" || { echo "FAIL $u -> '$roles' (expected $role)"; exit 1; }
done
