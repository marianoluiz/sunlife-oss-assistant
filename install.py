import argparse
import json
import logging
import platform
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VENV_DIR = ROOT / ".venv"
REQUIREMENTS = ROOT / "requirements.txt"
MARKER = VENV_DIR / ".pixie-install.json"

# Windows-only packages pulled in via pyttsx3 — must not install on Linux
WIN_ONLY_PACKAGES = ("pywin32", "pypiwin32", "comtypes")

DEFAULT_MODEL = "llama3.2"

# Bundled model folders → HuggingFace repo, downloaded automatically when missing
BUNDLED_MODELS = {
    "models/faster-whisper-base": "Systran/faster-whisper-base",
    "models/all-MiniLM-L6-v2": "sentence-transformers/all-MiniLM-L6-v2",
}
WAKE_WORD_FILE = ROOT / "wakeword" / "model" / "Hey_Pixie.onnx"

# openwakeword ships no models — the melspectrogram/embedding feature models must be
# downloaded into the package dir inside the venv before any wake word model can load.
OPENWAKEWORD_MODELS_DIR = Path("resources") / "models"  # relative to the openwakeword package

logger = logging.getLogger(__name__)

_SYSTEM_DEPS = {
    "apt": "sudo apt-get install -y portaudio19-dev espeak-ng python3-dev",
    "dnf": "sudo dnf install -y portaudio-devel espeak-ng python3-devel",
    "pacman": "sudo pacman -S --noconfirm portaudio espeak-ng",
    "zypper": "sudo zypper install -y portaudio-devel espeak-ng python3-devel",
}


def venv_python() -> Path:
    # Windows venvs put the interpreter under Scripts/, everything else under bin/
    if sys.platform == "win32":
        return VENV_DIR / "Scripts" / "python.exe"
    return VENV_DIR / "bin" / "python"


def run(cmd: list[str], **kwargs) -> subprocess.CompletedProcess:
    logger.info("$ %s", " ".join(cmd))
    return subprocess.run(cmd, check=True, **kwargs)


def check_python_version() -> None:
    # Developed on 3.12.7 — warn on others, but don't block (pip/runtime errors surface naturally)
    if sys.version_info.major != 3 or sys.version_info.minor != 12:
        logger.warning(
            "Developed on Python 3.12.7; you have %s. Things may break — install 3.12 from "
            "https://www.python.org/downloads/ if you hit errors.",
            platform.python_version(),
        )
    else:
        logger.info("Python %s detected", platform.python_version())


def create_venv() -> None:
    if VENV_DIR.exists():
        logger.info("Virtual env already exists — skipping venv creation")
        return
    logger.info("Creating virtual env at .venv/")
    run([sys.executable, "-m", "venv", str(VENV_DIR)])
    logger.info("Upgrading pip")
    run([str(venv_python()), "-m", "pip", "install", "--upgrade", "pip"])


def _detect_pkg_manager() -> str | None:
    # Return which package manager to use, or None if undetectable
    for manager in _SYSTEM_DEPS:
        if shutil.which(manager):
            return manager
    return None


def _pkg_installed(name: str) -> bool:
    # pkg-config knows the dev headers for both espeak-ng and portaudio
    pkg_config = shutil.which("pkg-config")
    if not pkg_config:
        return False
    return subprocess.run(
        [pkg_config, "--exists", name], capture_output=True
    ).returncode == 0


def ensure_linux_system_deps() -> None:
    if platform.system() == "Windows":
        return

    missing = [name for name in ("portaudio-2.0", "espeak-ng") if not _pkg_installed(name)]
    # espeak-ng binary may exist even without pkg-config data
    if "espeak-ng" in missing and not (shutil.which("espeak-ng") or shutil.which("espeak")):
        missing = [name for name in missing if name != "espeak-ng"]

    if not missing:
        logger.info("System audio deps (portaudio, espeak-ng) present")
        return

    manager = _detect_pkg_manager()
    if not manager:
        logger.warning(
            "Could not detect package manager. Install portaudio dev headers and espeak-ng manually, "
            "e.g. `sudo apt-get install -y portaudio19-dev espeak-ng python3-dev`."
        )
        return

    cmd = _SYSTEM_DEPS[manager]
    logger.warning("Missing system deps: %s", ", ".join(missing))
    logger.info("Recommended install: %s", cmd)
    if not _confirm("Run this command now (requires sudo)?"):
        logger.warning("Skipping — if pip install fails, rerun install.py after installing them.")
        return

    try:
        run(cmd.split())
    except subprocess.CalledProcessError:
        logger.error("System dep install failed — install them manually and rerun install.py")
        sys.exit(1)


def _filter_requirements() -> Path:
    # On Linux strip Windows-only pins that have no manylinux wheels
    if platform.system() == "Windows":
        return REQUIREMENTS

    lines = REQUIREMENTS.read_text(encoding="utf-8").splitlines()
    kept = [line for line in lines if not any(line.startswith(f"{pkg}=") for pkg in WIN_ONLY_PACKAGES)]
    filtered = VENV_DIR / "requirements.linux.txt"
    filtered.write_text("\n".join(kept) + "\n", encoding="utf-8")
    return filtered


def install_requirements(force: bool) -> None:
    if MARKER.exists() and not force:
        marker = json.loads(MARKER.read_text())
        if marker.get("os") == platform.system():
            logger.info("Dependencies already installed — skipping (use --force to reinstall)")
            return

    logger.info("Installing Python dependencies (this downloads ~2GB of wheels, be patient)")
    run([str(venv_python()), "-m", "pip", "install", "-r", str(_filter_requirements())])

    MARKER.write_text(
        json.dumps({"os": platform.system(), "python": platform.python_version()}, indent=2),
        encoding="utf-8",
    )


