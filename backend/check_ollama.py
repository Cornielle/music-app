#!/usr/bin/env python3

import httpx
import sys

def check_ollama():
    print("🔍 Verificando conexión con Ollama...")
    print("")
    
    try:
        with httpx.Client(timeout=5.0) as client:
            print("1. Verificando endpoint /api/tags...")
            response = client.get("http://localhost:11434/api/tags")
            if response.status_code == 200:
                print("   ✅ Ollama está corriendo")
                models = response.json().get("models", [])
                if models:
                    print(f"   📦 Modelos disponibles: {len(models)}")
                    for model in models[:5]:
                        print(f"      - {model.get('name', 'unknown')}")
                else:
                    print("   ⚠️  No hay modelos instalados")
            else:
                print(f"   ❌ Error: {response.status_code}")
                return False
    except httpx.ConnectError:
        print("   ❌ No se puede conectar a Ollama")
        print("   💡 Solución: Ejecuta 'ollama serve' en otra terminal")
        return False
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False
    
    print("")
    try:
        with httpx.Client(timeout=10.0) as client:
            print("2. Verificando endpoint /api/generate...")
            test_response = client.post(
                "http://localhost:11434/api/generate",
                json={
                    "model": "mistral",
                    "prompt": "test",
                    "stream": False
                },
                timeout=10.0
            )
            if test_response.status_code == 200:
                print("   ✅ Endpoint /api/generate funciona")
                data = test_response.json()
                if "response" in data:
                    print("   ✅ Respuesta contiene campo 'response'")
                    return True
                else:
                    print("   ⚠️  Respuesta no tiene campo 'response'")
                    print(f"   Campos disponibles: {list(data.keys())}")
                    return False
            else:
                print(f"   ❌ Error {test_response.status_code}")
                print(f"   Respuesta: {test_response.text[:200]}")
                return False
    except httpx.ConnectError:
        print("   ❌ No se puede conectar")
        return False
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False

if __name__ == "__main__":
    success = check_ollama()
    print("")
    if success:
        print("✅ Ollama está configurado correctamente")
        sys.exit(0)
    else:
        print("❌ Hay problemas con Ollama")
        print("")
        print("📋 Pasos para solucionar:")
        print("1. Asegúrate de que Ollama esté instalado")
        print("2. Inicia Ollama: ollama serve")
        print("3. Verifica que tengas un modelo: ollama list")
        print("4. Si no tienes modelos: ollama pull mistral")
        sys.exit(1)

