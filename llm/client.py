import logging
import httpx

logger = logging.getLogger(__name__)

OLLAMA_BASE_URL = "http://localhost:11434"  # Local Ollama server address
DEFAULT_MODEL = "llama3.2"  # Default LLM model to use
TIMEOUT = 60  # Request timeout in seconds


class OllamaClient:
    def __init__(self, base_url: str = OLLAMA_BASE_URL, model: str = DEFAULT_MODEL) -> None:
        self.base_url = base_url.rstrip("/")  # Remove trailing slash for safe URL joining
        self.model = model

    def generate(self, prompt: str, system: str | None = None, max_tokens: int | None = None) -> str:
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,  # Disable streaming to get full response at once
        }
        if system:
            payload["system"] = system  # Optional system prompt for context/instructions
        if max_tokens is not None:
            payload["num_predict"] = max_tokens  # Cap reply length in tokens

        logger.debug("Ollama generate (%s): %s", self.model, prompt[:80])
        resp = httpx.post(f"{self.base_url}/api/generate", json=payload, timeout=TIMEOUT)  # POST to Ollama API
        resp.raise_for_status()  # Raise exception on HTTP errors

        text = resp.json()["response"].strip()  # Extract and clean generated text
        logger.debug("Ollama response: %s", text[:120])
        return text
