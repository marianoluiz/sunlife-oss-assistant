import logging
import platform

import pyttsx3

logger = logging.getLogger(__name__)

# Zira is a Windows-only SAPI5 voice; Linux uses pyttsx3's espeak default
_WINDOWS_VOICE = r"HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Speech\Voices\Tokens\TTS_MS_EN-US_ZIRA_11.0"


class TTSPlayer:
    def __init__(self, rate: int = 180) -> None:
        self.rate = rate
        logger.debug("TTS ready (rate=%d)", rate)

    def speak(self, text: str) -> None:
        logger.info("Speaking: %s", text)
        # Reinitialize engine each time — pyttsx3 SAPI5 gets stuck after the first runAndWait()
        engine = pyttsx3.init()
        engine.setProperty("rate", self.rate)
        if platform.system() == "Windows":
            engine.setProperty("voice", _WINDOWS_VOICE)
        engine.say(text)
        engine.runAndWait()
        engine.stop()

    def close(self) -> None:
        pass
