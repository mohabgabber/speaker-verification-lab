from application.models import Sample
import torch
import numpy as np
from speechbrain.inference.speaker import EncoderClassifier
from speechbrain.inference.VAD import VAD
import torchaudio
from speechbrain.inference import SpeakerRecognition
from elevenlabs import ElevenLabs
import os
from elevenlabs.core import File
from django.core.files.base import ContentFile
import io


def clone_audio(sample: Sample):
    client = ElevenLabs(api_key=os.getenv("ELEVEN_API"))
    id = ""
    with open(sample.sample.path, "rb") as f:
        voice = client.voices.ivc.create(
            name=sample.name,
            files=[f],
            remove_background_noise=True
        )
        id = voice.dict()["voice_id"]
    file = client.text_to_speech.convert(
        voice_id=id,
        output_format="mp3_44100_128",
        text="يحيا قسم الصوتيات واللغويات القضائية",
        model_id="eleven_multilingual_v2",
    )
    filename = f"{sample.name}_cloned.mp3"
    sample.cloned_sample.save(filename, ContentFile(b"".join(file)))
    sample.save()


def initiate_identification(sample: Sample):
    human_sample = sample.sample.path
    cloned_sample = sample.cloned_sample.path
    model = SpeakerRecognition.from_hparams(
        source="speechbrain/spkrec-ecapa-voxceleb",
        savedir="pretrained_models/spkrec-ecapa"
    )
    print(f"Checking Against Sample: {sample.name}")
    score, prediction = model.verify_files(human_sample, cloned_sample)

    return sample, score


def validate_audio(file_path):
    info = torchaudio.info(file_path)
    if info.sample_rate != 16000:
        raise ValueError(
            f"Invalid sample rate: {info.sample_rate}Hz (must be 16000Hz)")
    if info.num_channels != 1:
        raise ValueError(
            f"Invalid channel count: {info.num_channels} (must be mono)")
    if info.num_frames < 16000:
        raise ValueError(
            f"Audio too short: {info.num_frames/16000:.2f}s (minimum 1s)")


def preprocess_audio(file_path):
    vad_model = VAD.from_hparams(
        source="speechbrain/vad-crdnn-libriparty",
        savedir="pretrained_models/vad-crdnn",
        run_opts={"device": "cuda" if torch.cuda.is_available() else "cpu"}
    )

    waveform, orig_sr = torchaudio.load(file_path)
    if orig_sr != 16000:
        resampler = torchaudio.transforms.Resample(orig_sr, 16000)
        waveform = resampler(waveform)

    boundaries = vad_model.get_speech_segments(
        audio_file=file_path,
    )

    processed_segments = []
    for seg in boundaries:
        start = int(seg["start"] * 16000)
        end = int(seg["end"] * 16000)
        processed_segments.append(waveform[:, start:end])

    if not processed_segments:
        raise ValueError("No speech segments found after VAD processing")

    processed_waveform = torch.cat(processed_segments, dim=1)

    chunk_size = 3 * 16000
    chunks = []
    for i in range(0, processed_waveform.size(1), chunk_size):
        chunk = processed_waveform[:, i:i+chunk_size]
        if chunk.size(1) < chunk_size:
            chunk = torch.nn.functional.pad(
                chunk, (0, chunk_size - chunk.size(1)))
        chunks.append(chunk)

    return chunks


def get_embeddings(file_path):
    classifier = EncoderClassifier.from_hparams(
        source="speechbrain/spkrec-ecapa-voxceleb",
        savedir="pretrained_models/spkrec-ecapa-voxceleb",
        run_opts={"device": "cuda" if torch.cuda.is_available() else "cpu"}
    )

    chunks = preprocess_audio(file_path)

    # Extract embeddings with chunk weighting
    embeddings = []
    for chunk in chunks:
        chunk = chunk.to(classifier.device)
        with torch.no_grad():
            emb = classifier.encode_waveform(chunk)
            emb = torch.nn.functional.normalize(emb, p=2, dim=1)
            embeddings.append(emb.cpu())

    if not embeddings:
        raise ValueError("No embeddings generated")

        # Weighted average by chunk duration
        # Weight by duration in seconds
    weights = torch.tensor([c.size(1)/16000 for c in chunks])
    weights /= weights.sum()
    final_emb = torch.sum(torch.stack(
        embeddings).squeeze() * weights[:, None], dim=0)

    return final_emb.numpy()


def verify_speakers(file1, file2, threshold=0.45):
    try:
        emb1 = get_embeddings(file1)
        emb2 = get_embeddings(file2)

        # Double normalization for cosine similarity
        emb1 = emb1 / np.linalg.norm(emb1)
        emb2 = emb2 / np.linalg.norm(emb2)
        similarity = np.dot(emb1, emb2)

        # Dynamic threshold adjustment
        effective_threshold = threshold
        if similarity > 0.7:  # Clear match
            effective_threshold = threshold * 0.9
        elif similarity < 0.3:  # Clear mismatch
            effective_threshold = threshold * 1.1

        return {
            "match": similarity > effective_threshold,
            "score": float(similarity),
            "threshold": float(effective_threshold),
            "error": None
        }

    except Exception as e:
        return {
            "match": False,
            "score": 0.0,
            "threshold": threshold,
            "error": str(e)
        }


def returnmsg(type=0, msg="") -> str:
    if type == 0:
        color = "success"
    elif type == 1:
        color = "warning"

    alert = f'''
            <div class="alert alert-{color}" role="alert">
                {msg}
            </div>
            '''
    return alert
