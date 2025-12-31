from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import asyncio
from app.config import settings
from app.core.rag.pipeline import MusicRAGPipeline
from app.core.embeddings.music_embeddings import MusicEmbeddings
from app.core.vector_store.chroma_store import ChromaMusicStore
from app.core.rag.retriever import HybridMusicRetriever
from app.core.rag.reranker import MusicReranker
from app.core.rag.generator import MusicRAGGenerator
from app.services.music_service import MusicKnowledgeLoader
from app.api.routes import search

rag_pipeline: MusicRAGPipeline = None


async def initialize_rag_pipeline():
    global rag_pipeline
    print("=" * 60)
    print("🚀 INICIALIZANDO SISTEMA RAG AVANZADO")
    print("=" * 60)
    rag_pipeline = await MusicRAGPipeline.initialize()
    print("\n📚 Cargando conocimiento musical...")
    loader = MusicKnowledgeLoader()
    documents = loader.load_all()
    if documents:
        print(f"  ✅ Cargados {len(documents)} documentos")
        print("  🔄 Generando embeddings...")
        texts = [doc.text for doc in documents]
        embeddings = rag_pipeline.embedding_model.encode(texts)
        print("  💾 Almacenando en vector store...")
        embeddings_list = embeddings.tolist()
        rag_pipeline.vector_store.add_documents(documents, embeddings_list)
        print(f"  ✅ {len(documents)} documentos indexados correctamente")
    else:
        print("  ⚠️  No se encontraron documentos. Añade conocimiento en music_knowledge/")
    print("\n" + "=" * 60)
    print("✅ SISTEMA RAG LISTO")
    print("=" * 60 + "\n")


@asynccontextmanager
async def lifespan(app: FastAPI):
    await initialize_rag_pipeline()
    yield
    if rag_pipeline:
        await rag_pipeline.close()


app = FastAPI(
    title="Music AI Search API - RAG Avanzado",
    description="API de búsqueda musical con RAG: Hybrid Search + Re-ranking + Generation",
    version="2.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


async def get_rag_pipeline() -> MusicRAGPipeline:
    if rag_pipeline is None:
        raise Exception("Pipeline RAG no inicializado")
    return rag_pipeline


from app.api.routes import search
app.include_router(search.router)


@app.get("/")
async def root():
    return {
        "message": "Music AI Search API - RAG Avanzado",
        "version": "2.0.0",
        "status": "running",
        "features": [
            "Hybrid Search (Semántico + Keywords)",
            "Re-ranking con Cross-Encoder",
            "Generation con Context-aware LLM"
        ]
    }


@app.get("/health")
async def health():
    try:
        import httpx
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get("http://localhost:11434/api/tags")
            ollama_status = "connected" if response.status_code == 200 else "disconnected"
    except:
        ollama_status = "disconnected"
    vector_store_info = None
    if rag_pipeline:
        vector_store_info = rag_pipeline.vector_store.get_collection_info()
    return {
        "status": "healthy",
        "ollama": ollama_status,
        "rag_enabled": rag_pipeline is not None,
        "vector_store": vector_store_info
    }


if __name__ == "__main__":
    import uvicorn
    import os
    reload = os.getenv("RELOAD", "true").lower() == "true"
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=reload,
        reload_dirs=["app"] if reload else None
    )
