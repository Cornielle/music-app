#!/bin/bash

echo "📦 Instalando dependencias del proyecto..."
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

echo "📥 Instalando dependencias desde requirements.txt..."
pip install -r requirements.txt

echo ""
echo "✅ Dependencias instaladas!"
echo ""
echo "Para activar el entorno virtual en el futuro:"
echo "  cd backend"
echo "  source venv/bin/activate"

