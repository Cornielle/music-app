from typing import List, Optional, Dict, Any
from contextlib import asynccontextmanager
from app.core.embeddings.music_embeddings import MusicEmbeddings
from app.core.vector_store.chroma_store import ChromaMusicStore
from app.core.rag.retriever import HybridMusicRetriever
from app.core.rag.reranker import MusicReranker
from app.core.rag.generator import MusicRAGGenerator
from app.models.schemas import RetrievalResult, RAGResponse
from app.config import settings


class MusicRAGPipeline:
    def __init__(
        self,
        embedding_model: MusicEmbeddings,
        vector_store: ChromaMusicStore,
        retriever: HybridMusicRetriever,
        reranker: MusicReranker,
        generator: MusicRAGGenerator
    ):
        self.embedding_model = embedding_model
        self.vector_store = vector_store
        self.retriever = retriever
        self.reranker = reranker
        self.generator = generator
    
    @classmethod
    async def initialize(cls) -> 'MusicRAGPipeline':
        print("🚀 Inicializando Pipeline RAG...")
        print("  📦 Cargando modelo de embeddings...")
        embedding_model = MusicEmbeddings()
        print("  💾 Inicializando vector store...")
        vector_store = ChromaMusicStore()
        print("  🔍 Configurando retriever híbrido...")
        retriever = HybridMusicRetriever(embedding_model, vector_store)
        print("  ⚡ Cargando modelo de re-ranking...")
        reranker = MusicReranker()
        print("  ✨ Configurando generador...")
        generator = MusicRAGGenerator()
        pipeline = cls(
            embedding_model=embedding_model,
            vector_store=vector_store,
            retriever=retriever,
            reranker=reranker,
            generator=generator
        )
        print("✅ Pipeline RAG inicializado correctamente")
        return pipeline
    
    async def search(
        self,
        query: str,
        filters: Optional[Dict[str, Any]] = None,
        top_k: int = None,
        use_reranking: bool = True,
        use_hybrid: bool = True
    ) -> RAGResponse:
        if top_k is None:
            top_k = settings.TOP_K_FINAL
        
        print(f"🔍 Retrieving documents for: '{query}'")
        retrieved_docs = await self.retriever.search(
            query=query,
            filters=filters,
            top_k=settings.TOP_K_INITIAL,
            use_hybrid=use_hybrid
        )
        
        if not retrieved_docs:
            print("⚠️  No documents retrieved, using general knowledge")
            answer = await self.generator.generate(query, [])
            return RAGResponse(
                answer=answer,
                sources=[],
                search_strategy="no_retrieval"
            )
        
        print(f"📚 Retrieved {len(retrieved_docs)} documents")
        
        if use_reranking and len(retrieved_docs) > 1:
            print(f"⚡ Re-ranking {len(retrieved_docs)} documents...")
            retrieved_docs = self.reranker.rerank(
                query=query,
                results=retrieved_docs,
                top_k=min(top_k * 2, len(retrieved_docs))
            )
            print(f"✅ Top {len(retrieved_docs)} documents after re-ranking")
        else:
            retrieved_docs = retrieved_docs[:top_k]
        
        final_docs = retrieved_docs[:top_k]
        print(f"✨ Generating answer with {len(final_docs)} context documents...")
        answer = await self.generator.generate(query, final_docs)
        
        strategy = "hybrid+rerank" if (use_hybrid and use_reranking) else \
                   "hybrid" if use_hybrid else \
                   "dense+rerank" if use_reranking else "dense"
        
        return RAGResponse(
            answer=answer,
            sources=final_docs,
            search_strategy=strategy
        )
    
    async def close(self):
        print("🔒 Pipeline RAG cerrado")
