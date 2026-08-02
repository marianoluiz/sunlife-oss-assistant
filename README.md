# Pixie AI

Voice assistant: "Hey Pixie" wake word → Whisper transcription → Ollama LLM (+ optional RAG) → TTS reply.

## Requirements

- **Python 3.12** (developed on 3.12.7)
- **Ollama** installed and running with a model pulled:
  ```bash
  ollama pull llama3.2
  ```

## Install (one-time)

```bash
python install.py
```

This creates `.venv/`, installs dependencies, verifies bundled models, and checks that Ollama is reachable.

Re-running after a `git pull` is cheap — already-done steps are skipped. Use `python install.py --force` to reinstall dependencies.

## Run

**Windows** (Command Prompt / PowerShell):

```bat
.venv\Scripts\python main.py
```

**Windows** (Git Bash / other Unix shells — forward slashes):

```bash
.venv/Scripts/python main.py
```

**Linux / macOS** (terminal):

```bash
.venv/bin/python main.py
```

Say **"Hey Pixie"** to wake the assistant. On Linux, `install.py` will prompt for any missing system packages automatically.

Use `--debug` for verbose logging, `--headless` to run without the terminal UI. See **[GUIDE.md](GUIDE.md)** for the full user guide (UI, logging, troubleshooting).

## RAG documents

Put text/markdown files in `rag/documents/`. The index rebuilds automatically on startup when files change.

## Models

The assistant bundles the models below (they must be present for the app to start — `install.py` verifies them):

| Location | HuggingFace repo | Used by |
| --- | --- | --- |
| `models/faster-whisper-base/` | `Systran/faster-whisper-base` | Speech transcription — `audio/transcriber.py:9` |
| `models/all-MiniLM-L6-v2/` | `sentence-transformers/all-MiniLM-L6-v2` | RAG embeddings — `rag/embedder.py:20` |
| `wakeword/model/Hey_Pixie.onnx` | bundled (openWakeWord) | Wake word detection |

### Download from HuggingFace

```powershell
.venv\Scripts\python -c "from huggingface_hub import snapshot_download; snapshot_download(repo_id='<REPO>', local_dir='<FOLDER>')"
```

Used for the two bundled models: `Systran/faster-whisper-base` → `models/faster-whisper-base` and `sentence-transformers/all-MiniLM-L6-v2` → `models/all-MiniLM-L6-v2`. `local_dir` must match the path the code loads (`transcriber.py:9` / `embedder.py:20`); re-running is safe.

Different model? Change `<REPO>` (e.g. `Systran/faster-whisper-small`) and keep `<FOLDER>` matching — or download to a new folder and update the path in code.

### Manual download (no commands)

No command line? Download from the model page and paste its files into the matching folder:

- [all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) → `models/all-MiniLM-L6-v2/`
- [faster-whisper-base](https://huggingface.co/Systran/faster-whisper-base) → `models/faster-whisper-base/`

## Development

Edit `requirements.in`, then recompile:

```bash
pip install pip-tools
pip-compile requirements.in
```

Wake word test script:

```bash
python detect_from_microphone.py --model_path wakeword/model/Hey_Pixie.onnx --inference_framework onnx
python detect_from_microphone.py --model_path wakeword/model/Hey_Pixie.tflite
```
