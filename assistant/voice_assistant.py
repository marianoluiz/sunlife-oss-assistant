import logging
from openwakeword.model import Model

from audio.recorder import AudioRecorder
from audio.transcriber import WhisperTranscriber
from audio.player import TTSPlayer
from llm.client import OllamaClient
from llm.intent_router import IntentRouter
from rag.retriever import Retriever
from wakeword.detector import WakeWordDetector

logger = logging.getLogger(__name__)

SYSTEM_CHAT = "You are a helpful voice assistant. Keep responses concise and conversational."
SYSTEM_RAG = """You are a helpful voice assistant. Answer the user's question based on the provided context.
If the context doesn't contain the answer, say so honestly. Keep responses concise."""


class VoiceAssistant:
    def __init__(self) -> None:
        self.model = Model(
            wakeword_models=["wakeword/model/Hey_Pixie.onnx"],
            inference_framework='onnx',
        )
        self.detector = WakeWordDetector(
            self.model, model_name="Hey_Pixie", threshold=0.5,
            callback=self._on_wake_word,
        )
        self.recorder = AudioRecorder()
        self.transcriber = WhisperTranscriber(model_size="base")
        self.llm = OllamaClient()
        self.intent_router = IntentRouter(self.llm)
        self.retriever = Retriever()
        self.tts = TTSPlayer()

    def _on_wake_word(self) -> None:
        self.detector.pause()

        try:
            logger.info("Recording...")
            audio, rate = self.recorder.record_until_silence()

            logger.info("Transcribing...")
            text = self.transcriber.transcribe(audio, rate)
            logger.info("You said: %s", text)

            if not text:
                return

            intent = self.intent_router.classify(text)
            logger.info("Intent: %s", intent)

            if intent == "rag":
                context = self.retriever.query(text)
                if context:
                    prompt = f"Context:\n{context}\n\nQuestion: {text}"
                    system = SYSTEM_RAG
                else:
                    prompt = text
                    system = SYSTEM_CHAT
            else:
                prompt = text
                system = SYSTEM_CHAT

            logger.info("Thinking...")
            response = self.llm.generate(prompt, system=system)
            logger.info("Response: %s", response)

            self.tts.speak(response)
        except Exception:
            logger.exception("Error during wake word handling")
        finally:
            self.detector.resume()

    def run(self) -> None:
        try:
            self.detector.detect()
        except KeyboardInterrupt:
            logger.info("Shutting down...")
        finally:
            self.close()

    def close(self) -> None:
        self.detector.close()
        self.recorder.close()
        self.tts.close()
