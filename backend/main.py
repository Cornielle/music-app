from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import httpx
import json
import re

try:
    from rag_system import MusicRAG
    rag_system = MusicRAG(knowledge_base_path="music_knowledge")
    RAG_AVAILABLE = True
except Exception as e:
    print(f"Warning: RAG system not available: {e}")
    print("Continuing without RAG - responses will use only model knowledge")
    RAG_AVAILABLE = False
    rag_system = None

app = FastAPI(title="Music AI Search API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

OLLAMA_API_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "llama2"

class SearchRequest(BaseModel):
    query: str

class SearchResponse(BaseModel):
    title: str
    description: str
    tablature: str
    musicSheet: str

def parse_ai_response(response_text: str) -> dict:
    result = {
        "title": "",
        "description": "",
        "tablature": "",
        "musicSheet": ""
    }
    title_match = re.search(r'(?:Title|Song|Name):\s*(.+?)(?:\n|$)', response_text, re.IGNORECASE)
    if title_match:
        result["title"] = title_match.group(1).strip()
    tab_pattern = r'(?:Tablature|Tab):\s*```?(?:\w+)?\n?(.*?)```?'
    tab_match = re.search(tab_pattern, response_text, re.DOTALL | re.IGNORECASE)
    if tab_match:
        result["tablature"] = tab_match.group(1).strip()
    else:
        simple_tab = re.search(r'([EADGBe]|e|B|G|D|A|E)[\s\S]*?(?:\n\n|\Z)', response_text)
        if simple_tab:
            result["tablature"] = simple_tab.group(0).strip()
    abc_pattern = r'(?:ABC|Music Sheet|Notation):\s*```?(?:abc)?\n?(.*?)```?'
    abc_match = re.search(abc_pattern, response_text, re.DOTALL | re.IGNORECASE)
    if abc_match:
        result["musicSheet"] = abc_match.group(1).strip()
    else:
        abc_direct = re.search(r'(X:\d+.*?)(?:\n\n|\Z)', response_text, re.DOTALL)
        if abc_direct:
            result["musicSheet"] = abc_direct.group(1).strip()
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

async def query_ollama(prompt: str) -> str:
    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                OLLAMA_API_URL,
                json={
                    "model": OLLAMA_MODEL,
                    "prompt": prompt,
                    "stream": False
                }
            )
            response.raise_for_status()
            data = response.json()
            return data.get("response", "")
    except httpx.RequestError as e:
        raise HTTPException(status_code=503, detail=f"Failed to connect to Ollama: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error querying AI: {str(e)}")

@app.get("/")
async def root():
    return {"message": "Music AI Search API", "status": "running"}

@app.get("/health")
async def health():
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get("http://localhost:11434/api/tags")
            ollama_status = "connected" if response.status_code == 200 else "disconnected"
    except:
        ollama_status = "disconnected"
    return {
        "status": "healthy",
        "ollama": ollama_status
    }

@app.post("/api/search", response_model=SearchResponse)
async def search_music(request: SearchRequest):
    context = ""
    if RAG_AVAILABLE and rag_system:
        context = rag_system.build_context_prompt(request.query)
    prompt = f"""You are a professional music expert and educator with deep knowledge of music theory, guitar techniques, and musical notation.

{context if context else ""}

The user is asking about: "{request.query}"

Please provide a comprehensive, accurate response that includes:
1. A title for the music piece or concept
2. A brief but informative description
3. Tablature notation (if applicable) in standard guitar tab format with proper alignment
4. ABC notation for music sheet representation (if applicable)

Format your response as follows:

Title: [Title of the piece or concept]

Description: [Brief description of the music, chord progression, scale, etc. Include musical context and theory when relevant.]

Tablature:
```
[Guitar tablature here in standard format, e.g.:
e|-----0-----3-----5-----|
B|-----1-----0-----0-----|
G|-----0-----0-----0-----|
D|-----2-----0-----0-----|
A|-----3-----2-----0-----|
E|-----0-----3-----5-----|
```

Music Sheet:
```abc
X:1
M:4/4
L:1/4
K:C
[ABC notation here]
```

IMPORTANT:
- Use the provided context knowledge when available
- Ensure tablature strings are properly aligned (e, B, G, D, A, E from top to bottom)
- Use correct ABC notation syntax
- If the query is about a chord progression, provide the chords and their tablature
- If it's about a scale, provide the scale notes and tablature
- If it's about a specific song, provide the tablature and notation for the main riff or progression
- Be accurate and use standard musical notation conventions

Please provide a comprehensive response that includes:
1. A title for the music piece or concept
2. A brief description
3. Tablature notation (if applicable) in standard guitar tab format
4. ABC notation for music sheet representation (if applicable)

Format your response as follows:

Title: [Title of the piece or concept]

Description: [Brief description of the music, chord progression, scale, etc.]

Tablature:
```
[Guitar tablature here in standard format, e.g.:
e|-----0-----3-----5-----|
B|-----1-----0-----0-----|
G|-----0-----0-----0-----|
D|-----2-----0-----0-----|
A|-----3-----2-----0-----|
E|-----0-----3-----5-----|
```

Music Sheet:
```abc
X:1
M:4/4
L:1/4
K:C
[ABC notation here]
```

If the query is about a chord progression, provide the chords and their tablature.
If it's about a scale, provide the scale notes and tablature.
If it's about a specific song, provide the tablature and notation for the main riff or progression.
"""
    try:
        ai_response = await query_ollama(prompt)
        parsed_data = parse_ai_response(ai_response)
        if not parsed_data["tablature"] and not parsed_data["musicSheet"]:
            parsed_data["description"] = ai_response
            if "C major" in request.query.lower() or "C" in request.query:
                parsed_data["tablature"] = "e|-----0-----1-----3-----|\nB|-----1-----0-----0-----|\nG|-----0-----0-----0-----|\nD|-----2-----0-----0-----|\nA|-----3-----2-----0-----|\nE|-----0-----3-----5-----|"
                parsed_data["musicSheet"] = "X:1\nM:4/4\nL:1/4\nK:C\nC D E F G A B c"
        return SearchResponse(**parsed_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    import os
    reload = os.getenv("RELOAD", "true").lower() == "true"
    if reload:
        uvicorn.run(
            "main:app",
            host="0.0.0.0",
            port=8000,
            reload=True,
            reload_dirs=["."]
        )
    else:
        uvicorn.run(
            app,
            host="0.0.0.0",
            port=8000,
            reload=False
        )
