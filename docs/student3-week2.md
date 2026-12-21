# AI Examiner | Student 3 Week 2 handoff

**Ritaj Mohamed Â· Team 2 lead Â· Integration and deployment**

**Project Week 2 Â· 10â€“14 January 2027**

See the [Student 3 technical report](reports/student3-week2-technical-report.pdf)
for the local synthetic Docker, storage and restore results. The links below
cover installation and on-site acceptance checks.

| Deliverable | Location |
| --- | --- |
| x86 readiness, Compose, private buckets and role policies | [Base services](../platform/infra/base-services/README.md) |
| Spark 1 service, model handoff and recovery demo | [Model serving](../platform/serving/week2.md) |
| Backup, isolated restore and IT evidence | [Backup and restore](../platform/infra/backup/README.md) |
| Team 2 status for the Thursday review | [Status note](status-notes/team2-week2.md) |
| Monday contract review input | [Model endpoints](contracts/model-endpoints-week2.md) |

Use the base-service instructions first. Student 4 brings the Keycloak realm and
monitoring, Student 1 owns the benchmark and confirms exact model revisions,
and IT confirms private network access and storage locations. Update the
acceptance records once the corresponding live checks have run.
