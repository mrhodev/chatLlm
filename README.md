# 🤖 Chat Bot LLM con Docker

Un bot de chat inteligente que utiliza modelos de lenguaje avanzados (LLM) locales con Ollama. Incluye una interfaz web moderna con Streamlit, todo ejecutándose en contenedores Docker para máxima portabilidad.

## ✨ Características

- 🐳 **Dockerizado**: Ejecuta en contenedores para fácil despliegue
- 🤖 **Ollama Local**: Modelos LLM gratuitos y locales (Llama2, CodeLlama, Mistral, etc.)
- 📚 **RAG (Retrieval-Augmented Generation)**: Entrena el bot con documentación de tu organización
- 🔍 **Búsqueda Semántica**: Encuentra información relevante en documentos
- 📄 **Procesamiento de Documentos**: Soporta PDF, DOCX, TXT, MD
- 🌐 **Interfaz Web Moderna**: Interfaz intuitiva construida con Streamlit
- 💬 **Historial de Conversación**: Mantiene el contexto de la conversación
- ⚙️ **Configuración Flexible**: Ajusta temperatura, tokens y prompts del sistema
- 💾 **Guardar/Cargar**: Exporta e importa conversaciones en formato JSON
- 🎨 **Diseño Responsivo**: Interfaz adaptada para diferentes dispositivos
- 🚀 **Fácil Configuración**: Scripts automatizados para configuración

## 🚀 Instalación

### Prerrequisitos
- Docker y Docker Compose instalados
- Al menos 8GB de RAM disponible
- 10GB de espacio libre en disco

### 1. Clonar el repositorio
```bash
git clone <tu-repositorio>
cd chatLlm
```

### 2. Configuración automática (Recomendado)
```bash
# Ejecutar script de configuración
./setup_models.sh
```

### 3. Configuración manual
```bash
# Iniciar servicios
docker-compose up -d

# Descargar modelos (opcional)
docker exec chatbot-ollama ollama pull llama2
docker exec chatbot-ollama ollama pull codellama
docker exec chatbot-ollama ollama pull mistral
```

## 🎯 Uso

### Interfaz Web
Una vez que los contenedores estén ejecutándose, abre tu navegador en:
```
http://localhost:8501
```

### Gestión de Modelos
```bash
# Ver modelos disponibles
docker exec chatbot-ollama ollama list

# Descargar nuevo modelo
docker exec chatbot-ollama ollama pull <nombre_modelo>

# Usar el gestor de modelos
python3 manage_models.py
```

### Uso Programático
```python
from bot import create_bot
from rag_system import create_rag_bot

# Bot normal
bot = create_bot("Eres un asistente útil y amigable", "llama2")
response = bot.get_response("Hola, ¿cómo estás?")
print(response)

# Bot con RAG
rag_bot = create_rag_bot("llama2")
response = rag_bot.get_response_with_rag("¿Cuáles son las políticas de vacaciones?")
print(response)
```

### Entrenar con Documentos de tu Organización

#### 1. Cargar Documentos desde la Interfaz Web
1. Activa la opción "Usar RAG" en la sidebar
2. Sube tus documentos (PDF, DOCX, TXT, MD)
3. El sistema procesará automáticamente los documentos
4. ¡Listo! El bot ahora puede responder basándose en tu documentación

#### 2. Cargar Documentos desde Línea de Comandos
```bash
# Cargar documentos de una carpeta
python3 load_documents.py /ruta/a/tus/documentos

# Ejemplo con documentos de muestra
python3 load_documents.py sample_docs/
```

#### 3. Usar el Script de Gestión
```python
from rag_system import RAGSystem

# Inicializar sistema RAG
rag = RAGSystem()

# Cargar un documento
rag.add_document("mi_documento.pdf")

# Cargar todos los documentos de una carpeta
rag.add_documents_from_folder("./documentos_empresa/")

# Buscar información
results = rag.search_documents("políticas de vacaciones")
print(results)
```

### Comandos Docker Útiles
```bash
# Ver logs
docker-compose logs -f

# Parar servicios
docker-compose down

# Reiniciar servicios
docker-compose restart

# Ver estado
docker-compose ps
```

## 📁 Estructura del Proyecto

```
chatLlm/
├── app.py                 # Aplicación principal de Streamlit
├── bot.py                 # Clase principal del ChatBot
├── ejemplo_uso.py         # Ejemplo de uso programático
├── manage_models.py       # Gestor de modelos Ollama
├── setup_models.sh        # Script de configuración automática
├── docker-compose.yml     # Configuración de contenedores
├── Dockerfile             # Imagen de la aplicación
├── requirements.txt       # Dependencias de Python
├── env_example.txt        # Ejemplo de variables de entorno
├── conversations/         # Directorio para guardar conversaciones
├── .gitignore            # Archivos a ignorar en Git
└── README.md             # Este archivo
```

