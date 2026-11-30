# DGX Spark setup checklist × 2 (Student 3)

**Fast path:** `sudo ./platform/infra/spark_setup.sh spark-1` (and `spark-2`) does the base steps and writes `docs/spark-reports/<name>.md`.

Done when `nvidia-smi` shows the GPU on **both** Sparks (exit item 8). Fill one column per machine as you go;
paste command output into the "Evidence" lines. Never write passwords or tokens here.

| | Spark 1 (serving) | Spark 2 (speech / eval) |
|---|---|---|
| Hostname | spark-1 | spark-2 |
| Serial / asset tag | ____ | ____ |
| Fixed IP address (from IT) | ____ | ____ |
| Admin user | ____ | ____ |
| DGX OS version (`cat /etc/dgx-release`) | ____ | ____ |
| Driver / CUDA (`nvidia-smi`) | ____ | ____ |
| Docker version | ____ | ____ |
| Fast disk for `/data/models` (`df -h /data`) | ____ | ____ |
| Date set up / by | ____ | ____ |

## The six base steps (do on each Spark)

### 1. First boot and user
- [ ] Power on, complete the first-boot wizard, create the admin user, set hostname `spark-1` / `spark-2`.
```bash
hostnamectl; whoami
```

### 2. Updates
- [ ] `sudo apt update && sudo apt full-upgrade -y && sudo reboot`

### 3. Fixed address
- [ ] Use the address IT reserved (DHCP reservation preferred). Check from another machine: `ping spark-1`, `ssh user@ADDRESS`.
```bash
ip -4 addr show | grep inet
```

### 4. Docker without sudo
- [ ] `sudo usermod -aG docker $USER` → log out and in.
```bash
docker run --rm hello-world
docker run --rm --gpus all nvcr.io/nvidia/cuda:12.6.0-base-ubuntu24.04 nvidia-smi   # GPU inside a container (use a current tag)
```

### 5. Hugging Face CLI with a read token
- [ ] `pip install -U "huggingface_hub[cli]"` then `huggingface-cli login` with a **read-only** token
  (token stays on the machine; never in Git or chat).
```bash
huggingface-cli whoami
```

### 6. /data/models on the fast disk
- [ ] Create on the internal NVMe: `sudo mkdir -p /data/models && sudo chown $USER /data/models`
- [ ] `export HF_HOME=/data/models` in `~/.bashrc`
- [ ] Download the default model on Spark 1: `huggingface-cli download Qwen/Qwen3-32B`
```bash
df -h /data; du -sh /data/models/*
```

### Final check
- [ ] `nvidia-smi` shows the GPU (paste output):
```
(Spark 1 output)
```
```
(Spark 2 output)
```

## After the base steps
- Spark 1: `platform/serving/start_vllm.sh`, then `smoke_test.sh` **from another machine**, then `bench.py` → serving numbers.
- Spark 2: `pip install -r requirements.txt -r requirements-speech.txt`, give Student 2 an account by Wednesday morning.
