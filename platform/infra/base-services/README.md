# x86 base services and MinIO access

## Server readiness

| IT / Student 4 input | Planned setting | Live record |
| --- | --- | --- |
| Approved x86 Linux server and restricted LAN interface | Private lab VLAN | Awaiting IT |
| Operator accounts and Docker permissions | Named accounts only. Treat Docker access as privileged. | Awaiting IT |
| Software and storage | Docker Engine with Compose v2 or newer, mounted durable Docker storage, `mc`, curl, Python 3 and Bash | Record versions and free space |
| Spark LAN access | Test from an authorized Spark or lab client | Pending |
| Postgres TCP 5432 | Team 2/application hosts only | Pending |
| MinIO TCP 9000 and console 9001 | Speech hosts on 9000, operators only on 9001 | Pending |
| Keycloak TCP 8080 | Lab test clients only, Week 2 dev mode | Pending |

IT should restrict published Docker ports on the lab VLAN and verify traffic
from allowed and denied networks. Binding a specific address controls the
interface. The source allowlist needs network or Docker-aware firewall rules.
Use only test credentials and synthetic content with the Week 2 HTTP endpoints.
Before Student 2 uploads participant recordings, obtain the approved storage
deployment, transport protection and DPO approval for the recording protocol.

## Bring up the stack

1. Copy `.env.example` to a private `.env`. Fill `LAN_IP` and `SECRETS_DIR`.
   Use `127.0.0.1` for an isolated rehearsal. On the x86 host, set an approved
   interface address. Avoid all-interface binds.
2. Create the host secret directory outside Git with owner-only directory
   traversal. Put separate values into `pg_admin`, `keycloak_db`,
   `keycloak_admin`, `minio_user` and `minio_password` there. Compose mounts each
   secret only where needed. Use one plain-text value per file with no BOM or
   Windows CRLF. Give the container readers permission on each file
   using the actual UID/GID or use read-only 0444 secret files within a 0700
   host directory owned by the operator, with IT approval. Check access with
   rootless/UID-mapped Docker before startup. Never paste values into chat,
   command history, evidence or Compose environment sections.
3. Confirm the pinned Keycloak and proposed MinIO build with IT. The bundled
   Dockerfile builds the archived community source tag for synthetic rehearsal.
   The former Quay image returned HTTP 401 on this machine. Student 2 reported unresolved
   approval of the on-site S3 backend. Use the IT-approved supported image or
   server for participant audio, then repeat the bucket and uploader checks.
4. Run the following from this folder.

       docker compose -p ai-examiner-week2 config --quiet
       docker build -f MinIO.Dockerfile -t ai-examiner/minio:week2 .
       docker compose -p ai-examiner-week2 pull postgres keycloak
       docker compose -p ai-examiner-week2 up -d --wait
       docker compose -p ai-examiner-week2 ps

5. After Student 4 supplies the realm JSON, set `KEYCLOAK_REALM_FILE` and run:

       docker compose -p ai-examiner-week2 -f compose.yaml -f realm-import.compose.yaml up -d --wait

   The startup import skips an existing realm. Student 4 owns later realm
   updates, test users and role verification. The Compose override is needed
   for startup import only. The realm persists in the Keycloak database.
6. Record sanitized output for all three healthy services. Rehearse Postgres
   `SELECT 1`, MinIO readiness and Keycloak OIDC discovery. Create synthetic
   persistence markers, get IT approval for the reboot, then show the same
   checks and markers after reboot. Save host boot time, service health and
   witnesses in the Team 2 evidence location. PostgreSQL init runs on an empty
   data volume only. Keep the persistent volumes in place when stopping services.

## Set up private storage and test the speech handoff

Install the IT-approved `mc` client. The upstream Windows binary link
returned HTTP 410 in the rehearsal environment. For an approved lab source
build with Go, use `go install github.com/minio/mc@RELEASE.2025-08-13T08-35-41Z`.

With a private, IT-provisioned MinIO admin alias (`MC_CONFIG_DIR` kept private):

    bash setup-storage.sh week2-admin

Create dedicated identities with Student 4 through the approved admin workflow.
Attach `week2-speech-uploader` to the speech identity, `week2-transcript-editor`
to the transcript identity and `week2-backup-reader` to the read-only backup
identity. For example, with an already provisioned identity:

    mc admin policy attach week2-admin week2-speech-uploader --user speech-week2

The MinIO permissions govern S3 operations. Keycloak realm roles support
application login. Student 4 supplies the speech identity and shares only the
scoped key, secret, endpoint, transport mode and bucket with Student 2 through
the approved secret channel. Do not grant recorder keys object deletion.
Handle withdrawal through the authorized on-site operator workflow.

Provide `speech-raw` to Student 2. The policy supports both a flat pseudonymous
filename and a speaker-folder key. Verify the actual upload key against the
reviewed Student 2 uploader. Test one **synthetic** rehearsal WAV with Student
2's uploader, including read-back SHA-256 and duplicate handling. With the
transcript identity, verify that an operation against `speech-raw` returns
`AccessDenied`, and verify anonymous reads fail. Record UTC timestamp, status,
role and test object key. Retain sanitized evidence only. Student 2 owns audio
QC and the actual participant recording process.
