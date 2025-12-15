import os
import numpy as np
import parselmouth
import librosa


def extract_acoustic_features(wav_path: str):
    if not os.path.isfile(wav_path):
        raise FileNotFoundError(f"File not found: {wav_path}")
    sound = parselmouth.Sound(wav_path)
    pitch = sound.to_pitch_ac(
        time_step=0.01,
        pitch_floor=75,
        pitch_ceiling=500
    )
    freqs = pitch.selected_array['frequency']
    non_zero = freqs[freqs > 0]
    mean_f0 = float(np.mean(non_zero)) if non_zero.size else 0.0
    point_process = parselmouth.praat.call(
        sound, "To PointProcess (periodic, cc)", 75, 500
    )
    jitter_local = parselmouth.praat.call(
        point_process, "Get jitter (local)", 0, 0, 0.0001, 0.02, 1.3
    )
    shimmer_local = parselmouth.praat.call(
        [point_process, sound],
        "Get shimmer (local)", 0, 0, 0.0001, 0.02, 1.3, 1.6
    )
    duration_sec = librosa.get_duration(path=wav_path)
    return {
        "Fundamental Frequency (Hz)": mean_f0,
        "Jitter": jitter_local,
        "Shimmer": shimmer_local,
        "Duration (Sec)": duration_sec,
    }


def init_acoustic(wav_file) -> str:
    feats = extract_acoustic_features(wav_file)
    analysis_text: str = ""
    for k, v in feats.items():
        analysis_text += f"<h4>{k}: {v}</h4><br>"
    return analysis_text
