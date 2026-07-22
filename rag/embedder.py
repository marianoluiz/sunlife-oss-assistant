import logging
import hashlib
import json
import os
from pathlib import Path

import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer

logger = logging.getLogger(__name__)

CHUNK_SIZE = 500  # Characters per text chunk
CHUNK_OVERLAP = 100  # Overlap between consecutive chunks to preserve context
DOCS_DIR = Path(__file__).parent / "documents"  # Source document directory
CHROMA_DIR = Path(__file__).parent / "chroma_db"  # On-disk vector store directory
HASH_FILE = CHROMA_DIR / "file_hashes.json"  # Stored hashes to detect doc changes
COLLECTION_NAME = "docs"  # ChromaDB collection name
# Local model path — no HuggingFace download on startup
EMBED_MODEL = str(Path(__file__).resolve().parent.parent / "models" / "all-MiniLM-L6-v2")


def _hash_files() -> dict[str, str]:
    hashes = {}
    for path in DOCS_DIR.rglob("*"):
        if not path.is_file():
            continue
        hashes[str(path.relative_to(DOCS_DIR))] = hashlib.md5(path.read_bytes()).hexdigest()  # MD5 per file
    return hashes


def _hashes_changed(new: dict[str, str]) -> bool:
    if not HASH_FILE.exists():
        return True  # No previous hashes, docs are new
    try:
        old = json.loads(HASH_FILE.read_text())
    except (json.JSONDecodeError, OSError):
        return True  # Corrupted or unreadable, force re-index
    return old != new  # True if any file changed


def _chunk_text(text: str, filename: str) -> list[dict]:
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + CHUNK_SIZE, len(text))
        chunk_text = text[start:end]
        chunks.append({"text": chunk_text, "source": filename, "start": start})
        if end >= len(text):
            break
        start += CHUNK_SIZE - CHUNK_OVERLAP  # Slide window with overlap
    return chunks


class DocEmbedder:
    def __init__(self) -> None:
        self.model = SentenceTransformer(EMBED_MODEL)  # Load embedding model
        logger.info("Embedding model loaded: %s", EMBED_MODEL)

        self.client = chromadb.PersistentClient(
            path=str(CHROMA_DIR),
            settings=Settings(anonymized_telemetry=False),  # Disable ChromaDB telemetry
        )

    def needs_update(self) -> bool:
        return _hashes_changed(_hash_files())  # Compare current docs vs stored hashes

    def run(self) -> None:
        logger.info("Indexing documents from %s", DOCS_DIR)

        hashes = _hash_files()
        all_chunks = []

        for rel_path, _ in hashes.items():
            full_path = DOCS_DIR / rel_path
            text = full_path.read_text(encoding="utf-8")
            chunks = _chunk_text(text, rel_path)
            all_chunks.extend(chunks)
            logger.debug("  %s → %d chunks", rel_path, len(chunks))

        if not all_chunks:
            logger.info("No documents found, skipping indexing")
            return

        texts = [c["text"] for c in all_chunks]
        metadatas = [{"source": c["source"]} for c in all_chunks]  # Track source file per chunk
        ids = [f"{c['source']}::{c['start']}" for c in all_chunks]  # Unique ID: filename::char offset

        logger.info("Embedding %d chunks...", len(texts))
        embeddings = self.model.encode(texts, show_progress_bar=True).tolist()  # Convert text chunks to vectors

        self.client.delete_collection(COLLECTION_NAME)  # Drop and recreate for clean re-index
        collection = self.client.get_or_create_collection(COLLECTION_NAME)
        collection.add(embeddings=embeddings, documents=texts, metadatas=metadatas, ids=ids)

        CHROMA_DIR.mkdir(parents=True, exist_ok=True)
        HASH_FILE.write_text(json.dumps(hashes, indent=2))  # Save hashes for next change detection
        logger.info("Indexed %d chunks from %d files", len(texts), len(hashes))
