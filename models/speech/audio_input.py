"""Microphone input helpers for the recording tools (Student 2, Week 2 microphone fix).

Why this module exists (Week 1 carry-over, exit item 10 "three Arabic clips, first WER"):
the first real-microphone rehearsal failed in two ways.

1. Device refused 16 kHz. Windows WASAPI and WDM-KS inputs only open at the device's own rate (usually 48 kHz),
   so PortAudio raised "Invalid sample rate" (PaErrorCode -9997) and the session stopped.
   Fix: open the device at 16 kHz when it accepts it; otherwise capture at a rate it does accept and resample
   to 16 kHz with an anti-aliasing polyphase filter before anything is checked or saved. The saved file is still
   exactly what the protocol asks for: WAV, 16 kHz, mono, 16-bit PCM.
2. Built-in microphone too quiet (peak -25.3 dBFS against the protocol's -12 to -6 dBFS, WER 100%).
   Fix: the microphone check now says by how many dB the level is off and what to change (input volume,
   microphone boost, distance, headset). No digital gain is applied to recordings: the protocol forbids
   processing, and amplifying a quiet take amplifies its noise too.

Nothing here touches the network or stores audio; it only opens the input device.
"""
from __future__ import annotations

import math
import platform
from dataclasses import dataclass

TARGET_RATE = 16000
# Rates tried, in order, when the device refuses 16 kHz. Integer multiples of 16 kHz first (cheapest, exact).
FALLBACK_RATES = (48000, 32000, 96000, 44100, 22050)
# Protocol level window (docs/recording-protocol.md, "Level"): peaks between -12 and -6 dBFS.
TARGET_PEAK_LOW_DBFS = -12.0
TARGET_PEAK_HIGH_DBFS = -6.0
# The microphone check blocks below this peak (8 dB under the window). Takes between this and -12 dBFS are LOW.
BLOCK_BELOW_PEAK_DBFS = -20.0


# ---------------------------------------------------------------- resampling
def _kaiser_lowpass(num_taps: int, cutoff: float, beta: float = 8.6):
    """Windowed-sinc low-pass FIR. cutoff is a fraction of the (up-sampled) Nyquist frequency, 0 < cutoff <= 1."""
    import numpy as np

    n = np.arange(num_taps) - (num_taps - 1) / 2.0
    h = cutoff * np.sinc(cutoff * n) * np.kaiser(num_taps, beta)
    return h / np.sum(h)


def resample_to(samples, src_rate: int, dst_rate: int = TARGET_RATE):
    """Resample int16 (or float) mono audio from src_rate to dst_rate; returns int16.

    Uses scipy.signal.resample_poly when scipy is installed, otherwise an equivalent numpy polyphase filter
    (so the CI, which installs requirements.txt only, tests the same maths).
    """
    import numpy as np

    x = np.asarray(samples)
    if x.ndim > 1:
        x = x[:, 0]
    if src_rate == dst_rate:
        return x.astype(np.int16, copy=False) if x.dtype == np.int16 else _to_int16(x.astype(np.float64))
    if src_rate <= 0 or dst_rate <= 0:
        raise ValueError("sample rates must be positive")
    g = math.gcd(int(src_rate), int(dst_rate))
    up, down = int(dst_rate) // g, int(src_rate) // g
    xf = x.astype(np.float64)
    if x.dtype == np.int16:
        xf /= 32768.0
    try:
        from scipy.signal import resample_poly  # type: ignore

        y = resample_poly(xf, up, down)
    except ImportError:
        y = _resample_poly_numpy(xf, up, down)
    return _to_int16(y)


