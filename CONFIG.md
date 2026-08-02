# Pixie AI — Configuration Guide

Everything you can tune lives in a handful of files. This guide lists each setting, its current default, and how to change it. After any edit, just restart `main.py` — no reinstall needed.

## Quick reference

| Setting | Default | Location |
| --- | --- | --- |
| Ollama model | `llama3.2` | `llm/client.py:7` |
| Ollama server URL | `http://localhost:11434` | `llm/client.py:6` |
| Request timeout | 60 s | `llm/client.py:8` |
| Reply length cap | 200 tokens | `assistant/voice_assistant.py:79` |
| Intent classification cap | 16 tokens | `llm/intent_router.py:25` |
| Chat system prompt | — | `assistant/voice_assistant.py:15` |
| RAG system prompt | — | `assistant/voice_assistant.py:20` |
| Intent classifier prompt | — | `llm/intent_router.py:9` |
| Whisper model | local `models/faster-whisper-base/` | `audio/transcriber.py:9` |
| Embedding model | local `models/all-MiniLM-L6-v2/` | `rag/embedder.py:20` |
| Wake word model | `wakeword/model/Hey_Pixie.onnx` | `assistant/voice_assistant.py:30` |
| Wake word sensitivity | `0.5` | `assistant/voice_assistant.py:34` |
| RAG chunks per query | 5 | `rag/retriever.py:12` |
| RAG context limit | 4000 chars | `rag/retriever.py:13` |
| Doc chunk size / overlap | 500 / 100 chars | `rag/embedder.py:13-14` |
| Silence detection | `2.0×` ambient, 1.5 s, max 15 s | `audio/recorder.py:18-24` |

## Response length (max tokens)

The assistant reply is capped at **200 tokens** via Ollama's `num_predict`.

```python
# assistant/voice_assistant.py:79
response = self.llm.generate(prompt, system=system, max_tokens=200)
```

Lower it (e.g. `120`) for very short answers, raise it for longer ones. The intent classifier uses its own small cap at `llm/intent_router.py:25` so a single-word answer doesn't waste time.

## Changing the LLM model

The model is set in `llm/client.py:7`:

```python
DEFAULT_MODEL = "llama3.2"  # Default LLM model to use
```

1. Pull the new model first: `ollama pull <model>` (e.g. `ollama pull llama3.1:8b`).
2. Change `DEFAULT_MODEL` to the model name.
3. Restart `main.py`.

Other `OllamaClient` settings in the same file: `OLLAMA_BASE_URL` (point at a remote or self-hosted Ollama) and `TIMEOUT` (seconds to wait for a reply).

## Using the HuggingFace version of a model instead of the local one

By default models load from local folders so nothing downloads at startup. To switch to the HuggingFace-downloaded version, pass the model size/name instead of the local path.

### Whisper (transcription)

`audio/transcriber.py:12` — give it a size name instead of the local folder:

```python
self.transcriber = WhisperTranscriber(model_size="base")  # downloads faster-whisper "base" from HuggingFace
```

Useful values: `"base"`, `"small"`, `"medium"`, `"large-v3"`. Heavier = slower but more accurate. You can also tune `device` (`"cpu"` / `"cuda"`) and `compute_type` (`"default"` / `"int8"` for speed):

```python
WhisperTranscriber(model_size="small", compute_type="int8")
```

### Embedding model (RAG)

`rag/embedder.py:20` — use the repo id instead of the local path:

```python
EMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"  # downloads from HuggingFace
```

The `Retriever` imports `EMBED_MODEL` from `embedder.py`, so changing it there covers both. After switching, delete `rag/chroma_db/` so the index rebuilds with the new model.

### Re-download a bundled model (or grab a bigger one)

`install.py` downloads the two bundled models automatically during setup. Deleted a folder or want a different size? Download it manually:

```powershell
.venv\Scripts\python -c "from huggingface_hub import snapshot_download; snapshot_download(repo_id='<REPO>', local_dir='<FOLDER>')"
```

Example — a larger Whisper model:

```powershell
.venv\Scripts\python -c "from huggingface_hub import snapshot_download; snapshot_download(repo_id='Systran/faster-whisper-small', local_dir='models/faster-whisper-small')"
```

The folder must match where the code loads from (see the Whisper / Embedding sections above), then update the path in code if you used a new folder. Re-running a download is safe. No command line? Open the model page on HuggingFace and save its files into the matching folder.

## Wake word

- **Model path** — `assistant/voice_assistant.py:30`. Swap in a different `Hey_Pixie*.onnx` (or your own wake word model).
- **Sensitivity** — `assistant/voice_assistant.py:34`, `threshold=0.5`. Lower = reacts to softer utterances (more false triggers); raise it (e.g. `0.8`) if it wakes too often.

## Recording behavior

All in `audio/recorder.py:18-24`:

| Argument | Default | Meaning |
| --- | --- | --- |
| `silence_multiplier` | `2.0` | Silence = ambient noise × this |
| `silence_duration` | `1.5` | Seconds of silence before stopping |
| `max_duration` | `15.0` | Hard cap per recording (s) |
| `min_threshold` | `500` | Never drop below this threshold |

Loud room? Raise `silence_multiplier`. Long statements? Raise `max_duration` and `silence_duration`.

## RAG tuning

- **Chunks per query** — `rag/retriever.py:12`, `TOP_K = 5`. More chunks = fuller context, slower answers.
- **Context size** — `rag/retriever.py:13`, `MAX_CONTEXT_CHARS = 4000`. Keep under your model's context window.
- **Doc chunking** — `rag/embedder.py:13-14`: `CHUNK_SIZE = 500`, `CHUNK_OVERLAP = 100`. Smaller chunks are more precise; larger ones keep more surrounding text.

## Prompts

- **Chat behavior** — `SYSTEM_CHAT`, `assistant/voice_assistant.py:15`.
- **Document answering** — `SYSTEM_RAG`, `assistant/voice_assistant.py:20`.
- **Intent classification** — `SYSTEM_PROMPT`, `llm/intent_router.py:9` (defines `rag` / `chat` / `command`).

Edit any prompt and restart — no rebuild needed.
