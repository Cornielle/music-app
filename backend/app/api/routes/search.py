from fastapi import APIRouter, HTTPException, Depends
from app.models.schemas import SearchRequest, SearchResponse
from app.core.rag.pipeline import MusicRAGPipeline
import re

router = APIRouter(prefix="/api", tags=["search"])


async def get_rag_pipeline() -> MusicRAGPipeline:
    from app.main import rag_pipeline
    if rag_pipeline is None:
        raise HTTPException(status_code=503, detail="Pipeline RAG no inicializado")
    return rag_pipeline


def parse_ai_response(response_text: str) -> dict:
    result = {
        "title": "",
        "description": "",
        "tablature": "",
        "music_sheet": ""
    }
    title_match = re.search(r'(?:Title|Título):\s*(.+?)(?:\n|$)', response_text, re.IGNORECASE)
    if title_match:
        result["title"] = title_match.group(1).strip()
    tab_pattern = r'(?:Tablature|Tab):\s*```?(?:\w+)?\n?(.*?)```?'
    tab_match = re.search(tab_pattern, response_text, re.DOTALL | re.IGNORECASE)
    if tab_match:
        result["tablature"] = tab_match.group(1).strip()
    abc_pattern = r'(?:Music Sheet|ABC|Notation):\s*```?(?:abc)?\n?(.*?)```?'
    abc_match = re.search(abc_pattern, response_text, re.DOTALL | re.IGNORECASE)
    if abc_match:
        result["music_sheet"] = abc_match.group(1).strip()
    else:
        abc_direct = re.search(r'(X:\d+.*?)(?:\n\n|\Z)', response_text, re.DOTALL)
        if abc_direct:
            result["music_sheet"] = abc_direct.group(1).strip()
    if not result["description"]:
        desc_text = response_text
        if tab_match:
            desc_text = desc_text.replace(tab_match.group(0), "")
        if abc_match:
            desc_text = desc_text.replace(abc_match.group(0), "")
        if title_match:
            desc_text = desc_text.replace(title_match.group(0), "")
        paragraphs = [p.strip() for p in desc_text.split('\n\n') if p.strip()]
        if paragraphs:
            result["description"] = paragraphs[0]
        else:
            result["description"] = response_text[:200] + "..." if len(response_text) > 200 else response_text
    if not result["title"]:
        result["title"] = response_text.split('\n')[0][:50]
    return result


@router.post("/search", response_model=SearchResponse)
async def search_music(
    request: SearchRequest,
    rag_pipeline: MusicRAGPipeline = Depends(get_rag_pipeline)
):
    try:
        rag_response = await rag_pipeline.search(
            query=request.query,
            filters=request.filters,
            top_k=request.top_k or 5,
            use_reranking=request.use_reranking
        )
        parsed = parse_ai_response(rag_response.answer)
        metadata = None
        if rag_response.sources:
            best_source = rag_response.sources[0]
            metadata = {
                "relevance_score": best_source.score,
                "category": best_source.document.category,
                "search_strategy": rag_response.search_strategy,
                "sources_count": len(rag_response.sources)
            }
        return SearchResponse(
            title=parsed["title"],
            description=parsed["description"],
            tablature=parsed["tablature"],
            music_sheet=parsed["music_sheet"],
            metadata=metadata,
            relevance_score=metadata["relevance_score"] if metadata else None
        )
    except HTTPException:
        raise
    except Exception as e:
        error_msg = str(e)
        if "404" in error_msg or "Not Found" in error_msg or "Ollama" in error_msg:
            status_code = 503
        else:
            status_code = 500
        raise HTTPException(
            status_code=status_code,
            detail=error_msg
        )
