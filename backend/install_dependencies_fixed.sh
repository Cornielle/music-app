#!/bin/bash

echo "📦 Instalando dependencias del proyecto (con resolución de conflictos)..."
echo ""

cd "$(dirname "$0")"

if [ ! -d "venv" ]; then
    echo "🔨 Creando entorno virtual..."
    python3 -m venv venv
    echo "✅ Entorno virtual creado"
fi

echo "🔄 Activando entorno virtual..."
source venv/bin/activate

echo "⬆️  Actualizando pip..."
pip install --upgrade pip setuptools wheel

echo "📥 Instalando dependencias básicas primero..."
pip install fastapi uvicorn[standard] pydantic httpx python-multipart

echo "📥 Instalando numpy..."
pip install numpy

echo "📥 Instalando sentence-transformers..."
pip install sentence-transformers --no-deps || pip install sentence-transformers

echo "📥 Instalando chromadb (puede tardar)..."
pip install chromadb --no-deps || pip install chromadb

echo "📥 Instalando transformers y torch (puede tardar varios minutos)..."
pip install torch --index-url https://download.pytorch.org/whl/cpu || pip install torch
pip install transformers

echo "📥 Instalando dependencias faltantes..."
pip install -r requirements.txt || echo "⚠️  Algunas dependencias pueden tener conflictos, pero las principales están instaladas"

echo ""
echo "✅ Instalación completada!"
echo ""
echo "Si hay errores, intenta instalar manualmente:"
echo "  pip install sentence-transformers chromadb transformers torch"
echo ""
echo "Para activar el entorno virtual en el futuro:"
echo "  cd backend"
echo "  source venv/bin/activate"

