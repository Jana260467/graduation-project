# Spark 1 model serving

The systemd unit uses an IT-approved host vLLM environment. See the
[Week 1 serving instructions](README.md) for the existing Docker smoke path.

## Install and test

1. Confirm Spark 1 private address, GPU access, service user and local storage
   with IT. Provision an ARM64/CUDA-compatible vLLM build in the designated
   environment. Verify its exact version and CLI flags with `vllm serve --help`.
2. Use Student 1’s [Week 2 benchmark schedule](../../eval/benchmark/models-week2.json).
   The three planned slots are listed in the CSV. Record the exact model
   revisions and any gated licence approval. Stage each candidate in the same
   cache used by the service user, then enable offline serving as in the
   example. The team plan calls out Gemma licence acceptance and Jais
   compatibility. Agree any substitution with Student 1. Keep the blind scoring
   labels and key in Student 1’s private workflow.
3. Install the launcher to `/opt/ai-examiner/serve-vllm.sh` and the unit into
   `/etc/systemd/system/vllm.service`. Set `/etc/ai-examiner/vllm.env` from the
   example and create the service account. Store the API key in the root-only
   file `/etc/ai-examiner/vllm-api-key` (mode 0600). The unit passes it via
   systemd credentials. Give the service user GPU device and cache access.
   Restrict the service port to named benchmark and monitoring clients through
   IT's private network rules. Distribute the client key by approved channel.
4. Run `sudo systemctl daemon-reload` and `sudo systemctl enable --now vllm`.
   Check `systemctl is-enabled vllm` and `journalctl -u vllm`. The wrapper
   attaches served name, model revision and vLLM version to access log lines.
5. From Student 1's machine run:

       python3 check-model.py http://SPARK1_LAN_IP:8000 /private/path/benchmark-key ALIAS

   Confirm a streamed synthetic AI201 response before Student 1 starts the
   30-prompt run. Save the probe result in the slot log. For each swap edit the
   slot settings, run `sudo systemctl restart vllm`, repeat the probe, and let
   Student 1 know when the next alias is ready. Keep one runtime serving one
   model at a time. Coordinate settings, warm-up and output caps with Student 1.

## Recovery demonstration

On Wednesday use a maintenance window with a warmed model and synthetic
traffic. Hand the health endpoint to Student 4 for polling every minute and
the alert after two consecutive failed checks.

1. Save UTC start, MainPID, health and model result.
2. Simulate a crash using local admin access on Spark 1:

       sudo systemctl kill --kill-whom=all --signal=SIGKILL vllm

3. Record first new MainPID time and first HTTP 200 time separately, followed
   by the model probe and a streamed response. Capture the systemd restart
   evidence and redact host/account details before sharing. Compare health
   recovery with the guide's one-minute demo target and report actual times.
   If the limit is missed, record model load time as an open issue.
4. On reboot confirm the unit enabled state and re-run the same model check.
   Keep this evidence with the Team 2 status note.

If Spark memory is unavailable through `nvidia-smi`, record the Spark tool
and exact measurement definition agreed by Student 1. Keep the memory cell
pending until comparable measurements exist for all candidates.
