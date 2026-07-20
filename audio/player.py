import logging

import pyttsx3

logger = logging.getLogger(__name__)


class TTSPlayer:
    def __init__(self, rate: int = 180) -> None:
        self.engine = pyttsx3.init()
        self.engine.setProperty("rate", rate)
        logger.debug("TTS initialized (rate=%d)", rate)

    def speak(self, text: str) -> None:
        logger.info("Speaking: %s", text[:120])
        self.engine.say(text)
        self.engine.runAndWait()

    def close(self) -> None:
        self.engine.stop()