def _resample_poly_numpy(x, up: int, down: int, half_len: int = 10):
    """Polyphase rational resampler: up-sample by `up`, low-pass, down-sample by `down`, without building
    the up-sampled signal. Output length is ceil(len(x) * up / down), as scipy's resample_poly."""
    import numpy as np

    max_rate = max(up, down)
    num_taps = 2 * half_len * max_rate + 1
    h = _kaiser_lowpass(num_taps, 1.0 / max_rate) * up  # gain `up` restores the level lost to zero-stuffing
    delay = (num_taps - 1) // 2
    n_out = -(-len(x) * up // down)
    out = np.empty(n_out, dtype=np.float64)
    xp = np.concatenate([np.zeros(num_taps), x, np.zeros(num_taps)])  # padding so every index is valid
    chunk = 8192
    for start in range(0, n_out, chunk):
        m = np.arange(start, min(start + chunk, n_out))
        t = m * down + delay                       # position in the up-sampled signal
        # taps k with (t - k) divisible by up: k = phase + j*up
        phase = t % up
        j = np.arange(-(-num_taps // up))
        k = phase[:, None] + j[None, :] * up         # tap indices
        valid = k < num_taps
        src = (t[:, None] - k) // up                 # input sample index for each tap
        taps = np.where(valid, h[np.minimum(k, num_taps - 1)], 0.0)
        out[m] = np.sum(taps * xp[src + num_taps], axis=1)
    return out


def _to_int16(y):
    import numpy as np

    return np.clip(np.round(y * 32768.0), -32768, 32767).astype(np.int16)


# ---------------------------------------------------------------- devices
@dataclass
class CapturePlan:
    device: object            # index or name passed to sounddevice (None = system default)
    device_name: str
    host_api: str
    capture_rate: int         # rate the device is opened at
    resampled: bool           # True when capture_rate != 16 kHz

    def describe(self) -> str:
        how = "direct 16 kHz" if not self.resampled else f"captured at {self.capture_rate} Hz, resampled to 16 kHz"
        return f"{self.device_name} [{self.host_api}] - {how}"


def _rate_ok(sd, device, rate: int) -> bool:
    try:
        sd.check_input_settings(device=device, samplerate=rate, channels=1, dtype="int16")
        return True
    except Exception:  # PortAudioError / ValueError: the device refuses this combination
        return False


def plan_capture(sd, device=None) -> CapturePlan:
    """Choose how to open `device`: 16 kHz if it accepts it, else the first rate it accepts (default rate first).
    Raises RuntimeError naming the usable devices when the device accepts nothing."""
    info = sd.query_devices(device, "input") if device is not None else sd.query_devices(kind="input")
    name = str(info.get("name", device))
    host = _host_api_name(sd, info)
    if info.get("max_input_channels", 0) < 1:
        raise RuntimeError(f"'{name}' is not an input device. {usable_devices_hint(sd)}")
    if _rate_ok(sd, device, TARGET_RATE):
        return CapturePlan(device, name, host, TARGET_RATE, False)
    default_rate = int(round(float(info.get("default_samplerate") or 0)))
    candidates = [r for r in (default_rate, *FALLBACK_RATES) if r and r > TARGET_RATE]
    for rate in dict.fromkeys(candidates):  # keeps order, drops duplicates
        if _rate_ok(sd, device, rate):
            return CapturePlan(device, name, host, rate, True)
    raise RuntimeError(f"'{name}' [{host}] accepts none of 16000/{'/'.join(map(str, candidates))} Hz "
                       f"(mono, 16-bit). {usable_devices_hint(sd)}")


def _host_api_name(sd, info) -> str:
    try:
        return str(sd.query_hostapis(info["hostapi"])["name"])
    except Exception:
        return "?"


def input_devices(sd) -> list[dict]:
    """One row per input device: index, name, host API, default rate, whether 16 kHz opens directly,
    the capture rate the tool would use, and a recommendation flag."""
    rows = []
    for idx, info in enumerate(sd.query_devices()):
        if info.get("max_input_channels", 0) < 1:
            continue
        row = {"index": idx, "name": str(info["name"]), "host_api": _host_api_name(sd, info),
               "default_rate": int(round(float(info.get("default_samplerate") or 0)))}
        try:
            plan = plan_capture(sd, idx)
            row.update(direct_16k=not plan.resampled, capture_rate=plan.capture_rate, usable=True)
        except Exception:
            row.update(direct_16k=False, capture_rate=None, usable=False)
        rows.append(row)
    # Recommend a real, named microphone: not WDM-KS (exclusive, fragile on laptops), not a virtual entry
    # (Sound Mapper / Primary Sound Capture follow whatever Windows' default is), not a loopback or output.
    # WASAPI first: on the Week 1 laptop (Intel Smart Sound array) MME delivered about 20 dB less than WASAPI
    # for the same microphone and voice (peak -45.6 vs -26.1 dBFS on 21 Dec 2026).
    virtual = ("sound mapper", "primary sound capture", "stereo mix", "speaker", "what u hear", "loopback")
    pref = {"Windows WASAPI": 0, "MME": 1, "Windows DirectSound": 2, "ALSA": 0, "PulseAudio": 0, "Core Audio": 0}
    usable = [r for r in rows if r["usable"] and "WDM-KS" not in r["host_api"]
              and not any(v in r["name"].lower() for v in virtual)]
    if usable:
        best = min(usable, key=lambda r: (pref.get(r["host_api"], 3), r["index"]))
        best["recommended"] = True
    return rows


def format_device_table(rows: list[dict]) -> str:
    if not rows:
        return "No input devices found. Plug in the USB headset and run --list-devices again."
    lines = [f"{'idx':>3}  {'host API':<20} {'default':>7}  {'16 kHz':<8} {'tool uses':<14} name",
             "-" * 78]
    for r in rows:
        mark = "  <- recommended" if r.get("recommended") else ""
        uses = ("16000 Hz" if r["direct_16k"] else f"{r['capture_rate']} -> 16k") if r["usable"] else "NOT USABLE"
        lines.append(f"{r['index']:>3}  {r['host_api'][:20]:<20} {r['default_rate']:>7}  "
                     f"{'yes' if r['direct_16k'] else 'no':<8} {uses:<14} {r['name']}{mark}")
    lines.append("Pick the USB headset microphone. WDM-KS entries are not recommended on laptops.")
    return "\n".join(lines)


def usable_devices_hint(sd) -> str:
    try:
        ok = [f"{r['index']} ({r['name']}, {r['host_api']})" for r in input_devices(sd) if r["usable"]]
    except Exception:
        ok = []
    return ("Usable input devices: " + "; ".join(ok) + ". Choose one with --device N.") if ok else \
        "No usable input device was found: plug in the USB headset and run --list-devices."


# ---------------------------------------------------------------- level verdict
def level_verdict(stats: dict, max_clip_warn: float = 0.001,
                  block_below_dbfs: float = BLOCK_BELOW_PEAK_DBFS) -> tuple[str, list[str]]:
    """Verdict for a microphone check plus concrete advice. Verdicts: OK, LOW (a little below the protocol
    window, usable), TOO QUIET (peak under block_below_dbfs: blocks the session by default), TOO LOUD, NO SIGNAL.
    The Week 1 rehearsal clip (peak -25.3 dBFS, WER 100%) is TOO QUIET under the default."""
    peak, clip, silence = stats["peak_dbfs"], stats["clipping_pct"] / 100, stats["silence_pct"]
    advice: list[str] = []
    if peak <= -90:
        return "NO SIGNAL", ["No sound reached the tool: check the device number, that the microphone is not "
                             "muted (hardware switch or Windows privacy setting 'Let apps access your microphone')."]
    if clip > max_clip_warn or peak > TARGET_PEAK_HIGH_DBFS + 5.5:
        return "TOO LOUD", [f"Lower the input volume by about {peak - TARGET_PEAK_HIGH_DBFS:.0f} dB or move the "
                            "microphone a little further from the mouth."]
    gap = TARGET_PEAK_LOW_DBFS - peak
    if gap > 0:
        advice.append(f"Peak {peak} dBFS is {gap:.0f} dB below the protocol window "
                      f"({TARGET_PEAK_LOW_DBFS:.0f} to {TARGET_PEAK_HIGH_DBFS:.0f} dBFS).")
        if platform.system() == "Windows":
            advice.append("Windows: Settings > System > Sound > Input > your microphone > Input volume 100. "
                          "Then Control Panel > Sound > Recording > the microphone > Properties > Levels > "
                          "Microphone Boost +10 or +20 dB if offered.")
        else:
            advice.append("Raise the capture level in the system mixer (e.g. alsamixer / pavucontrol).")
        advice.append("Keep the microphone 10-15 cm from the mouth, to the side. A built-in laptop microphone "
                      "is usually too far away: use the USB headset (protocol: headset for all speakers).")
    if silence > 90:
        advice.append(f"{silence}% of the check was silence: the speaker should read during the whole check.")
    if peak < block_below_dbfs or silence > 90:
        return "TOO QUIET", advice
    if gap > 0:
        return "LOW", advice
    return "OK", advice
