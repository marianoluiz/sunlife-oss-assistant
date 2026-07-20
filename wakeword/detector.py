# Mic capture + wake word detection loop
import logging
import pyaudio
import numpy as np

logger = logging.getLogger(__name__)

class WakeWordDetector:
    def __init__(self, model, model_name="Hey_Pixie", chunk=1280, threshold=0.5, callback=None):
        # audio config
        self.RATE = 16000                   # 16 kHz sample rate
        self.CHANNELS = 1                   # Mono audio
        self.FORMAT = pyaudio.paInt16       # 16-bit signed int samples
        self.CHUNK = chunk                  # samples per read

        # openWakeWord model
        self.oww_model = model
        self.model_name = model_name
        self.threshold = threshold          # confidence
        self.callback = callback

        self.audio = pyaudio.PyAudio()
        self.mic_stream = self.audio.open(
            rate=self.RATE, channels=self.CHANNELS,
            format=self.FORMAT, frames_per_buffer=self.CHUNK, input=True,
        )

    def pause(self) -> None:
        if self.mic_stream:
            self.mic_stream.stop_stream()
            self.mic_stream.close()
            self.mic_stream = None
            logger.debug("Detection paused")

    def resume(self) -> None:
        if self.mic_stream is None:
            self.mic_stream = self.audio.open(
                rate=self.RATE, channels=self.CHANNELS,
                format=self.FORMAT, frames_per_buffer=self.CHUNK, input=True,
            )
            logger.debug("Detection resumed")

    def detect(self):
        logger.info("Listening for '%s' (threshold=%.2f)", self.model_name, self.threshold)

        while True:
            # Get audio
            audio = np.frombuffer(self.mic_stream.read(self.CHUNK), dtype=np.int16)     # raw bytes to array

            # Feed to openWakeWord model
            prediction = self.oww_model.predict(audio)
            score = prediction[self.model_name]

            # note: score is np.float32
            if score > self.threshold:
                logger.info("Wake word detected! (score: %.3f)", score)
                self.oww_model.reset()  # Clear internal state to prevent re-trigger
                if self.callback:
                    self.callback()

    def close(self) -> None:
        if self.mic_stream:
            self.mic_stream.stop_stream()
            self.mic_stream.close()
        if self.audio:
            self.audio.terminate()
