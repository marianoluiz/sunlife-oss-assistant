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

## RAG documents

Put text/markdown files in `rag/documents/`. The index rebuilds automatically on startup when files change.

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
