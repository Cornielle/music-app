import httpx
from typing import List
from app.models.schemas import RetrievalResult
from app.config import settings


class MusicRAGGenerator:
    def __init__(self):
        self.ollama_url = settings.OLLAMA_API_URL
        self.model = settings.OLLAMA_MODEL
    
    def _build_context_prompt(self, query: str, results: List[RetrievalResult]) -> str:
        context_parts = []
        if results:
            context_parts.append("=== CONTEXTO MUSICAL RELEVANTE ===\n")
            context_parts.append(f"Se encontraron {len(results)} documentos relevantes. Úsalos como referencia principal.\n")
            for i, result in enumerate(results, 1):
                doc = result.document
                context_parts.append(f"\n--- Documento {i} (Relevancia: {result.score:.3f}) ---")
                if doc.title:
                    context_parts.append(f"Título: {doc.title}")
                if doc.category:
                    context_parts.append(f"Categoría: {doc.category}")
                context_parts.append(f"Contenido: {doc.text}")
                if doc.metadata:
                    important_metadata = {k: v for k, v in doc.metadata.items() 
                                        if k not in ["title", "category", "tablature", "abc_notation"]
                                        and v is not None}
                    if important_metadata:
                        metadata_str = ", ".join([f"{k}: {v}" for k, v in important_metadata.items()])
                        context_parts.append(f"Información adicional: {metadata_str}")
                if doc.tablature:
                    context_parts.append(f"\nTablatura de referencia:\n{doc.tablature}")
                if doc.abc_notation:
                    context_parts.append(f"\nNotación ABC de referencia:\n{doc.abc_notation}")
                context_parts.append("")
        context = "\n".join(context_parts)
        
        prompt = f"""Eres un experto en teoría musical, composición y análisis musical con acceso a una base de conocimiento especializada.

{context if context else "No hay contexto específico disponible. Usa tu conocimiento general de música."}

=== CONSULTA DEL USUARIO ===
"{query}"

=== INSTRUCCIONES DETALLADAS ===

1. ANÁLISIS DEL CONTEXTO:
   - Si hay contexto relevante arriba, ÚSALO como base principal
   - Combina información de múltiples documentos si es relevante
   - Si el contexto no es relevante, usa tu conocimiento general pero menciona que es información general

2. ESTRUCTURA DE RESPUESTA (OBLIGATORIA):
   Debes responder EXACTAMENTE en este formato:

Title: [Nombre preciso del concepto, escala, progresión o pieza musical]

Description: [Descripción completa y detallada que incluya:
   - Explicación teórica cuando sea relevante
   - Características musicales importantes
   - Contexto histórico o estilístico si aplica
   - Relaciones con otros conceptos musicales
   - Ejemplos prácticos de uso]

Tablature:
```
[SI ES APLICABLE: Tablatura en formato estándar de 6 líneas:
e|------------------------------------------------|
B|------------------------------------------------|
G|------------------------------------------------|
D|------------------------------------------------|
A|------------------------------------------------|
E|------------------------------------------------|
Cada línea debe estar alineada verticalmente.
Si no es aplicable (ej: solo teoría), escribe "N/A"]
```

Music Sheet:
```abc
[SI ES APLICABLE: Notación ABC completa y válida.
Debe incluir al menos:
- Header con X, T (título), M (compás), L (longitud de nota), K (tonalidad)
- Notas en formato ABC estándar
Si no es aplicable, escribe "N/A"]
```

3. CALIDAD Y PRECISIÓN:
   - Sé preciso con nombres de notas, acordes y escalas
   - Usa terminología musical correcta
   - Proporciona información completa, no resúmenes vagos
   - Si el contexto tiene ejemplos específicos, úsalos como referencia
   - Si necesitas crear tablatura o ABC, asegúrate de que sea correcta y completa

4. CUANDO NO HAY CONTEXTO:
   - Aún así proporciona una respuesta completa
   - Indica que es información general si no hay contexto específico
   - Mantén el mismo formato de respuesta

=== RESPUESTA ===

Responde ahora siguiendo EXACTAMENTE el formato especificado:"""
        return prompt
    
    async def generate(
        self,
        query: str,
        retrieved_docs: List[RetrievalResult]
    ) -> str:
        prompt = self._build_context_prompt(query, retrieved_docs)
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    self.ollama_url,
                    json={
                        "model": self.model,
                        "prompt": prompt,
                        "stream": False,
                        "options": {
                            "temperature": settings.OLLAMA_TEMPERATURE,
                            "top_p": settings.OLLAMA_TOP_P,
                            "top_k": settings.OLLAMA_TOP_K,
                            "num_predict": settings.OLLAMA_NUM_PREDICT
                        }
                    }
                )
                if response.status_code == 404:
                    error_msg = f"❌ Ollama no responde correctamente (404)\n\n"
                    error_msg += f"URL: {self.ollama_url}\n"
                    error_msg += f"Modelo: {self.model}\n\n"
                    error_msg += "🔧 Solución:\n"
                    error_msg += "1. Verifica que Ollama esté corriendo: 'ollama serve'\n"
                    error_msg += "2. Verifica que el modelo esté instalado: 'ollama list'\n"
                    error_msg += f"3. Si '{self.model}' no está, instálalo: 'ollama pull {self.model}'\n"
                    error_msg += "4. Prueba el endpoint: curl http://localhost:11434/api/tags"
                    raise Exception(error_msg)
                response.raise_for_status()
                data = response.json()
                if "response" not in data:
                    raise Exception(f"Respuesta de Ollama no tiene campo 'response'. Campos: {list(data.keys())}")
                return data.get("response", "")
        except httpx.ConnectError as e:
            error_msg = f"❌ No se puede conectar a Ollama\n\n"
            error_msg += f"URL: {self.ollama_url}\n\n"
            error_msg += "🔧 Solución:\n"
            error_msg += "1. Inicia Ollama en una terminal: 'ollama serve'\n"
            error_msg += "2. Deja esa terminal abierta mientras usas el proyecto\n"
            error_msg += "3. Verifica: curl http://localhost:11434/api/tags"
            raise Exception(error_msg)
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 404:
                error_msg = f"❌ Modelo '{self.model}' no encontrado en Ollama\n\n"
                error_msg += "🔧 Solución:\n"
                error_msg += f"1. Instala el modelo: 'ollama pull {self.model}'\n"
                error_msg += "2. Verifica modelos instalados: 'ollama list'\n"
                error_msg += "3. Modelos disponibles en tu sistema: mistral, llama3.2, gemma3:12b, etc."
                raise Exception(error_msg)
            raise Exception(f"Error HTTP {e.response.status_code} de Ollama: {e.response.text[:200]}")
        except httpx.RequestError as e:
            raise Exception(f"Error de conexión con Ollama: {str(e)}")
        except Exception as e:
            if "404" in str(e) or "Not Found" in str(e):
                error_msg = f"❌ Error 404 con Ollama\n\n"
                error_msg += f"URL: {self.ollama_url}\n"
                error_msg += f"Modelo: {self.model}\n\n"
                error_msg += "🔧 Verifica:\n"
                error_msg += "1. Ollama está corriendo: 'ollama serve'\n"
                error_msg += f"2. Modelo instalado: 'ollama list' (busca '{self.model}')\n"
                error_msg += f"3. Si falta, instala: 'ollama pull {self.model}'"
                raise Exception(error_msg)
            raise Exception(f"Error generando respuesta: {str(e)}")
