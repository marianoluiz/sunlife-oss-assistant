Virtual env
- python -m venv .venv
- source .venv/Scripts/activate

Install pip-tools
- pip install pip-tools

Compile .in to .txt
- pip-compile requirements.in

# One-time download of all pre-trained models (or only select models)
openwakeword.utils.download_models()

# test model script
python detect_from_microphone.py --model_path wakeword/model/Hey_Pixie.onnx --inference_framework onnx
python detect_from_microphone.py --model_path wakeword/model/Hey_Pixie.tflite


# Planned structure

ai/
├── main.py                  # Entry point — orchestrates everything
├── wakeword/
│   ├── __init__.py
│   ├── detector.py          # Mic capture + wake word detection loop
│   └── model/
│       └── Hey_Pixie.onnx   # Your model
├── llm/
│   ├── __init__.py
│   └── client.py            # Ollama API wrapper (send message, get response)
├── audio/
│   ├── __init__.py
│   ├── recorder.py          # Record audio after wake word detected
│   └── player.py            # Play TTS response
└── requirements.txt


# llm
ollama pull llama3.2
ollama run llama3.2