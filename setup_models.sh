#!/bin/bash

# Script para configurar modelos de Ollama
echo "🤖 Configurando modelos de Ollama para el ChatBot"
echo "=================================================="

# Verificar que Docker esté ejecutándose
if ! docker info > /dev/null 2>&1; then
    echo "❌ Error: Docker no está ejecutándose"
    echo "Por favor, inicia Docker Desktop y vuelve a ejecutar este script"
    exit 1
fi

# Verificar que docker-compose esté disponible
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Error: docker-compose no está instalado"
    echo "Instala docker-compose y vuelve a ejecutar este script"
    exit 1
fi

echo "✅ Docker está ejecutándose"

# Crear directorio para conversaciones
mkdir -p conversations

# Iniciar servicios
echo "🚀 Iniciando servicios..."
docker-compose up -d ollama

# Esperar a que Ollama esté listo
echo "⏳ Esperando que Ollama esté listo..."
sleep 15

# Verificar que Ollama esté funcionando
echo "🔍 Verificando conexión con Ollama..."
if curl -s http://localhost:11434/api/tags > /dev/null; then
    echo "✅ Ollama está funcionando correctamente"
else
    echo "❌ Error: No se puede conectar con Ollama"
    echo "Verifica los logs con: docker-compose logs ollama"
    exit 1
fi

# Descargar modelos
echo "📥 Descargando modelos de Ollama..."

# Lista de modelos recomendados
models=("llama2" "codellama" "mistral" "phi")

for model in "${models[@]}"; do
    echo "Descargando $model..."
    docker exec chatbot-ollama ollama pull $model
    if [ $? -eq 0 ]; then
        echo "✅ $model descargado correctamente"
    else
        echo "⚠️ Error descargando $model (continuando...)"
    fi
done

# Mostrar modelos disponibles
echo "📋 Modelos disponibles:"
docker exec chatbot-ollama ollama list

# Iniciar la aplicación
echo "🚀 Iniciando la aplicación ChatBot..."
docker-compose up -d chatbot-app

echo ""
echo "🎉 ¡Configuración completada!"
echo "=================================================="
echo "🌐 Aplicación web: http://localhost:8501"
echo "🤖 Ollama API: http://localhost:11434"
echo ""
echo "📝 Comandos útiles:"
echo "  Ver logs: docker-compose logs -f"
echo "  Parar servicios: docker-compose down"
echo "  Reiniciar: docker-compose restart"
echo "  Ver modelos: docker exec chatbot-ollama ollama list"
echo ""
echo "¡Disfruta chateando con tu bot! 🤖✨"
