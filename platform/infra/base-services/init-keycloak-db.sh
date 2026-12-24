#!/usr/bin/env bash
# The Postgres image runs this once when it initializes an empty volume.
(
  set -euo pipefail
  KC_DATABASE_SECRET=$(cat /run/secrets/keycloak_db)
  : "${KC_DATABASE_SECRET:?Missing Keycloak database password}"
  export KC_DATABASE_SECRET
  psql --username "$POSTGRES_USER" --dbname postgres --set ON_ERROR_STOP=1 <<'SQL'
\getenv kc_password KC_DATABASE_SECRET
CREATE ROLE keycloak LOGIN PASSWORD :'kc_password';
CREATE DATABASE keycloak OWNER keycloak;
SQL
)
