#!/usr/bin/env bash
set -euo pipefail
KC_DB_PASSWORD=$(cat /run/secrets/keycloak_db)
: "${KC_DB_PASSWORD:?Missing Keycloak database password}"
export KC_DB_PASSWORD

case "${1:-}" in
  start-dev)
    KC_BOOTSTRAP_ADMIN_PASSWORD=$(cat /run/secrets/keycloak_admin)
    : "${KC_BOOTSTRAP_ADMIN_PASSWORD:?Missing Keycloak bootstrap password}"
    export KC_BOOTSTRAP_ADMIN_PASSWORD KC_BOOTSTRAP_ADMIN_USERNAME=week2-admin
    ;;
  export)
    shift
    /opt/keycloak/bin/kc.sh export --file /tmp/week2-realm.json "$@" >&2
    exec cat /tmp/week2-realm.json
    ;;
  import)
    cat > /tmp/week2-realm.json
    set -- import --file /tmp/week2-realm.json --override=false
    ;;
esac

exec /opt/keycloak/bin/kc.sh "$@"
