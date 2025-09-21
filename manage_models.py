#!/usr/bin/env python3
"""
Script para gestionar modelos de Ollama
"""

import requests
import json
import sys
import time

OLLAMA_HOST = "http://localhost:11434"

def check_ollama_connection():
    """Verifica la conexión con Ollama"""
    try:
        response = requests.get(f"{OLLAMA_HOST}/api/tags", timeout=5)
        return response.status_code == 200
    except:
        return False

def list_models():
    """Lista los modelos disponibles"""
    try:
        response = requests.get(f"{OLLAMA_HOST}/api/tags")
        if response.status_code == 200:
            data = response.json()
            models = data.get("models", [])
            
            if not models:
                print("📋 No hay modelos instalados")
                return []
            
            print("📋 Modelos disponibles:")
            print("=" * 50)
            for model in models:
                name = model.get("name", "Unknown")
                size = model.get("size", 0)
                size_gb = size / (1024**3) if size > 0 else 0
                modified = model.get("modified_at", "Unknown")
                
                print(f"🤖 {name}")
                print(f"   Tamaño: {size_gb:.1f} GB")
                print(f"   Modificado: {modified}")
                print()
            
            return models
        else:
            print(f"❌ Error: {response.status_code}")
            return []
    except Exception as e:
        print(f"❌ Error: {e}")
        return []

def pull_model(model_name):
    """Descarga un modelo"""
    print(f"📥 Descargando modelo: {model_name}")
    print("⏳ Esto puede tomar varios minutos...")
    
    try:
        response = requests.post(
            f"{OLLAMA_HOST}/api/pull",
            json={"name": model_name},
            stream=True
        )
        
        if response.status_code == 200:
            for line in response.iter_lines():
                if line:
                    try:
                        data = json.loads(line.decode('utf-8'))
                        status = data.get("status", "")
                        if "pulling" in status:
                            print(f"📥 {status}")
                        elif "success" in status:
                            print(f"✅ {status}")
                            return True
                        elif "error" in status:
                            print(f"❌ {status}")
                            return False
                    except:
                        continue
        else:
            print(f"❌ Error: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def remove_model(model_name):
    """Elimina un modelo"""
    try:
        response = requests.delete(f"{OLLAMA_HOST}/api/delete", json={"name": model_name})
        if response.status_code == 200:
            print(f"✅ Modelo {model_name} eliminado correctamente")
            return True
        else:
            print(f"❌ Error: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def show_recommended_models():
    """Muestra modelos recomendados"""
    recommended = {
        "llama2": "Modelo generalista de Meta, bueno para conversación",
        "codellama": "Especializado en programación y código",
        "mistral": "Modelo eficiente y rápido",
        "phi": "Modelo compacto de Microsoft",
        "gemma": "Modelo de Google, bueno para tareas generales"
    }
    
    print("🌟 Modelos recomendados:")
    print("=" * 50)
    for model, description in recommended.items():
        print(f"🤖 {model}")
        print(f"   {description}")
        print()

def main():
    print("🤖 Gestor de Modelos Ollama")
    print("=" * 30)
    
    if not check_ollama_connection():
        print("❌ Error: No se puede conectar con Ollama")
        print("Asegúrate de que Ollama esté ejecutándose en http://localhost:11434")
        sys.exit(1)
    
    print("✅ Conexión con Ollama establecida")
    print()
    
    while True:
        print("📋 Opciones disponibles:")
        print("1. Listar modelos instalados")
        print("2. Descargar modelo")
        print("3. Eliminar modelo")
        print("4. Ver modelos recomendados")
        print("5. Salir")
        print()
        
        choice = input("Selecciona una opción (1-5): ").strip()
        
        if choice == "1":
            list_models()
        elif choice == "2":
            model_name = input("Nombre del modelo a descargar: ").strip()
            if model_name:
                pull_model(model_name)
        elif choice == "3":
            models = list_models()
            if models:
                model_name = input("Nombre del modelo a eliminar: ").strip()
                if model_name:
                    confirm = input(f"¿Estás seguro de eliminar {model_name}? (y/N): ").strip().lower()
                    if confirm == 'y':
                        remove_model(model_name)
        elif choice == "4":
            show_recommended_models()
        elif choice == "5":
            print("👋 ¡Hasta luego!")
            break
        else:
            print("❌ Opción no válida")
        
        print("\n" + "="*50 + "\n")

if __name__ == "__main__":
    main()
