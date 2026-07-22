import logging
from pathlib import Path
import numpy as np
from faster_whisper import WhisperModel

logger = logging.getLogger(__name__)

# Local model path — no HuggingFace download on startup
_MODEL_DIR = Path(__file__).resolve().parent.parent / "models" / "faster-whisper-base"

class WhisperTranscriber:
    def __init__(self, model_size: str = str(_MODEL_DIR), device: str = "cpu", compute_type: str = "default"):
        logger.info("Loading faster-whisper model from %s", model_size)
        self.model = WhisperModel(model_size, device=device, compute_type=compute_type)
        logger.info("Model loaded")

    def transcribe(self, audio_bytes, samplerate=16000) -> str:
        # convert raw PCM bytes to float32 array normalized to [-1.0, 1.0]
        audio_np = np.frombuffer(audio_bytes, dtype=np.int16).astype(np.float32) / 32768.0

        segments, _ = self.model.transcribe(audio_np, beam_size=5)   # info is discarded (no segment timestamps needed)

        text = " ".join(seg.text for seg in segments)                # merge all segment texts
        logger.debug("Transcribed: %s", text)
        return text.strip()
