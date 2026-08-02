import logging
import re

from llm.client import OllamaClient

logger = logging.getLogger(__name__)

# LLM prompt that instructs the model to classify user input into one of three intents
SYSTEM_PROMPT = """\
You are an intent classifier for a voice assistant. Reply with exactly one word: "rag", "chat", or "command".

- "rag" = user is asking a factual question about specific knowledge, documents, policies, or data
- "chat" = casual conversation, opinions, jokes, general world knowledge, or anything not about specific documents
- "command" = user wants to perform an action (set timer, reminder, home automation, control something)

User: {text}"""


class IntentRouter:
    def __init__(self, client: OllamaClient) -> None:
        self.client = client  # Ollama client for LLM inference

    def classify(self, text: str) -> str:
        prompt = SYSTEM_PROMPT.format(text=text)  # Inject user text into classification prompt
        reply = self.client.generate(prompt, max_tokens=16).strip().lower()
        # Pull the intent keyword out even if the LLM wraps it in quotes or parens
        match = re.search(r"\b(rag|chat|command)\b", reply)
        if match:
            return match.group(1)

        logger.warning("Unexpected intent '%s', defaulting to chat", reply)
        return "chat"
