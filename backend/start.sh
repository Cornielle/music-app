#!/bin/bash

cd "$(dirname "$0")"

if [ ! -d "venv" ]; then
    echo "❌ Entorno virtual no encontrado"
    echo "Ejecuta primero: ./install_dependencies.sh"
    exit 1
fi

source venv/bin/activate

echo "🚀 Iniciando backend..."
echo "📝 Usando: python -m app.main"
echo ""

python -m app.main

