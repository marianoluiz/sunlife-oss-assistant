# Pixie AI

Voice assistant: **"Hey Pixie"** wake word → Whisper transcription → Ollama LLM (+ optional RAG from your documents) → spoken reply.

![Pixie AI demo](images/demo.png)

## Setup

1. **Requirements**: Python 3.12, and Ollama running with a model: `ollama pull llama3.2`
2. **Install**: `python install.py` — creates `.venv/`, installs dependencies, verifies the bundled models, and checks Ollama. Re-runs are cheap (done steps are skipped); `--force` reinstalls.
3. **Run**:

```bash
# Windows
.venv\Scripts\python main.py

# Linux / macOS
.venv/bin/python main.py
```

Say **"Hey Pixie"** to wake the assistant, **Ctrl+C** to quit. On Linux, `install.py` prompts for any missing system packages.

### Options

- `--debug` — verbose logging
- `--headless` — run without the terminal UI (plain logs, like a service)

See **[CONFIG.md](CONFIG.md)** for all configuration: model choice, response length, HuggingFace vs local models, wake word sensitivity, and more.

## Customize

### Documents (RAG)

Drop text or markdown files in `rag/documents/`. The index rebuilds automatically at startup when files change, so answers can draw on your own knowledge base.

### Prompt

The assistant's system prompts live at the top of `assistant/voice_assistant.py`:

- `SYSTEM_CHAT` — used for casual conversation (no documents involved)
- `SYSTEM_RAG` — used when answering from your documents

Edit either and re-run `main.py` — no rebuild needed.

## Models

The bundled models must be present for the app to start (`install.py` verifies them):

| Location | HuggingFace repo | Used for |
| --- | --- | --- |
| `models/faster-whisper-base/` | `Systran/faster-whisper-base` | Transcription |
| `models/all-MiniLM-L6-v2/` | `sentence-transformers/all-MiniLM-L6-v2` | RAG embeddings |
| `wakeword/model/Hey_Pixie.onnx` | bundled (openWakeWord) | Wake word |

### Restore or change models

```powershell
.venv\Scripts\python -c "from huggingface_hub import snapshot_download; snapshot_download(repo_id='<REPO>', local_dir='<FOLDER>')"
```

- `Systran/faster-whisper-base` → `models/faster-whisper-base/`
- `sentence-transformers/all-MiniLM-L6-v2` → `models/all-MiniLM-L6-v2/`

`local_dir` must match where the code loads from (re-running is safe). Different model? Change `<REPO>` (e.g. `Systran/faster-whisper-small`) and keep the folder matching.

No command line? Download from the model page and paste its files into the matching folder:

- [all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) → `models/all-MiniLM-L6-v2/`
- [faster-whisper-base](https://huggingface.co/Systran/faster-whisper-base) → `models/faster-whisper-base/`

## Development

- Dependencies: edit `requirements.in`, then `pip-compile requirements.in`
- Wake word test:

```bash
python detect_from_microphone.py --model_path wakeword/model/Hey_Pixie.onnx --inference_framework onnx
```
