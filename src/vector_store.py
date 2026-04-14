import os
import os
import chromadb
from typing import Any
from google import genai
from google.genai import types
from chromadb.api.types import  QueryResult

class VectorStore:
    def __init__(self):
        # Initialize the new GenAI Client
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_API_KEY is missing from .env")
        
        self.genai_client = genai.Client(api_key=api_key)
        
        # Setup ChromaDB
        db_path = os.getenv("CHROMA_DB_PATH", "./chroma_db")
        self.chroma_client = chromadb.PersistentClient(path=db_path)
        self.collection = self.chroma_client.get_or_create_collection(
            name="german_wiki",
            metadata={"hnsw:space": "cosine"}
        )

    def _get_embedding(self, text: str, is_query: bool = False) -> list[float]:
        task_type = "RETRIEVAL_QUERY" if is_query else "RETRIEVAL_DOCUMENT"
        
        response = self.genai_client.models.embed_content(
            model="gemini-embedding-2-preview", 
            contents=text.replace("\n", " "),
            config=types.EmbedContentConfig(task_type=task_type)
        )
        return response.embeddings[0].values # type: ignore
    
    def upsert_chunks(self, processed_chunks: list[dict[str, Any]]):
        ids = [chunk["id"] for chunk in processed_chunks]
        documents = [chunk["content"] for chunk in processed_chunks]
        metadatas = [chunk["metadata"] for chunk in processed_chunks]

        embeddings = [self._get_embedding(doc) for doc in documents]

        self.collection.upsert(
            ids=ids,
            embeddings=embeddings,  # type: ignore
            documents=documents,
            metadatas=metadatas
        )
        print(f"Loaded {len(ids)} chunks into the vector store.")

    def query(self, question: str, n_results: int = 3) -> QueryResult:
        query_embedding = self._get_embedding(question)

        return self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results
        )
