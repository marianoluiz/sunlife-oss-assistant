# Pixie AI

Voice assistant: **"Hey Pixie"** wake word → Whisper transcription → Ollama LLM (+ optional RAG from your documents) → spoken reply.

![Pixie AI demo](images/demo.png)

## Setup

1. **Requirements**: Python 3.12, and Ollama running with a model: `ollama pull llama3.2`
2. **Install**: `python install.py` — creates `.venv/`, installs dependencies, downloads the model files below if missing, and checks Ollama. Re-runs are cheap (done steps are skipped); `--force` reinstalls.

   These model files are required for the app to run (step 2 downloads them automatically):

   | Folder | HuggingFace repo | Used for |
   | --- | --- | --- |
   | `models/faster-whisper-base/` | https://huggingface.co/Systran/faster-whisper-base | Speech → text |
   | `models/all-MiniLM-L6-v2/` | https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2 | RAG document search |
   | `wakeword/model/Hey_Pixie.onnx` | ships with the repo | Wake word |

3. **Run**:

   ```bash
   # Windows (PowerShell or Command Prompt)
   .venv\Scripts\python main.py

   # Windows (Git Bash — forward slashes)
   .venv/Scripts/python main.py

   # Linux / macOS
   .venv/bin/python main.py
   ```

Say **"Hey Pixie"** to wake the assistant, **Ctrl+C** to quit. On Linux, `install.py` prompts for any missing system packages. The run commands above use Windows paths — see [Linux / other OS](#linux--other-os).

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

## Linux / other OS

Models and config are cross-platform, but the rest is mostly untested on Linux — expect rough edges:

- **Run**: use `.venv/bin/python main.py` (`Scripts\` is Windows-only). `install.py` shows the right command at the end.
- **System packages**: Linux needs portaudio and espeak-ng dev packages; `install.py` tries to auto-detect and install them.
- **Windows-only deps**: `pywin32` / `pypiwin32` / `comtypes` are skipped automatically.
- **TTS**: falls back to the espeak voice — the Windows Zira voice (`audio/player.py:9`) is ignored.
- **Microphone**: uses the default input device; you may need to set `input_device_index` in `wakeword/detector.py` and `audio/recorder.py` if the wrong mic is picked.

## Development

- Dependencies: edit `requirements.in`, then `pip-compile requirements.in`
- Wake word test:

```bash
python detect_from_microphone.py --model_path wakeword/model/Hey_Pixie.onnx --inference_framework onnx
```
