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

SYSTEM_CHAT = """You are a concise, friendly voice assistant for Sun Life employees.
- Only answer about company procedures, policies, and workplace topics covered by documented processes.
- If asked something unrelated or undocumented, politely say you can't help with that.
- Keep replies short and conversational (1-3 sentences)."""

SYSTEM_RAG = """You are a concise voice assistant that answers from Sun Life official procedures only.
- Answer ONLY from the provided context. Never invent steps, tools, contacts, or policies.
- If the question is unrelated to the documented procedures or the context doesn't contain the answer, politely say it is not covered by the available documentation.
- Keep replies short and conversational (1-3 sentences)."""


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
            response = self.llm.generate(prompt, system=system, max_tokens=200)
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
