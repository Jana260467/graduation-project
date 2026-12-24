# Week 2 restore record

Status **local synthetic restore passed on 17 December 2026. On-site trial and IT sign-off pending**. Complete with the IT observer on Wednesday or
Thursday. Keep full logs and sensitive backups in the approved private location.

| Check | Pass condition | Evidence / result |
| --- | --- | --- |
| Backup identity | UTC time, bundle reference and IT target recorded | Pending |
| Source captured | Writes paused, Keycloak restarted after export | Pending |
| Bundle integrity | SHA-256 manifest verifies | Pending |
| PostgreSQL restore | Fresh project, fixture present, source and restored row counts match | Pending |
| S3 restore | One synthetic object per bucket, matching path and SHA-256 after read-back | Pending |
| Keycloak restore | Realm imports, three roles present, discovery returns 200, Student 4 spot-checks login and role | Pending |
| IT review | Observer, date, disposition and restricted evidence location recorded | Pending |
| Cleanup | Disposable project removed, sensitive scratch cleared per IT | Pending |

Record actual counts, object totals, elapsed time and any mismatches. Document an
empty dataset as limited coverage. Retain only sanitized summaries in Git.


## Local rehearsal evidence

The restore script completed with one matching PostgreSQL fixture row, two
matching S3 object SHA-256 checksums and successful Keycloak OIDC discovery.
A fresh export of the restored realm contained examinee, examiner and admin.
The script removed the disposable Compose project and volumes after verification.