## ⚙️ Configuración

### Variables de Entorno
- `OLLAMA_HOST`: URL del servidor Ollama (por defecto: http://ollama:11434)

### Parámetros del Modelo
- **Temperatura**: Controla la creatividad (0.0 = determinístico, 1.0 = muy creativo)
- **Max Tokens**: Límite máximo de tokens en la respuesta
- **Modelo**: Selecciona entre Llama2, CodeLlama, Mistral, etc.

### Modelos Disponibles
- **llama2**: Modelo generalista de Meta
- **codellama**: Especializado en programación
- **mistral**: Modelo eficiente y rápido
- **phi**: Modelo compacto de Microsoft
- **gemma**: Modelo de Google

### Prompt del Sistema
Personaliza el comportamiento del bot modificando el prompt del sistema en la interfaz web.

## 🔧 API del Bot

### Clase ChatBot

```python
from bot import ChatBot

# Inicializar
bot = ChatBot(ollama_host="http://localhost:11434", model="llama2")

# Métodos principales
bot.get_response("Mensaje del usuario")  # Obtener respuesta
bot.add_system_message("Prompt del sistema")  # Configurar comportamiento
bot.clear_history()  # Limpiar historial
bot.save_conversation("archivo.json")  # Guardar conversación
bot.load_conversation("archivo.json")  # Cargar conversación
```

## 🎨 Personalización

### Interfaz Web
- Modifica `app.py` para cambiar la apariencia
- Ajusta los estilos CSS en la sección `st.markdown`
- Agrega nuevas funcionalidades en la sidebar

### Comportamiento del Bot
- Cambia el prompt del sistema para diferentes personalidades
- Ajusta parámetros como temperatura y max_tokens
- Implementa funciones de pre/post procesamiento

## 📊 Funcionalidades Avanzadas

### Guardar Conversaciones
```python
# Guardar en archivo JSON
bot.save_conversation("mi_conversacion.json")

# Cargar conversación previa
bot.load_conversation("mi_conversacion.json")
```

### Historial de Conversación
```python
# Obtener historial completo
history = bot.get_history()
for message in history:
    print(f"{message['role']}: {message['content']}")
```

## 🛠️ Desarrollo

### Agregar Nuevas Funcionalidades
1. Modifica `bot.py` para nuevas capacidades del bot
2. Actualiza `app.py` para nuevas características de la interfaz
3. Agrega tests en un directorio `tests/`

### Estructura de Mensajes
```python
{
    "role": "user|assistant|system",
    "content": "Contenido del mensaje"
}
```

## 🐛 Solución de Problemas

### Error de Conexión con Ollama
```
Error: No se puede conectar con Ollama
```
**Solución**: 
```bash
# Verificar que Ollama esté ejecutándose
docker-compose ps

# Ver logs de Ollama
docker-compose logs ollama

# Reiniciar Ollama
docker-compose restart ollama
```

### Error de Memoria Insuficiente
```
Error: Out of memory
```
**Solución**: 
- Asegúrate de tener al menos 8GB de RAM disponible
- Cierra otras aplicaciones que consuman memoria
- Considera usar modelos más pequeños como `phi` o `gemma`

### Error de Modelo No Encontrado
```
Error: Model not found
```
**Solución**:
```bash
# Ver modelos disponibles
docker exec chatbot-ollama ollama list

# Descargar modelo específico
docker exec chatbot-ollama ollama pull llama2
```

### Error de Puerto en Uso
```
Error: Port 8501 already in use
```
**Solución**:
```bash
# Cambiar puerto en docker-compose.yml
# O parar la aplicación que usa el puerto
lsof -ti:8501 | xargs kill -9
```

### Problemas de Rendimiento
- **Respuestas lentas**: Los modelos grandes requieren más tiempo
- **Uso de GPU**: Descomenta la sección de GPU en docker-compose.yml si tienes NVIDIA GPU
- **Modelos más rápidos**: Usa `phi` o `gemma` para respuestas más rápidas

## 📝 Licencia

Este proyecto está bajo la Licencia MIT. Ver el archivo `LICENSE` para más detalles.

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Por favor:

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📞 Soporte

Si tienes problemas o preguntas:

1. Revisa la sección de solución de problemas
2. Abre un issue en GitHub
3. Contacta al desarrollador

---

¡Disfruta chateando con tu bot inteligente! 🤖✨
