"""Generate 7 royalty-free notification WAV samples using only Python stdlib."""
from __future__ import annotations

import json
import math
import struct
import wave
from pathlib import Path

SAMPLE_RATE = 22050
TARGET_PEAK = 0.82
ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "twogphone_assets" / "static" / "sounds"


def _sine(freq: float, t: float) -> float:
    return math.sin(2.0 * math.pi * freq * t)


def _pulse(freq: float, t: float, duty: float = 0.5) -> float:
    phase = (freq * t) % 1.0
    return 1.0 if phase < duty else -1.0


def _env_exp(t: float, attack: float, decay: float) -> float:
    if t < 0:
        return 0.0
    if t < attack and attack > 0:
        return t / attack
    return math.exp(-(t - attack) * decay)


def _env_gate(t: float, dur: float, fade: float = 0.008) -> float:
    if t < 0 or t > dur:
        return 0.0
    if t < fade and fade > 0:
        return t / fade
    if t > dur - fade and fade > 0:
        return max(0.0, (dur - t) / fade)
    return 1.0


def _normalize(samples: list[float], peak_target: float = TARGET_PEAK) -> list[float]:
    mx = max((abs(s) for s in samples), default=0.0)
    if mx <= 1e-9:
        return samples
    gain = peak_target / mx
    return [max(-0.99, min(0.99, s * gain)) for s in samples]


def _write_wav(path: Path, samples: list[float]) -> dict:
    n = len(samples)
    pcm = struct.pack(f"<{n}h", *(int(max(-1.0, min(1.0, s)) * 32767) for s in samples))
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(pcm)
    return {
        "duration_s": round(n / SAMPLE_RATE, 3),
        "size_bytes": path.stat().st_size,
    }


def gen_dingdong() -> list[float]:
    dur = 0.65
    n = int(SAMPLE_RATE * dur)
    out = [0.0] * n
    for i in range(n):
        t = i / SAMPLE_RATE
        s1 = _sine(880.0, t) * _env_exp(t, 0.006, 7.5)
        s2 = 0.0
        if t >= 0.18:
            t2 = t - 0.18
            s2 = _sine(659.25, t2) * _env_exp(t2, 0.006, 6.0)
        out[i] = 0.65 * s1 + 0.85 * s2
    return _normalize(out)


def gen_pager() -> list[float]:
    dur = 0.72
    n = int(SAMPLE_RATE * dur)
    out = [0.0] * n
    beeps = [(0.0, 0.11), (0.19, 0.11), (0.38, 0.18)]
    for i in range(n):
        t = i / SAMPLE_RATE
        val = 0.0
        for start, length in beeps:
            if start <= t <= start + length:
                lt = t - start
                val += (_sine(2400.0, lt) + 0.2 * _sine(4800.0, lt)) * _env_gate(lt, length, 0.005)
        out[i] = val
    return _normalize(out)


def gen_coin() -> list[float]:
    dur = 0.42
    n = int(SAMPLE_RATE * dur)
    out = [0.0] * n
    for i in range(n):
        t = i / SAMPLE_RATE
        if t < 0.08:
            s = _pulse(987.77, t, 0.25) * _env_gate(t, 0.08, 0.004)
        else:
            t2 = t - 0.08
            s = _pulse(1318.51, t2, 0.25) * _env_exp(t2, 0.004, 8.5)
        out[i] = s
    return _normalize(out)


def gen_chime() -> list[float]:
    dur = 0.85
    n = int(SAMPLE_RATE * dur)
    out = [0.0] * n
    notes = [(0.0, 523.25), (0.09, 659.25), (0.18, 783.99)]
    for i in range(n):
        t = i / SAMPLE_RATE
        val = 0.0
        for start, freq in notes:
            if t >= start:
                lt = t - start
                val += (_sine(freq, lt) + 0.18 * _sine(freq * 2.0, lt)) * _env_exp(lt, 0.015, 4.8)
        out[i] = val
    return _normalize(out)


