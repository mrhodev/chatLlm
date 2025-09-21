#!/usr/bin/env python3
"""
Script para cargar documentos en el sistema RAG
"""

import os
import sys
from pathlib import Path
from rag_simple import SimpleRAGSystem, load_documents_to_simple_rag

def main():
    print("📚 Cargador de Documentos para RAG")
    print("=" * 40)
    
    # Verificar que Ollama esté disponible
    try:
        import requests
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        if response.status_code != 200:
            print("❌ Error: Ollama no está ejecutándose")
            print("Ejecuta: docker-compose up -d")
            return
    except:
        print("❌ Error: No se puede conectar con Ollama")
        return
    
    # Inicializar sistema RAG
    print("🔧 Inicializando sistema RAG...")
    rag_system = SimpleRAGSystem()
    
    # Obtener ruta de documentos
    if len(sys.argv) > 1:
        docs_folder = sys.argv[1]
    else:
        docs_folder = input("Ruta de la carpeta con documentos: ").strip()
    
    if not docs_folder:
        print("❌ Debe especificar una carpeta de documentos")
        return
    
    docs_path = Path(docs_folder)
    if not docs_path.exists():
        print(f"❌ La carpeta {docs_path} no existe")
        return
    
    print(f"📁 Cargando documentos desde: {docs_path}")
    
    # Cargar documentos
    print("⏳ Procesando documentos...")
    results = load_documents_to_simple_rag(rag_system, str(docs_path), {
        'loaded_by': 'script',
        'load_date': '2024-01-01'
    })
    
    # Mostrar resultados
    success_count = sum(1 for success in results.values() if success)
    total_count = len(results)
    
    print(f"\n📊 Resultados:")
    print(f"✅ Documentos procesados exitosamente: {success_count}")
    print(f"❌ Documentos con errores: {total_count - success_count}")
    print(f"📁 Total de archivos: {total_count}")
    
    if success_count > 0:
        print("\n📄 Archivos procesados:")
        for file_path, success in results.items():
            status = "✅" if success else "❌"
            print(f"  {status} {Path(file_path).name}")
    
    # Mostrar estadísticas de la base de conocimientos
    stats = rag_system.get_document_stats()
    print(f"\n📚 Base de conocimientos actualizada:")
    print(f"  - Documentos totales: {stats['total_documents']}")
    print(f"  - Archivos únicos: {len(stats['files'])}")
    
    print("\n🎉 ¡Carga completada!")
    print("Ahora puedes usar el bot con RAG habilitado en la interfaz web.")

if __name__ == "__main__":
    main()
