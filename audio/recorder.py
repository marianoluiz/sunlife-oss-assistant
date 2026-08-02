import logging
import pyaudio
import numpy as np

logger = logging.getLogger(__name__)

class AudioRecorder:
    def __init__(self, rate=16000, channels=1, chunk=1280):
        self.RATE = rate                # 16000 samples per second
        self.CHANNELS = channels
        self.CHUNK = chunk              # 1280 samples per read
        self.FORMAT = pyaudio.paInt16
        self.audio = pyaudio.PyAudio()  

        # 1280 / 16000 = 0.08 seconds
        # 0.08 × 1000 = 80 ms

    def record_until_silence(
        self,
        silence_multiplier=2.0,
        silence_duration=1.5,
        max_duration=15.0,
        min_threshold=500,
    ):
        stream = self.audio.open(
            format=self.FORMAT, channels=self.CHANNELS, rate=self.RATE,
            input=True, frames_per_buffer=self.CHUNK,
        )

        # guard delay — 2 chunks (~160ms) to let wake word tail clear
        for _ in range(2):
            stream.read(self.CHUNK)

        logger.debug("Calibrating ambient noise...")

        # sample ambient noise for ~400ms (5 chunks at 80ms each)
        ambient_rms_values = []
        for _ in range(5):
            data = stream.read(self.CHUNK)
            audio_array = np.frombuffer(data, dtype=np.int16)
            rms = np.sqrt(np.mean(audio_array.astype(np.float32) ** 2))
            ambient_rms_values.append(rms)

        ambient_rms = float(np.median(ambient_rms_values))  # median = robust to outlier-quiet/loud chunks
        silence_threshold = max(min_threshold, ambient_rms * silence_multiplier)
        logger.debug("Ambient RMS=%.1f, silence_threshold=%.1f", ambient_rms, silence_threshold)

        logger.debug("Recording started...")

        frames = []                                    # raw audio chunks
        silent_chunks = 0                              # counter for trailing silence
        silence_chunks_needed = int(silence_duration * self.RATE / self.CHUNK)  # ~125 chunks for 10.0s (with old defaults)
        max_chunks = int(max_duration * self.RATE / self.CHUNK)                 # max chunks before forced stop
        started = False                                # true once first sound heard

        for _ in range(max_chunks):
            data = stream.read(self.CHUNK)
            frames.append(data)
            audio_array = np.frombuffer(data, dtype=np.int16)

            # compute RMS to measure loudness. converts int16 to float32 (cause we gonna do some math)
            # square, then get avg, then sqrt. we square to remove negative so we can detect movement
            # and not just negate the positive
            rms = np.sqrt(np.mean(audio_array.astype(np.float32) ** 2))

            # threshold checker
            # logger.debug(rms)

            if rms > silence_threshold:
                silent_chunks = 0
                started = True
            elif started:
                silent_chunks += 1
                if silent_chunks >= silence_chunks_needed:
                    break

        stream.stop_stream()
        stream.close()

        audio_bytes = b"".join(frames)                                    # flatten chunk list into single byte buffer
        duration = len(frames) * self.CHUNK / self.RATE                   # actual recording time in seconds
        logger.debug("Recording finished (%d bytes, %.1fs)", len(audio_bytes), duration)
        return audio_bytes, self.RATE                                     # (raw PCM, sample rate)

    def close(self):
        # Idempotent so a stop() from another thread + run()'s finally can both call it
        if self.audio:
            try:
                self.audio.terminate()
            except Exception:
                pass
            self.audio = None
