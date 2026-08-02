import logging
from openwakeword.model import Model

from audio.recorder import AudioRecorder
from audio.transcriber import WhisperTranscriber
from audio.player import TTSPlayer
from llm.client import OllamaClient
from llm.intent_router import IntentRouter
from rag.retriever import Retriever
from ui.state import AssistantState
from wakeword.detector import WakeWordDetector

logger = logging.getLogger(__name__)

SYSTEM_CHAT = "You are a helpful voice assistant. Keep responses concise and conversational."
SYSTEM_RAG = """You are a helpful voice assistant. Answer the user's question based on the provided context.
If the context doesn't contain the answer, say so honestly. Keep responses concise."""


class VoiceAssistant:
    def __init__(self, state: AssistantState | None = None) -> None:
        self.state = state or AssistantState()
        self.model = Model(
            wakeword_models=["wakeword/model/Hey_Pixie.onnx"],
            inference_framework='onnx',
        )
        self.detector = WakeWordDetector(
            self.model, model_name="Hey_Pixie", threshold=0.5,
            callback=self._on_wake_word,
        )
        self.recorder = AudioRecorder()
        self.transcriber = WhisperTranscriber()
        self.llm = OllamaClient()
        self.intent_router = IntentRouter(self.llm)
        self.retriever = Retriever()
        self.tts = TTSPlayer()

    def _on_wake_word(self) -> None:
        self.detector.pause()

        try:
            self.state.set_status("recording")
            logger.info("Recording...")
            audio, rate = self.recorder.record_until_silence()

            self.state.set_status("transcribing")
            logger.info("Transcribing...")
            text = self.transcriber.transcribe(audio, rate)
            logger.info("You said: %s", text)

            if not text:
                return

            self.state.add_entry("user", text)
            self.state.set_status("thinking")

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

            self.state.add_entry("assistant", response)
            self.state.set_status("speaking")
            self.tts.speak(response)
        except Exception:
            logger.exception("Error during wake word handling")
        finally:
            self.state.set_status("listening")
            self.detector.resume()

    def run(self) -> None:
        try:
            self.detector.detect()
        except Exception:
            logger.exception("Detector loop ended unexpectedly")
        finally:
            self.close()

    def close(self) -> None:
        self.detector.close()
        self.recorder.close()
        self.tts.close()
