import logging

import pyttsx3

logger = logging.getLogger(__name__)


class TTSPlayer:
    def __init__(self, rate: int = 180) -> None:
        self.engine = pyttsx3.init()
        self.engine.setProperty("rate", rate)
        self.engine.setProperty("voice", r"HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Speech\Voices\Tokens\TTS_MS_EN-US_ZIRA_11.0")
        logger.debug("TTS initialized (rate=%d)", rate)

    def speak(self, text: str) -> None:
        logger.info("Speaking: %s", text)
        self.engine.stop()  # Clear stuck engine state before speaking
        self.engine.setProperty("voice", r"HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Speech\Voices\Tokens\TTS_MS_EN-US_ZIRA_11.0")
        self.engine.say(text)
        self.engine.runAndWait()

    def close(self) -> None:
        self.engine.stop()
