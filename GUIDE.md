# Pixie AI — User Guide

## What it does

Always-listening voice assistant: **"Hey Pixie"** wake word → records your speech → transcribes it (Whisper) → routes to an Ollama LLM (optionally answering from your RAG documents) → replies aloud via TTS.

## Requirements

- Python 3.12 (developed on 3.12.7)
- Ollama running with a model pulled:
  ```bash
  ollama pull llama3.2
  ```
- Linux: `install.py` will prompt for any missing system audio packages.

## Install (one-time)

```bash
python install.py
```

Sets up `.venv/`, installs dependencies, verifies the bundled models, and checks Ollama. Already-done steps are skipped on re-runs. `python install.py --force` reinstalls everything.

## Run

```bash
# Windows (Command Prompt / PowerShell)
.venv\Scripts\python main.py

# Windows (Git Bash / Unix shells)
.venv/Scripts/python main.py

# Linux / macOS (terminal)
.venv/bin/python main.py
```

Say **"Hey Pixie"** to wake the assistant. Press **Ctrl+C** to quit.

## The terminal UI

By default, `main.py` opens a live terminal dashboard with an ASCII face:

- `( ◕ ‿ ◕ )` — **LISTENING**: waiting for the wake word
- `( ◕ _ ◕ ) ...` — **RECORDING / TRANSCRIBING**: you're being heard
- `( ◔ _ ◔ ) ··` — **THINKING**: the LLM is answering
- `( ◕ ‿ ◕ ) ♪` — **SPEAKING**: reply is being read aloud (mouth flaps)

A **Conversation** panel below the face scrolls the chat (You / Pixie), and in debug mode a **Log** panel shows the internal log lines.

## Logging: prod vs dev

- **Default (prod):** INFO/DEBUG chatter is hidden — only warnings and errors show. The UI's face and chat panel are your information surface instead.
- **`--debug`:** verbose logging restored (including `wakeword`/`audio` DEBUG), routed into the UI's Log panel.

```bash
.venv\Scripts\python main.py --debug
```

## Headless mode

Run without the terminal UI (plain log output, like a service):

```bash
.venv\Scripts\python main.py --headless
```

In headless mode INFO logs are printed so you can still see activity. Add `--headless --debug` for full verbosity.

## RAG documents

Put text/markdown files in `rag/documents/`. The vector index rebuilds automatically at startup when files change — no commands needed.

## Troubleshooting

- **"Ollama is not reachable"** — start the Ollama app, then `ollama pull llama3.2`.
- **No sound / no wake word** — check your default input and output devices.
- **Linux, "portaudio / espeak" errors** — rerun `python install.py`; it offers the right install command for your distro.
- **Mic never stops recording** — the room may be loud; the silence threshold scales with ambient noise.