def verify_models() -> list[str]:
    # Return the bundled model folders that are missing; the wake word model ships with the repo
    if not WAKE_WORD_FILE.exists():
        logger.error("Missing wake word model: %s", WAKE_WORD_FILE)
    return [folder for folder in BUNDLED_MODELS if not (ROOT / folder).exists()]


def download_models() -> None:
    missing = verify_models()
    if not missing:
        logger.info("Bundled models verified")
        return

    logger.info("Downloading bundled models from HuggingFace (one-time, ~250 MB)...")
    script = (
        "import sys\n"
        "from huggingface_hub import snapshot_download\n"
        "models = %r\n"
        "for folder, repo in models.items():\n"
        "    print('  ' + folder + ' <- ' + repo)\n"
        "    snapshot_download(repo_id=repo, local_dir=folder)\n"
        % BUNDLED_MODELS
    )
    try:
        run([str(venv_python()), "-c", script], cwd=str(ROOT))
    except subprocess.CalledProcessError:
        logger.error("Model download failed — check your internet connection and rerun install.py")
        sys.exit(1)

    if verify_models():
        logger.error("Model download incomplete — rerun install.py")
        sys.exit(1)
    logger.info("Bundled models verified")


def download_openwakeword_feature_models() -> None:
    # Locate the openwakeword package dir inside the venv
    script = (
        "import openwakeword, pathlib, sys\n"
        "pkg_dir = pathlib.Path(openwakeword.__file__).resolve().parent\n"
        "print(pkg_dir / %r)\n" % str(OPENWAKEWORD_MODELS_DIR)
    )
    try:
        result = subprocess.run(
            [str(venv_python()), "-c", script], capture_output=True, text=True, check=True
        )
    except subprocess.CalledProcessError:
        logger.error("Could not locate the openwakeword package — is it installed? Rerun install.py.")
        sys.exit(1)

    target_dir = Path(result.stdout.strip().splitlines()[-1])
    target_dir.mkdir(parents=True, exist_ok=True)

    # openwakeword.utils.download_models() would also pull every pretrained wake word
    # model + VAD. We only need the two feature models (onnx + tflite variants).
    script = (
        "import os\n"
        "import openwakeword\n"
        "from openwakeword.utils import download_file\n"
        "target = %r\n"
        "for model in openwakeword.FEATURE_MODELS.values():\n"
        "    for url in (model['download_url'], model['download_url'].replace('.tflite', '.onnx')):\n"
        "        dest = target + '/' + url.split('/')[-1]\n"
        "        if os.path.exists(dest):\n"
        "            print('SKIP ' + dest)\n"
        "        else:\n"
        "            print('GET  ' + url)\n"
        "            download_file(url, target)\n"
        % str(target_dir)
    )
    try:
        run([str(venv_python()), "-c", script], cwd=str(ROOT))
    except subprocess.CalledProcessError:
        logger.error("openwakeword model download failed — check your internet connection and rerun install.py")
        sys.exit(1)

    expected = []
    for model in ("melspectrogram", "embedding_model"):
        for ext in (".tflite", ".onnx"):
            expected.append(target_dir / f"{model}{ext}")
    missing = [str(p) for p in expected if not p.exists()]
    if missing:
        logger.error("openwakeword model download incomplete: missing %s — rerun install.py", ", ".join(missing))
        sys.exit(1)
    logger.info("openwakeword feature models verified")


def check_ollama() -> None:
    # Run the check from inside the venv so httpx is guaranteed available
    script = (
        "import json, sys; "
        "from httpx import get; "
        "try:\n"
        "    r = get('http://localhost:11434/api/tags', timeout=3); r.raise_for_status(); "
        "    names = [m.get('name', '') for m in r.json().get('models', [])]\n"
        "except Exception as e:\n"
        "    print('UNREACHABLE'); sys.exit(2)\n"
        "ok = any(n == '%s' or n.startswith('%s:') for n in names)\n"
        "print('OK' if ok else 'MISSING')\n"
        "if names: print('models: ' + ', '.join(names))\n"
        % (DEFAULT_MODEL, DEFAULT_MODEL)
    )
    try:
        result = subprocess.run(
            [str(venv_python()), "-c", script], capture_output=True, text=True
        )
    except subprocess.CalledProcessError:
        result = None

    output = result.stdout.strip() if result else ""
    if not output.startswith("OK"):
        logger.warning(
            "Ollama is not reachable / missing the '%s' model. "
            "Install it from https://ollama.com/download, then run: `ollama pull %s`.",
            DEFAULT_MODEL, DEFAULT_MODEL,
        )
        if output:
            logger.warning("Ollama status: %s", output)
        return
    logger.info("Ollama OK (model '%s' available)", DEFAULT_MODEL)


def print_done() -> None:
    run_cmd = ".venv\\Scripts\\python main.py" if platform.system() == "Windows" else ".venv/bin/python main.py"
    logger.info("Setup complete!")
    logger.info("Run the assistant with: %s", run_cmd)


def _confirm(prompt: str) -> bool:
    # Non-interactive contexts (CI, piped stdin) should default to "no"
    try:
        return input(f"{prompt} [y/N] ").strip().lower() in ("y", "yes")
    except (EOFError, KeyboardInterrupt):
        return False


def main() -> None:
    parser = argparse.ArgumentParser(description="One-time setup for Pixie AI")
    parser.add_argument("--force", action="store_true", help="Reinstall Python dependencies")
    args = parser.parse_args()

    check_python_version()
    create_venv()
    ensure_linux_system_deps()
    install_requirements(force=args.force)
    download_models()
    download_openwakeword_feature_models()
    check_ollama()
    print_done()


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)-7s %(name)s | %(message)s",
    )
    main()
