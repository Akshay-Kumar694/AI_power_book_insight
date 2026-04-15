import os
import chromadb
from chromadb.config import Settings
from chromadb.utils import embedding_functions
from django.conf import settings
from typing import List, Dict

class VectorStore:
    def __init__(self):
        self.client = chromadb.PersistentClient(
            path=str(settings.CHROMA_PERSIST_DIRECTORY),
            settings=Settings(),
        )
        self.embedding_fn = embedding_functions.OpenAIEmbeddingFunction(api_key=settings.OPENAI_API_KEY, model_name='text-embedding-3-small')
        self.collection = self._ensure_collection('book_chunks')

    def _ensure_collection(self, name):
        try:
            return self.client.get_collection(name)
        except Exception:
            return self.client.create_collection(name, embedding_function=self.embedding_fn)

    def upsert_chunks(self, ids: List[str], texts: List[str], metadatas: List[Dict]):
        self.collection.add(ids=ids, documents=texts, metadatas=metadatas)
        self.client.persist()

    def query(self, query_text: str, n_results: int = 5):
        return self.collection.query(query_texts=[query_text], n_results=n_results)

    def delete_book(self, book_id: int):
        prefix = f'book_{book_id}_'
        existing = self.collection.get(include=['metadatas', 'ids'])
        ids_to_remove = [item['id'] for item in existing['ids'] if item['id'].startswith(prefix)]
        if ids_to_remove:
            self.collection.delete(ids=ids_to_remove)
            self.client.persist()
