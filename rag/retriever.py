import logging
from pathlib import Path

import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer

from rag.embedder import CHROMA_DIR, COLLECTION_NAME, EMBED_MODEL, DocEmbedder

logger = logging.getLogger(__name__)

TOP_K = 3  # Number of document chunks to retrieve per query
MAX_CONTEXT_CHARS = 2500  # Max characters for assembled context to avoid LLM token limits


class Retriever:
    def __init__(self) -> None:
        self.model = SentenceTransformer(EMBED_MODEL)  # Embedding model for query vectors

        self.client = chromadb.PersistentClient(
            path=str(CHROMA_DIR),  # On-disk vector store directory
            settings=Settings(anonymized_telemetry=False),  # Disable ChromaDB telemetry
        )

        embedder = DocEmbedder()
        if embedder.needs_update():  # Re-embed if source documents changed since last run
            logger.info("Documents changed, re-indexing...")
            embedder.run()

        self.collection = self.client.get_or_create_collection(COLLECTION_NAME)  # Get or init vector collection

    def query(self, text: str, k: int = TOP_K) -> str:
        query_emb = self.model.encode(text).tolist()  # Convert query text to embedding vector
        results = self.collection.query(query_embeddings=[query_emb], n_results=k)  # Nearest neighbor search

        if not results["documents"] or not results["documents"][0]:  # No matching chunks found
            return ""

        chunks = []
        total = 0
        for doc, meta in zip(results["documents"][0], results["metadatas"][0]):
            if total >= MAX_CONTEXT_CHARS:  # Stop before exceeding context size limit
                break
            chunk = f"[{meta.get('source', '?')}] {doc}"  # Prefix each chunk with its source file
            chunks.append(chunk)
            total += len(chunk)

        return "\n\n".join(chunks)  # Join chunks into a single context string for the LLM
