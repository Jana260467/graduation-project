"""Memory on the machine running the benchmark (run it ON Spark 1 so this is the Spark's memory).

The DGX Spark has 128 GB of unified CPU/GPU memory. nvidia-smi may print "[N/A]" or "Not Supported" for
memory.used there, so we try it first and fall back to /proc/meminfo (MemTotal - MemAvailable), which sees
the unified pool. The method used is always recorded next to the number, so the report never mixes them.
"""
from __future__ import annotations

import shutil
import subprocess
import threading
from pathlib import Path

MEMINFO = Path("/proc/meminfo")


def _nvidia_smi() -> dict | None:
    if not shutil.which("nvidia-smi"):
        return None
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.used,memory.total", "--format=csv,noheader,nounits"],
                             capture_output=True, text=True, timeout=10, check=False).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return None
    if not out:
        return None
    name, used, total = [x.strip() for x in out.splitlines()[0].split(",")]
    try:
        return {"method": "nvidia-smi", "device": name, "used_mib": float(used), "total_mib": float(total)}
    except ValueError:  # "[N/A]" / "Not Supported" on unified memory
        return None


def _meminfo(path: Path = MEMINFO) -> dict | None:
    try:
        vals = {}
        for line in path.read_text().splitlines():
            k, v = line.split(":", 1)
            vals[k] = float(v.split()[0]) / 1024  # kB -> MiB
        return {"method": "proc-meminfo", "device": "system (unified)",
                "used_mib": round(vals["MemTotal"] - vals["MemAvailable"], 1), "total_mib": round(vals["MemTotal"], 1)}
    except (OSError, KeyError, ValueError):
        return None


def read_memory(method: str = "auto") -> dict:
    """One reading. method: auto | nvidia-smi | meminfo | none."""
    if method == "none":
        return {"method": "none"}
    reading = None
    if method in ("auto", "nvidia-smi"):
        reading = _nvidia_smi()
    if reading is None and method in ("auto", "meminfo"):
        reading = _meminfo()
    return reading or {"method": "unavailable", "note": f"no memory source for method={method} on this host"}


class MemorySampler:
    """Samples memory in a background thread during the run; reports baseline, peak and mean."""

    def __init__(self, method: str = "auto", interval_s: float = 0.5):
        self.method, self.interval_s = method, interval_s
        self.samples: list[float] = []
        self.info: dict = {}
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    def _loop(self):
        while not self._stop.is_set():
            r = read_memory(self.method)
            if "used_mib" in r:
                self.samples.append(r["used_mib"])
                self.info = {k: r[k] for k in ("method", "device", "total_mib")}
            else:
                self.info = r
            self._stop.wait(self.interval_s)

    def __enter__(self):
        self.baseline = read_memory(self.method)
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()
        return self

    def __exit__(self, *exc):
        self._stop.set()
        if self._thread:
            self._thread.join(timeout=5)
        return False

    def summary(self) -> dict:
        out = {**self.info, "samples": len(self.samples), "baseline_used_mib": self.baseline.get("used_mib")}
        if self.samples:
            out.update(peak_used_mib=max(self.samples), mean_used_mib=round(sum(self.samples) / len(self.samples), 1))
        return out


if __name__ == "__main__":
    print(read_memory())
