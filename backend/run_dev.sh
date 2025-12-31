#!/bin/bash

echo "🚀 Iniciando backend en modo desarrollo (hot reload activado)"
echo ""

cd "$(dirname "$0")"

if [ ! -d "venv" ]; then
    echo "❌ Entorno virtual no encontrado"
    echo "Ejecuta primero: ./install_dependencies.sh"
    exit 1
fi

source venv/bin/activate

export RELOAD=true

echo "📝 Iniciando con: python -m app.main"
python -m app.main

