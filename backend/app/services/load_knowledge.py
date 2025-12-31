import asyncio
from app.core.embeddings.music_embeddings import MusicEmbeddings
from app.core.vector_store.chroma_store import ChromaMusicStore
from app.services.music_service import MusicKnowledgeLoader

async def load_knowledge_to_vector_store():
    print("=" * 60)
    print("📚 CARGANDO CONOCIMIENTO MUSICAL AL VECTOR STORE")
    print("=" * 60)
    print("\n1. Inicializando componentes...")
    embedding_model = MusicEmbeddings()
    vector_store = ChromaMusicStore()
    loader = MusicKnowledgeLoader()
    print("\n2. Cargando documentos desde JSON...")
    documents = loader.load_all()
    if not documents:
        print("⚠️  No se encontraron documentos en music_knowledge/")
        print("   Añade archivos JSON con conocimiento musical")
        return
    print(f"   ✅ Cargados {len(documents)} documentos")
    print("\n3. Generando embeddings...")
    texts = [doc.text for doc in documents]
    embeddings = embedding_model.encode(texts)
    print(f"   ✅ Generados {len(embeddings)} embeddings")
    print("\n4. Almacenando en vector store...")
    embeddings_list = embeddings.tolist()
    vector_store.add_documents(documents, embeddings_list)
    info = vector_store.get_collection_info()
    loader_info = loader.get_loaded_files_info()
    print(f"\n✅ Proceso completado!")
    print(f"   📊 Documentos en vector store: {info['document_count']}")
    print(f"   💾 Ubicación: {info['path']}")
    print(f"\n📁 Archivos cargados:")
    for category, cat_info in loader_info.get("categories", {}).items():
        print(f"   - {category}: {cat_info['file_count']} archivo(s)")
        for filename in cat_info['files']:
            print(f"     • {filename}")
    print("\n" + "=" * 60)


if __name__ == "__main__":
    asyncio.run(load_knowledge_to_vector_store())
