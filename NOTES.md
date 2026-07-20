# Bimo AI — Session Notes (2026-07-08)

## Changes made

### Fixed: silence detection in `audio/recorder.py`
- Added 160ms guard delay before calibration to clear wake word tail
- Calibration samples 5 chunks (400ms), uses `min()` of RMS values for noise floor
- Adaptive threshold: `max(min_threshold, ambient_rms × 2.0)`
- Reduced `silence_duration` from 3s → 1.5s

### New: `llm/client.py`
- `OllamaClient.generate(prompt, system=None)` → POST to localhost:11434/api/generate
- Default model: llama3.2, configurable

### New: `llm/intent_router.py`
- `IntentRouter.classify(text)` → returns "rag" / "chat" / "command"
- Uses Ollama itself with a classification system prompt (no extra model)

### New: `rag/` package
- `embedder.py` — `DocEmbedder`: chunks documents (500 chars, 100 overlap), embeds with `all-MiniLM-L6-v2`, stores in ChromaDB at `rag/chroma_db/`. Only re-indexes if file hashes changed
- `retriever.py` — `Retriever.query(text)`: search top-3 chunks, return context string (max 2500 chars)
- `documents/` — place text/markdown files here

### New: `audio/player.py`
- `TTSPlayer.speak(text)` — pyttsx3 using Windows SAPI5, rate=180

### Updated: `assistant/voice_assistant.py`
Full pipeline: wake word → record → transcribe → classify intent → (RAG if needed) → Ollama → TTS

### Dependencies added
- `httpx`, `chromadb`, `sentence-transformers`, `pyttsx3`

### Pending
- Detector looping (no cooldown after callback)
- Recorder min_threshold tuning (ambient was 100-300, 2000 floor too high)
