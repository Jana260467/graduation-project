# Backup and isolated restore

Run on approved Linux with Docker Compose, MinIO `mc`, Bash, GNU coreutils,
Git, curl, Python 3 and OpenSSL. Coordinate the target, retention, encryption,
access and restore observation with institutional IT. Work outside Git.
Back up synthetic fixtures for the initial rehearsal. Use a dedicated IT
scratch mount with sufficient space for the mirror. Docker volumes that hold
restored data also need approved protected storage.

1. Have IT provision a named mounted target and read-only S3 backup alias.
   Verify mount and capacity before each run (for example `findmnt --target`
   and `df -h`). The alias must read both private buckets.
2. Seed synthetic rows in the application database and objects in both
   buckets for a meaningful first trial. Pause application writes and bucket
   uploads for the backup window. The source project defaults to
   `ai-examiner-week2`. Set `WEEK2_COMPOSE_PROJECT` only for another designated
   source project. The script stops the single Keycloak node
   briefly to export Student 4's realm, then waits for it to restart.

       WRITES_PAUSED=yes bash backup.sh /approved/backup/mount week2-backup ai-examiner

3. Restore to a disposable Compose project on the approved test host. The
   same Compose image versions should be available. Ports 15432, 19000,
   19001 and 18080 must be free on loopback.

       bash restore-test.sh /approved/backup/mount/week2-UTC-ID /approved/encrypted/scratch

4. Compare SQL counts and S3 read-back SHA-256s. The script verifies expected
   roles in the exported realm, imports it into a new database and checks
   OIDC discovery, then checks roles in a fresh export of the restored realm.
   Pass `--inspect` as the third argument to pause for Student 4's test login
   before cleanup. Fill the restore record with IT. The disposable Compose
   project and volumes are removed on success. On failure the script prints
   the project name for inspection. Use that exact project name and scratch
   secrets configuration during IT-approved cleanup.

The exercise captures the application database, current object names and
bytes, and a Keycloak realm export. A mirror of current objects omits
object-version history, S3 IAM policies and S3 custom metadata. Recreate
bucket policies from the repository before serving real clients. Keycloak
realm export omits events and persisted sessions. Use IT's full recovery
procedure if those data are in scope. Keep the private restore scratch and
bundle under the retention rules agreed by IT.
