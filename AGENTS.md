# Pixie AI

## Project structure

```
main.py                  # Entry point — orchestrates everything
wakeword/
  __init__.py
  detector.py            # Mic capture + wake word detection loop (openWakeWord)
  model/
    Hey_Pixie.onnx       # "Hey Pixie" wake word model
    Hey_Pixie.tflite     # TFLite variant
audio/
  __init__.py
  recorder.py            # Record audio after wake word detected
  transcriber.py         # Whisper transcription (faster-whisper)
  player.py              # TTS playback (pyttsx3)
llm/
  __init__.py
  client.py              # Ollama API wrapper
  intent_router.py       # LLM-based intent classifier (rag/chat/command)
rag/
  __init__.py
  embedder.py            # Chunk docs → embed → store in ChromaDB
  retriever.py           # Query → ChromaDB search → context string
  documents/             # Put your text/markdown files here
```

## Python conventions

- Use `logging.getLogger(__name__)` everywhere — never `print()`
- Log format: `logging.basicConfig(level=logging.INFO, format="%(levelname)-7s %(name)s | %(message)s")`
- Type hints on all function signatures and return types
- Audio data is `numpy.ndarray` of `int16`, sample rate 16kHz mono
- Use pathlib or `os.path` for paths, never hardcoded strings
- Use brief single-line comments to explain non-obvious logic

## Dependencies

- Edit `requirements.in`, then run `pip-compile requirements.in`
- Virtual env at `.venv/` — activate before running anything

## Test commands

```bash
# Full pipeline (wake word → record → transcribe)
python main.py

# Wake word model only
python detect_from_microphone.py --model_path wakeword/model/Hey_Pixie.onnx --inference_framework onnx
python detect_from_microphone.py --model_path wakeword/model/Hey_Pixie.tflite
```

## Module conventions

- New audio processing? Add to `audio/` with `__init__.py`
- New LLM provider? Add to `llm/` following existing client pattern
- Wake word model files go in `wakeword/model/`
- RAG documents go in `rag/documents/` (text or markdown)
- Run `rag/embedder.py` manually or let `Retriever` auto-re-index on startup if files changed
