from typing import List, Dict, Any, Optional
import re
from app.core.embeddings.music_embeddings import MusicEmbeddings
from app.core.vector_store.chroma_store import ChromaMusicStore
from app.models.schemas import MusicDocument, RetrievalResult
from app.config import settings


class HybridMusicRetriever:
    def __init__(self, embedding_model: MusicEmbeddings, vector_store: ChromaMusicStore):
        self.embedding_model = embedding_model
        self.vector_store = vector_store
        self.alpha = settings.HYBRID_SEARCH_ALPHA
    
    def _keyword_search(self, query: str, documents: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        query_terms = set(query.lower().split())
        results = []
        for doc in documents:
            doc_text = doc.get("text", "").lower()
            doc_title = doc.get("metadata", {}).get("title", "").lower()
            matches = 0
            for term in query_terms:
                if term in doc_text or term in doc_title:
                    matches += 1
            keyword_score = matches / len(query_terms) if query_terms else 0
            results.append({
                **doc,
                "keyword_score": keyword_score
            })
        return results
    
    def _combine_scores(
        self,
        semantic_results: List[Dict[str, Any]],
        keyword_results: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        combined = {}
        for result in semantic_results:
            doc_id = result["id"]
            combined[doc_id] = {
                **result,
                "semantic_score": result.get("score", 0),
                "keyword_score": 0,
                "hybrid_score": self.alpha * result.get("score", 0)
            }
        for result in keyword_results:
            doc_id = result["id"]
            keyword_score = result.get("keyword_score", 0)
            if doc_id in combined:
                combined[doc_id]["keyword_score"] = keyword_score
                combined[doc_id]["hybrid_score"] = (
                    self.alpha * combined[doc_id]["semantic_score"] +
                    (1 - self.alpha) * keyword_score
                )
            else:
                combined[doc_id] = {
                    **result,
                    "semantic_score": 0,
                    "keyword_score": keyword_score,
                    "hybrid_score": (1 - self.alpha) * keyword_score
                }
        sorted_results = sorted(
            combined.values(),
            key=lambda x: x["hybrid_score"],
            reverse=True
        )
        return sorted_results
    
    async def search(
        self,
        query: str,
        filters: Optional[Dict[str, Any]] = None,
        top_k: int = 10,
        use_hybrid: bool = True
    ) -> List[RetrievalResult]:
        query_embedding = self.embedding_model.encode_query(query)
        initial_k = top_k * 3 if use_hybrid else top_k
        semantic_results = self.vector_store.search(
            query_embedding=query_embedding.tolist(),
            top_k=initial_k,
            filters=filters
        )
        if not use_hybrid:
            return [
                RetrievalResult(
                    document=self._result_to_document(result),
                    score=result["score"],
                    retrieval_method="dense"
                )
                for result in semantic_results[:top_k]
            ]
        keyword_results = self._keyword_search(query, semantic_results)
        combined_results = self._combine_scores(semantic_results, keyword_results)
        top_results = combined_results[:top_k]
        return [
            RetrievalResult(
                document=self._result_to_document(result),
                score=result["hybrid_score"],
                retrieval_method="hybrid"
            )
            for result in top_results
        ]
    
    def _result_to_document(self, result: Dict[str, Any]) -> MusicDocument:
        metadata = result.get("metadata", {})
        return MusicDocument(
            id=result["id"],
            text=result["text"],
            title=metadata.get("title", ""),
            category=metadata.get("category", "unknown"),
            metadata=metadata,
            tablature=metadata.get("tablature"),
            abc_notation=metadata.get("abc_notation")
        )
