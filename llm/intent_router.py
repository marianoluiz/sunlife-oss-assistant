import logging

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
        reply = self.client.generate(prompt)  # Query LLM for intent label
        reply = reply.strip().lower().strip('"').strip("'")  # Normalize: lowercase, remove quotes

        if reply not in ("rag", "chat", "command"):  # Fallback for unexpected LLM outputs
            logger.warning("Unexpected intent '%s', defaulting to chat", reply)
            return "chat"
        return reply  # One of: "rag", "chat", "command"
