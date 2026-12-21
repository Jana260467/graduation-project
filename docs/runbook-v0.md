# Runbook v0 — AI Examiner platform (Week 2)

Owner: Student 4 (Team 2). Sources: Student 3's `platform/infra/base-services/README.md`,
`platform/serving/week2.md`, `platform/infra/backup/README.md`; Student 4's `platform/monitoring/`.
Test of this runbook (exit criterion): **a teammate restarts vLLM by following section 4 alone.**
Addresses, accounts and secret locations come from IT and are kept in the private ops notes, not here.

| Machine | Runs | Who may log in |
|---|---|---|
| x86 server | Postgres 16, MinIO, Keycloak (Docker Compose project `ai-examiner-week2`), health checks | Team 2 named accounts (IT) |
| Spark 1 | vLLM as systemd unit `vllm` (one interviewer model at a time) | Student 3, IT |
| Spark 2 | Speech recognition (faster-whisper large-v3) from Week 3 | Student 2, Student 3 |

## 1. Start
```bash
# x86 server
cd platform/infra/base-services && docker compose -p ai-examiner-week2 up -d --wait
# Spark 1
sudo systemctl start vllm
# monitoring (x86 server)
sudo systemctl enable --now ai-examiner-health.timer
```

## 2. Stop
```bash
docker compose -p ai-examiner-week2 stop        # keeps the volumes; never "down -v"
sudo systemctl stop vllm
```

## 3. Check
```bash
docker compose -p ai-examiner-week2 ps                       # three services "healthy"
curl -fsS http://SPARK1:8000/health && echo vLLM up
python3 platform/serving/check-model.py http://SPARK1:8000 /private/path/benchmark-key ALIAS
cat /var/lib/ai-examiner-health/status.json                  # or open the health page index.html
```
The health timer checks every minute and sends **one** alert to the INT channel after two failed checks in a row,
and one "recovered" message when the service is back.

## 4. Restart vLLM (the test a teammate must pass)
1. `sudo systemctl restart vllm`
2. Wait until `curl -fsS http://SPARK1:8000/health` returns 200 (model load takes time; note how long).
3. `python3 platform/serving/check-model.py ...` must print the expected alias.
4. If it does not come back: `journalctl -u vllm -n 100`, then call Student 3.

systemd restarts vLLM by itself 10 s after a crash (`Restart=always`). Demo (Wednesday):
`sudo systemctl kill --kill-whom=all --signal=SIGKILL vllm`, then record the new PID time and the first HTTP 200 time.

## 5. Model swap (benchmark days)
1. Student 1 names the next slot in `eval/benchmark/models-week2.json` / `platform/serving/model-slots.csv`.
2. Edit `/etc/ai-examiner/vllm.env`: `MODEL_ID`, `MODEL_REVISION` (40-character commit), `SERVED_MODEL`.
3. `sudo systemctl restart vllm`, then section 4 steps 2–3; write the revision and vLLM version in the slot log.
4. Tell Student 1 the alias is ready. One model at a time.

## 6. Backup
```bash
WRITES_PAUSED=yes bash platform/infra/backup/backup.sh /approved/backup/mount week2-backup ai-examiner
```
Pause uploads first. Keycloak is stopped briefly for the realm export and restarted by the script.

## 7. Restore (test)
```bash
bash platform/infra/backup/restore-test.sh /approved/backup/mount/week2-UTC-ID /approved/encrypted/scratch
```
Restores into a disposable project on loopback ports, compares row counts and object SHA-256s, checks the realm
roles; fill `platform/infra/backup/restore-record.md` with the IT observer.

## 8. Who to contact
| Problem | First | Then |
|---|---|---|
| x86 services, backup | Student 3 (Team 2 lead) | IT on-call (hours in `docs/it-agreement.md`) |
| vLLM / Spark 1 | Student 3 | IT |
| Keycloak accounts, monitoring, alerts | Student 4 | Student 3 |
| Recordings, speech storage | Student 2 | Student 4 (speech role keys) |
| Benchmark, models | Student 1 | Student 3 |
| Anything personal data | DPO | TL |
| Escalation | Tech lead | Sponsor |
