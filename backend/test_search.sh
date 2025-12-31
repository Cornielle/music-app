#!/bin/bash

echo "🧪 Probando búsquedas en el API..."
echo ""

echo "1. Búsqueda: C major scale"
curl -X POST http://localhost:8000/api/search \
  -H "Content-Type: application/json" \
  -d '{"query": "C major scale"}' | jq '.'

echo ""
echo "---"
echo ""

echo "2. Búsqueda: I-V-vi-IV progression"
curl -X POST http://localhost:8000/api/search \
  -H "Content-Type: application/json" \
  -d '{"query": "I-V-vi-IV progression"}' | jq '.'

echo ""
echo "---"
echo ""

echo "3. Búsqueda: jazz progression"
curl -X POST http://localhost:8000/api/search \
  -H "Content-Type: application/json" \
  -d '{"query": "jazz progression"}' | jq '.'

echo ""
echo "✅ Pruebas completadas"

