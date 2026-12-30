"""
Alineacion palabra por palabra al milisegundo usando Faster-Whisper local (RTX 4070 CUDA).
Genera subtítulos estilo karaoke (.ass) clavados exactamente a la voz real (cero desfase).
"""
import subprocess
from pathlib import Path


def load_wav_16k_float32(audio_path: str | Path):
    """Decodifica cualquier audio a numpy float32 mono 16 kHz via ffmpeg (evita incompatibilidad de PyAV)."""
    import numpy as np
    proc = subprocess.run(
        ["ffmpeg", "-i", str(audio_path), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
        check=True, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
    )
    return np.frombuffer(proc.stdout, dtype=np.float32).copy()


def transcribe_words(wav_path: str | Path, model_size: str = "small", language: str = "es") -> list[dict]:
    """Devuelve lista de {'word': str, 'start': float, 'end': float} con precision de milisegundos."""
    from faster_whisper import WhisperModel

    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    audio_16k = load_wav_16k_float32(wav_path)
    segments, _ = model.transcribe(audio_16k, language=language, word_timestamps=True, vad_filter=True)
    words = []
    for seg in segments:
        if not seg.words:
            continue
        for w in seg.words:
            txt = w.word.strip()
            if txt:
                words.append({"word": txt, "start": round(w.start, 3), "end": round(w.end, 3)})
    return words
