from typing import List
from sentence_transformers import CrossEncoder
from app.models.schemas import RetrievalResult
from app.config import settings


class MusicReranker:
    def __init__(self, model_name: str = None):
        self.model_name = model_name or settings.RERANKER_MODEL
        print(f"📦 Cargando modelo de re-ranking: {self.model_name}")
        self.model = CrossEncoder(self.model_name)
        print("✅ Modelo de re-ranking cargado")
    
    def rerank(
        self,
        query: str,
        results: List[RetrievalResult],
        top_k: int = 5
    ) -> List[RetrievalResult]:
        if not results:
            return []
        pairs = []
        for result in results:
            doc_text = result.document.text
            if result.document.title:
                doc_text = f"{result.document.title}. {doc_text}"
            pairs.append([query, doc_text])
        rerank_scores = self.model.predict(pairs)
        reranked = list(zip(results, rerank_scores))
        reranked.sort(key=lambda x: x[1], reverse=True)
        final_results = []
        for result, new_score in reranked[:top_k]:
            updated_result = RetrievalResult(
                document=result.document,
                score=float(new_score),
                retrieval_method=f"{result.retrieval_method}+rerank"
            )
            final_results.append(updated_result)
        return final_results
