# Keycloak realm (Week 2, exit item 7)

`realm-ai-examiner.json`: realm `ai-examiner` with the roles the guide asks for (examinee, examiner, admin),
one group per role, one test user per role and a public dev client. No passwords or secrets are in the file.

On the x86 server, after Student 3's stack is healthy:

    cd platform/infra/base-services
    KEYCLOAK_REALM_FILE=../keycloak/realm-ai-examiner.json docker compose -p ai-examiner-week2 -f compose.yaml -f realm-import.compose.yaml up -d --wait
    # one password per file in the secret folder: test-examinee-01, test-examiner-01, test-admin-01
    SECRETS_DIR=/srv/ai-examiner/secrets ../keycloak/set-test-passwords.sh
    SECRETS_DIR=/srv/ai-examiner/secrets ../keycloak/check-login.sh     # OK x3 = acceptance

Dev mode (`start-dev`) is for Week 2 only. Production mode with certificates comes before any real examinee.
