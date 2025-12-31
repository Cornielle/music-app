from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any


class SearchRequest(BaseModel):
    query: str = Field(..., description="Consulta del usuario sobre música")
    filters: Optional[Dict[str, Any]] = Field(
        None, 
        description="Filtros de metadata (genre, key, tempo, etc.)"
    )
    top_k: Optional[int] = Field(5, description="Número de resultados a retornar")
    use_reranking: Optional[bool] = Field(True, description="Usar re-ranking para mejorar relevancia")


class SearchResponse(BaseModel):
    title: str = Field(..., description="Título del resultado")
    description: str = Field(..., description="Descripción del contenido musical")
    tablature: str = Field(..., description="Tablatura en formato estándar")
    music_sheet: str = Field(..., description="Notación musical en formato ABC")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Metadata adicional")
    relevance_score: Optional[float] = Field(None, description="Score de relevancia (0-1)")


class MusicDocument(BaseModel):
    id: str
    text: str = Field(..., description="Texto del documento (descripción, teoría, etc.)")
    title: str
    category: str = Field(..., description="Categoría: progression, scale, song, theory")
    metadata: Dict[str, Any] = Field(
        default_factory=dict,
        description="Metadata: key, tempo, genre, chords, notes, etc."
    )
    tablature: Optional[str] = None
    abc_notation: Optional[str] = None


class RetrievalResult(BaseModel):
    document: MusicDocument
    score: float = Field(..., description="Score de relevancia")
    retrieval_method: str = Field(..., description="Método usado: dense, keyword, hybrid")


class RAGResponse(BaseModel):
    answer: str
    sources: List[RetrievalResult] = Field(..., description="Documentos usados para generar la respuesta")
    search_strategy: str = Field(..., description="Estrategia de búsqueda usada")
