from sentence_transformers import SentenceTransformer
from typing import List, Union
import numpy as np
from app.config import settings


class MusicEmbeddings:
    def __init__(self, model_name: str = None):
        self.model_name = model_name or settings.EMBEDDING_MODEL
        print(f"📦 Cargando modelo de embeddings: {self.model_name}")
        self.model = SentenceTransformer(self.model_name)
        print("✅ Modelo de embeddings cargado")
    
    def encode(self, texts: Union[str, List[str]]) -> np.ndarray:
        if isinstance(texts, str):
            texts = [texts]
        embeddings = self.model.encode(
            texts,
            convert_to_numpy=True,
            show_progress_bar=False,
            normalize_embeddings=True
        )
        return embeddings
    
    def encode_query(self, query: str) -> np.ndarray:
        return self.encode(query)[0]
    
    def similarity(self, query_embedding: np.ndarray, doc_embeddings: np.ndarray) -> np.ndarray:
        similarities = np.dot(doc_embeddings, query_embedding)
        return similarities
