# Team 2 status | Week 2

Prepared by Ritaj Mohamed (Student 3), for the team lead to circulate before
Thursday 14 January 2027, 14:00. Update with sanitized evidence after on-site
checks and before circulation.

| Exit item | Readiness at handoff | Live evidence to attach | Owner / dependency |
| --- | --- | --- | --- |
| 7. Postgres, MinIO, Keycloak running | Local synthetic rehearsal passed service health, PostgreSQL restart persistence, speech upload/read-back and denial checks | Three healthy services, Spark reachability, reboot persistence, Student 2 upload/read-back, denied test role | Student 3 with IT and Students 2/4 |
| 8. vLLM monitored service | systemd and launcher prepared. Local mock verified model probe and access log tags. | Enabled service, three model probes, restart and recovery times, Student 4 two-failure alert | Student 3 with Students 1/4 |
| 9. Backup target and tested restore | Local synthetic restore passed for one PostgreSQL row, two S3 objects and the Keycloak realm. On-site sign-off pending. | IT target and witness, matching row counts and object SHA-256s, realm check | Student 3 with IT and Student 4 |
| 10. Remote-access policy v0 | IT / Student 4 dependency | Filed policy and approved network paths | IT and Student 4 |

**Week 1 carry-overs 8 and 9a.** Await hardware and IT authorization. Show
both Sparks reachable and a successful Spark 1 vLLM request live on Sunday.
Let Student 1 use their mock path if the hardware slips, and escalate the date
to the tech lead.

**Joint work.** Attend the requirements workshop as Team 2 lead. Review
Model endpoints with the tech lead and Student 1 on Monday. Send Student 4
the validated endpoints, restart flow and backup commands for Runbook v0.
Sign Requirements v1 on Thursday after the workshop decisions are recorded
and the final draft is agreed. Sign-off and on-site deployment remain pending.
