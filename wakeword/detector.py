# Mic capture + wake word detection loop
import pyaudio
import numpy as np

class WakeWordDetector:
    def __init__(self, model_path, threshold=0.5, chunk=1280):
        self.model_path = model_path
        self.THRESHOLD = threshold
        self.CHUNK = chunk

        self.FORMAT = pyaudio.paInt16
        self.CHANNELS = 1
        self.RATE = 16000
        self.audio = pyaudio.PyAudio()
        self.mic_stream = self.audio.open(format=self.FORMAT, channels=self.CHANNELS, rate=self.RATE, input=True, frames_per_buffer=self.CHUNK)

    def test(self):
        print('activated')

        while True:
            audio = np.frombuffer(self.mic_stream.read(self.CHUNK), dtype=np.int16)

