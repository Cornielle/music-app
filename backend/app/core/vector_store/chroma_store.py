import chromadb
from typing import List, Dict, Any, Optional
import uuid
from app.config import settings
from app.models.schemas import MusicDocument


class ChromaMusicStore:
    def __init__(self, collection_name: str = "music_knowledge"):
        self.collection_name = collection_name
        self.client = chromadb.PersistentClient(
            path=settings.CHROMA_DB_PATH
        )
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"description": "Conocimiento musical: progresiones, escalas, canciones"}
        )
        count = self.collection.count()
        print(f"✅ ChromaDB inicializado: {count} documentos")
    
    def add_documents(self, documents: List[MusicDocument], embeddings: List[List[float]]):
        if not documents or not embeddings:
            return
        ids = [doc.id for doc in documents]
        texts = [doc.text for doc in documents]
        metadatas = []
        for doc in documents:
            metadata = {
                "title": doc.title,
                "category": doc.category,
                **doc.metadata
            }
            for key, value in metadata.items():
                if isinstance(value, (list, dict)):
                    metadata[key] = str(value)
            metadatas.append(metadata)
        self.collection.add(
            ids=ids,
            embeddings=embeddings,
            documents=texts,
            metadatas=metadatas
        )
        print(f"✅ Añadidos {len(documents)} documentos a ChromaDB")
    
    def search(
        self,
        query_embedding: List[float],
        top_k: int = 10,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        where_clause = None
        if filters:
            where_clause = {}
            for key, value in filters.items():
                if isinstance(value, list):
                    where_clause[key] = {"$in": value}
                else:
                    where_clause[key] = value
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where=where_clause,
            include=["documents", "metadatas", "distances"]
        )
        formatted_results = []
        if results["ids"] and len(results["ids"][0]) > 0:
            for i in range(len(results["ids"][0])):
                result = {
                    "id": results["ids"][0][i],
                    "text": results["documents"][0][i],
                    "metadata": results["metadatas"][0][i],
                    "score": 1 - results["distances"][0][i],
                    "distance": results["distances"][0][i]
                }
                formatted_results.append(result)
        return formatted_results
    
    def delete_collection(self):
        self.client.delete_collection(name=self.collection_name)
        print(f"🗑️ Colección {self.collection_name} eliminada")
    
    def get_collection_info(self) -> Dict[str, Any]:
        count = self.collection.count()
        return {
            "collection_name": self.collection_name,
            "document_count": count,
            "path": settings.CHROMA_DB_PATH
        }
