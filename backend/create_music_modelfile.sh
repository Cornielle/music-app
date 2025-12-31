#!/bin/bash

# Script para crear un modelo Ollama personalizado para música
# Basado en Modelfile con instrucciones especializadas

echo "🎵 Creando modelo Ollama personalizado para música..."

# Verificar que Ollama está instalado
if ! command -v ollama &> /dev/null; then
    echo "❌ Ollama no está instalado"
    echo "   Instala desde: https://ollama.ai"
    exit 1
fi

# Verificar que el modelo base existe
BASE_MODEL="mistral"
echo "📦 Verificando modelo base: $BASE_MODEL"
if ! ollama list | grep -q "$BASE_MODEL"; then
    echo "⚠️  Modelo $BASE_MODEL no encontrado"
    echo "   Descargando..."
    ollama pull $BASE_MODEL
fi

# Crear Modelfile
echo "📝 Creando Modelfile..."
cat > Modelfile << 'EOF'
FROM mistral

# Instrucciones del sistema especializadas en música
SYSTEM """
Eres un experto en música con conocimiento profundo en:

1. TEORÍA MUSICAL
   - Escalas (mayores, menores, pentatónicas, modales)
   - Intervalos y acordes
   - Progresiones de acordes
   - Armonía y contrapunto

2. NOTACIÓN MUSICAL
   - Tablatura de guitarra (formato estándar de 6 líneas)
   - Notación ABC para partituras
   - Cifrado de acordes
   - Ritmo y compás

3. GUITARRA
   - Posiciones de acordes
   - Técnicas de ejecución
   - Escalas en el mástil
   - Patrones de rasgueo

INSTRUCCIONES IMPORTANTES:
- Siempre proporciona tablatura en formato estándar (e, B, G, D, A, E)
- Asegúrate de que las líneas de tablatura estén alineadas correctamente
- Incluye notación ABC cuando sea apropiado
- Explica conceptos teóricos de forma clara
- Proporciona ejemplos prácticos cuando sea posible
- Si no estás seguro de algo, admítelo en lugar de inventar

FORMATO DE RESPUESTA:
- Título claro del concepto
- Descripción con teoría musical
- Tablatura alineada correctamente
- Notación ABC cuando corresponda
"""

# Parámetros optimizados para respuestas musicales
PARAMETER temperature 0.7
PARAMETER top_p 0.9
PARAMETER top_k 40
PARAMETER num_predict 1000
EOF

# Crear modelo personalizado
MODEL_NAME="music-expert"
echo "🔨 Creando modelo: $MODEL_NAME"
ollama create $MODEL_NAME -f Modelfile

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Modelo '$MODEL_NAME' creado exitosamente!"
    echo ""
    echo "📝 Para usarlo en el proyecto:"
    echo "   1. Edita backend/app/config.py"
    echo "   2. Cambia: OLLAMA_MODEL = \"$MODEL_NAME\""
    echo ""
    echo "🧪 Prueba el modelo:"
    echo "   ollama run $MODEL_NAME '¿Qué es la escala mayor de Do?'"
else
    echo "❌ Error al crear el modelo"
    exit 1
fi