def gen_pop() -> list[float]:
    dur = 0.14
    n = int(SAMPLE_RATE * dur)
    out = [0.0] * n
    phase = 0.0
    for i in range(n):
        t = i / SAMPLE_RATE
        freq = 360.0 + (920.0 - 360.0) * (t / dur)
        phase += 2.0 * math.pi * freq / SAMPLE_RATE
        out[i] = math.sin(phase) * _env_exp(t, 0.004, 24.0)
    return _normalize(out)


def gen_alarm() -> list[float]:
    dur = 1.15
    n = int(SAMPLE_RATE * dur)
    out = [0.0] * n
    pulses = [(0.0, 0.24), (0.38, 0.24), (0.76, 0.28)]
    for i in range(n):
        t = i / SAMPLE_RATE
        val = 0.0
        for start, length in pulses:
            if start <= t <= start + length:
                lt = t - start
                f = 1380.0 if (int(lt / 0.06) % 2 == 0) else 1040.0
                val += (_sine(f, lt) + 0.25 * _sine(f * 2.0, lt)) * _env_gate(lt, length, 0.006)
        out[i] = val
    return _normalize(out)


def gen_tugitok() -> list[float]:
    """Three-note 'tu-gi-tok' rhythmic melody (E5 - G5 - C6)."""
    dur = 0.56
    n = int(SAMPLE_RATE * dur)
    out = [0.0] * n
    notes = [(0.00, 659.25, 0.09, 14.0), (0.12, 783.99, 0.09, 14.0), (0.24, 1046.50, 0.30, 7.0)]
    for i in range(n):
        t = i / SAMPLE_RATE
        val = 0.0
        for start, freq, length, decay in notes:
            if start <= t <= start + length + 0.06:
                lt = t - start
                val += (_sine(freq, lt) + 0.22 * _sine(freq * 2.0, lt)) * _env_exp(lt, 0.005, decay)
        out[i] = val
    return _normalize(out)


def gen_silent() -> list[float]:
    return [0.0] * int(SAMPLE_RATE * 0.10)


CATALOG = [
    ("tugitok", "투-지-톡 멜로디", "투-지-톡 리듬의 3음 시그니처 멜로디", gen_tugitok),
    ("dingdong", "2G 문자 띵동", "맑은 2음 기본 문자 알림", gen_dingdong),
    ("pager", "옛날 삐삐", "경쾌한 3단 삐삐삐 알림", gen_pager),
    ("coin", "8비트 코인", "레트로 게임 코인 효과음", gen_coin),
    ("chime", "부드러운 차임", "은은한 3화음 차임벨", gen_chime),
    ("pop", "짧은 팝", "가볍고 짧은 물방울 팝", gen_pop),
    ("alarm", "긴급 경보", "중요·긴급 메시지용 3회 경보", gen_alarm),
    ("silent", "무음", "소리 없이 배너만 표시", gen_silent),
]


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    items = []
    for sid, name, desc, fn in CATALOG:
        wav_path = OUT_DIR / f"{sid}.wav"
        meta = _write_wav(wav_path, fn())
        assert meta["duration_s"] <= 1.5, f"{sid} duration > 1.5s: {meta['duration_s']}"
        assert meta["size_bytes"] <= 100 * 1024, f"{sid} size > 100KB: {meta['size_bytes']}"
        items.append({
            "id": sid,
            "name": name,
            "desc": desc,
            "file": f"{sid}.wav",
            "duration_s": meta["duration_s"],
            "size_bytes": meta["size_bytes"],
        })
    (OUT_DIR / "index.json").write_text(
        json.dumps({"sounds": items}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Generated {len(items)} sounds in {OUT_DIR}")
    for it in items:
        print(f"  {it['id']}: {it['duration_s']}s, {it['size_bytes']} bytes")


if __name__ == "__main__":
    main()
