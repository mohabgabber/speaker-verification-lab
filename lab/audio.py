from functools import lru_cache
from io import BytesIO
import math
import wave

import numpy as np

MODEL = "Log-mel acoustic profile v1"
RATE = 16000
MAX_SECONDS = 20
MAX_BYTES = 4 * 1024 * 1024
FRAME_RATE = 100
FRAME = 400
FFT = 512
BANDS = 24


def decode(raw):
    if not raw or len(raw) > MAX_BYTES:
        raise ValueError("Choose a PCM WAV file of 4 MiB or less.")
    try:
        with wave.open(BytesIO(raw), "rb") as stream:
            rate, channels, samples = stream.getframerate(), stream.getnchannels(), stream.getnframes()
            if stream.getsampwidth() != 2 or channels not in (1, 2) or not 8000 <= rate <= 48000:
                raise ValueError("Use 16-bit PCM WAV, mono or stereo, between 8 and 48 kHz.")
            if not 0 < samples <= MAX_SECONDS * rate:
                raise ValueError("Recordings must be between 0 and 20 seconds long.")
            pcm = stream.readframes(samples)
    except (wave.Error, EOFError, OverflowError) as exc:
        raise ValueError("This file could not be read as an uncompressed WAV recording.") from exc
    if len(pcm) != samples * channels * 2:
        raise ValueError("The WAV recording is truncated.")
    frames = np.frombuffer(pcm, dtype="<i2").reshape(-1, channels) / 32768.0
    mono = frames.mean(axis=1)
    rms = float(np.sqrt(np.mean(mono ** 2)))
    level = 20 * math.log10(max(rms, 1e-7))
    clipping = float(np.mean(np.abs(frames) >= 0.99))
    duration = samples / rate
    warnings = []
    if duration < 1:
        warnings.append("Recording is shorter than one second.")
    if level < -45:
        warnings.append("Recording level is too low for comparison.")
    if clipping >= 0.01:
        warnings.append("Recording is heavily clipped.")
    waveform = [round(float(np.max(np.abs(points))), 3) for points in np.array_split(mono, 96) if points.size]
    meta = {
        "duration": round(duration, 2), "sample_rate": rate, "channels": channels,
        "rms_dbfs": round(level, 1), "clipping": round(clipping, 4),
        "warnings": warnings, "waveform": waveform,
    }
    if rate != RATE:
        mono = np.interp(np.arange(int(duration * RATE)) * rate / RATE, np.arange(mono.size), mono)
    return mono, meta


@lru_cache(maxsize=1)
def mel_filters():
    # Triangles are spaced on the mel scale and evaluated on linear FFT bins.
    mel = lambda hz: 2595 * np.log10(1 + hz / 700)
    bounds = 700 * (10 ** (np.linspace(mel(70), mel(7600), BANDS + 2) / 2595) - 1)
    bins = np.fft.rfftfreq(FFT, d=1 / RATE)
    low, center, high = bounds[:-2, None], bounds[1:-1, None], bounds[2:, None]
    return np.maximum(0, np.minimum((bins - low) / (center - low), (high - bins) / (high - center)))


def profile(audio):
    hop = RATE // FRAME_RATE
    frames = np.lib.stride_tricks.sliding_window_view(audio, FRAME)[::hop]
    energy = np.sqrt(np.mean(frames ** 2, axis=1))
    # Ignore low-energy frames and normalize spectral magnitude per frame.
    active = frames[energy >= max(0.002, np.max(energy) * 0.1)]
    power = np.abs(np.fft.rfft(active * np.hanning(FRAME), n=FFT, axis=1)) ** 2
    envelope = np.log1p(2000 * (power @ mel_filters().T) / (power.sum(axis=1, keepdims=True) + 1e-12))
    vector = np.concatenate((envelope.mean(axis=0), envelope.std(axis=0)))
    return vector / max(float(np.linalg.norm(vector)), 1e-12)


def compare(left, right):
    signal_a, meta_a = decode(left)
    signal_b, meta_b = decode(right)
    payload = {"schema": 1, "model": MODEL, "a": meta_a, "b": meta_b, "similarity": None}
    if not meta_a["warnings"] and not meta_b["warnings"]:
        payload["similarity"] = round(float(np.clip(profile(signal_a) @ profile(signal_b), -1, 1)), 4)
    return payload


@lru_cache(maxsize=2)
def demo_wave(clip):
    """Generate short, deterministic acoustic examples without using recorded voices."""
    t = np.arange(3 * RATE) / RATE
    base = 125 if clip == "a" else 140
    samples = sum(
        np.sin(2 * np.pi * (base * n * t + 0.12 * np.sin(2 * np.pi * t))) / n
        for n in (1, 2, 3, 5, 7)
    )
    envelope = np.sin(np.pi * t / 3) ** 2 * (0.4 + 0.5 * np.sin(2 * np.pi * 2.5 * t) ** 2)
    changes = 0.5 + 0.5 * np.sin(2 * np.pi * t / 1.2) ** 2
    pcm = (samples * envelope * changes * 6500).astype("<i2")
    output = BytesIO()
    with wave.open(output, "wb") as stream:
        stream.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        stream.writeframes(pcm.tobytes())
    return output.getvalue()
