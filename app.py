import streamlit as st
from streamlit_chat import message
import os
import requests
from bot import create_bot, ChatBot
from rag_simple import create_simple_rag_bot, SimpleRAGSystem, load_documents_to_simple_rag
import json
from datetime import datetime
import tempfile
from pathlib import Path

# Configuración de la página
st.set_page_config(
    page_title="🤖 Chat Bot LLM",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS personalizado
st.markdown("""
<style>
    .main-header {
        text-align: center;
        padding: 1rem 0;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    .chat-container {
        background-color: #f8f9fa;
        border-radius: 10px;
        padding: 1rem;
        margin: 1rem 0;
    }
    .stButton > button {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 20px;
        padding: 0.5rem 1rem;
    }
    .stTextInput > div > div > input {
        border-radius: 20px;
    }
</style>
""", unsafe_allow_html=True)

def initialize_session_state():
    """Inicializa el estado de la sesión"""
    if 'bot' not in st.session_state:
        st.session_state.bot = None
    if 'messages' not in st.session_state:
        st.session_state.messages = []
    if 'conversation_history' not in st.session_state:
        st.session_state.conversation_history = []
    if 'rag_enabled' not in st.session_state:
        st.session_state.rag_enabled = False
    if 'rag_system' not in st.session_state:
        st.session_state.rag_system = None
    if 'knowledge_base_stats' not in st.session_state:
        st.session_state.knowledge_base_stats = None

def create_bot_instance(system_prompt: str = None, model: str = "llama2", use_rag: bool = False):
    """Crea una instancia del bot"""
    try:
        if use_rag and st.session_state.rag_system:
            bot = create_simple_rag_bot(model=model)
            bot.rag_system = st.session_state.rag_system
            st.session_state.rag_enabled = True
        else:
            bot = create_bot(system_prompt, model)
            st.session_state.rag_enabled = False
        
        st.session_state.bot = bot
        st.success("✅ Bot inicializado correctamente")
        return bot
    except Exception as e:
        st.error(f"❌ Error al inicializar el bot: {str(e)}")
        return None

def initialize_rag_system():
    """Inicializa el sistema RAG"""
    try:
        if st.session_state.rag_system is None:
            st.session_state.rag_system = SimpleRAGSystem()
        return st.session_state.rag_system
    except Exception as e:
        st.error(f"❌ Error inicializando RAG: {str(e)}")
        return None

def upload_documents():
    """Maneja la carga de documentos"""
    uploaded_files = st.file_uploader(
        "Carga documentos de tu organización",
        type=['pdf', 'txt', 'docx', 'md'],
        accept_multiple_files=True,
        help="Formatos soportados: PDF, TXT, DOCX, MD"
    )
    
    if uploaded_files:
        rag_system = initialize_rag_system()
        if not rag_system:
            return
        
        # Crear directorio temporal para los archivos
        temp_dir = Path("./temp_uploads")
        temp_dir.mkdir(exist_ok=True)
        
        success_count = 0
        total_files = len(uploaded_files)
        
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        for i, uploaded_file in enumerate(uploaded_files):
            try:
                # Guardar archivo temporalmente
                file_path = temp_dir / uploaded_file.name
                with open(file_path, "wb") as f:
                    f.write(uploaded_file.getbuffer())
                
                # Procesar documento
                success = rag_system.add_document(str(file_path), {
                    'uploaded_by': 'user',
                    'upload_date': datetime.now().isoformat()
                })
                
                if success:
                    success_count += 1
                
                # Limpiar archivo temporal
                file_path.unlink()
                
                # Actualizar progreso
                progress_bar.progress((i + 1) / total_files)
                status_text.text(f"Procesando {i + 1}/{total_files}: {uploaded_file.name}")
                
            except Exception as e:
                st.error(f"Error procesando {uploaded_file.name}: {str(e)}")
        
        # Limpiar directorio temporal
        temp_dir.rmdir()
        
        # Mostrar resultados
        if success_count > 0:
            st.success(f"✅ {success_count}/{total_files} documentos procesados correctamente")
            update_knowledge_base_stats()
        else:
            st.error("❌ No se pudieron procesar los documentos")
        
        progress_bar.empty()
        status_text.empty()

def update_knowledge_base_stats():
    """Actualiza las estadísticas de la base de conocimientos"""
    if st.session_state.rag_system:
        st.session_state.knowledge_base_stats = st.session_state.rag_system.get_document_stats()

def search_documents(query: str, n_results: int = 5):
    """Busca documentos en la base de conocimientos"""
    if st.session_state.rag_system:
        return st.session_state.rag_system.search_documents(query, n_results)
    return []

def display_chat_history():
    """Muestra el historial de chat"""
    if st.session_state.messages:
        for i, msg in enumerate(st.session_state.messages):
            if msg["role"] == "user":
                message(msg["content"], is_user=True, key=f"user_{i}")
            else:
                message(msg["content"], is_user=False, key=f"assistant_{i}")

def main():
    # Inicializar estado
    initialize_session_state()
    
    # Header principal
    st.markdown("""
    <div class="main-header">
        <h1>🤖 Chat Bot con LLM</h1>
        <p>Conecta con modelos de lenguaje avanzados para conversaciones inteligentes</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar para configuración
    with st.sidebar:
        st.header("⚙️ Configuración")
        
        # Verificar conexión con Ollama
        ollama_host = os.getenv("OLLAMA_HOST", "http://localhost:11434")
        try:
            response = requests.get(f"{ollama_host}/api/tags", timeout=5)
            if response.status_code == 200:
                st.success("✅ Ollama conectado")
                models_data = response.json()
                available_models = [model["name"] for model in models_data.get("models", [])]
            else:
                st.error("⚠️ Ollama no responde correctamente")
                available_models = ["llama2", "codellama", "mistral"]
        except:
            st.error("⚠️ No se puede conectar con Ollama")
            st.info("Asegúrate de que Ollama esté ejecutándose")
            available_models = ["llama2", "codellama", "mistral"]
        
        # Configuración del modelo
        st.subheader("🤖 Modelo")
        if available_models:
            model_options = {model: model for model in available_models}
            selected_model = st.selectbox("Selecciona el modelo:", list(model_options.keys()))
        else:
            st.warning("No hay modelos disponibles")
            selected_model = "llama2"
        
        # Configuración de parámetros
        st.subheader("🎛️ Parámetros")
        temperature = st.slider("Temperatura (creatividad)", 0.0, 1.0, 0.7, 0.1)
        max_tokens = st.slider("Máximo de tokens", 100, 2000, 1000, 50)
        
        # Prompt del sistema
        st.subheader("📝 Prompt del Sistema")
        system_prompt = st.text_area(
            "Personaliza el comportamiento del bot:",
            value="Eres un asistente útil y amigable. Responde de manera clara y concisa.",
            height=100
        )
        
        # Configuración RAG
        st.subheader("📚 Base de Conocimientos")
        use_rag = st.checkbox("Usar RAG (Respuestas basadas en documentos)", value=st.session_state.rag_enabled)
        
        if use_rag:
            # Inicializar RAG si no está inicializado
            if st.session_state.rag_system is None:
                initialize_rag_system()
            
            # Mostrar estadísticas de la base de conocimientos
            if st.session_state.knowledge_base_stats:
                stats = st.session_state.knowledge_base_stats
                # Adaptar a la estructura del sistema RAG simplificado
                total_docs = stats.get('total_documents', stats.get('total_chunks', 0))
                files = stats.get('files', [])
                unique_files = len(files) if files else stats.get('unique_files', 0)
                
                st.info(f"📊 **Base de conocimientos:**\n- {total_docs} documentos\n- {unique_files} archivos")
                
                if files:
                    with st.expander("Ver archivos cargados"):
                        for file in files:
                            st.write(f"📄 {file}")
            else:
                st.warning("No hay documentos en la base de conocimientos")
        
        # Botones de control
        st.subheader("🔄 Control")
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("🚀 Inicializar Bot"):
                bot = create_bot_instance(system_prompt, selected_model, use_rag)
                if bot:
                    mode = "con RAG" if use_rag else "normal"
                    st.success(f"Bot inicializado con modelo: {selected_model} ({mode})")
        
        with col2:
            if st.button("🗑️ Limpiar Chat"):
                st.session_state.messages = []
                if st.session_state.bot:
                    st.session_state.bot.clear_history()
                st.rerun()
        
        # Carga de documentos
        if use_rag:
            st.subheader("📁 Cargar Documentos")
            upload_documents()
            
            # Búsqueda en documentos
            st.subheader("🔍 Buscar en Documentos")
            search_query = st.text_input("Buscar en la base de conocimientos:", placeholder="Escribe tu consulta...")
            if search_query and st.button("🔍 Buscar"):
                results = search_documents(search_query)
                if results:
                    st.write("**Resultados encontrados:**")
                    for i, result in enumerate(results, 1):
                        with st.expander(f"{i}. {result['metadata']['file_name']} (relevancia: {result['similarity']:.2f})"):
                            st.write(result['text'][:500] + "..." if len(result['text']) > 500 else result['text'])
                else:
                    st.info("No se encontraron resultados relevantes")
        
        # Guardar/Cargar conversación
        st.subheader("💾 Conversación")
        if st.button("💾 Guardar Chat"):
            if st.session_state.messages:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"conversation_{timestamp}.json"
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(st.session_state.messages, f, ensure_ascii=False, indent=2)
                st.success(f"Conversación guardada como {filename}")
        
        if st.button("📂 Cargar Chat"):
            uploaded_file = st.file_uploader("Selecciona archivo JSON", type="json")
            if uploaded_file:
                try:
                    data = json.load(uploaded_file)
                    st.session_state.messages = data
                    st.success("Conversación cargada correctamente")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error al cargar: {str(e)}")
    
    # Área principal de chat
    st.subheader("💬 Conversación")
    
    # Mostrar historial de chat
    display_chat_history()
    
    # Input del usuario
    user_input = st.text_input(
        "Escribe tu mensaje aquí:",
        placeholder="¿En qué puedo ayudarte?",
        key="user_input"
    )
    
    # Botón de envío
    col1, col2, col3 = st.columns([1, 1, 4])
    with col1:
        send_button = st.button("📤 Enviar", type="primary")
    with col2:
        clear_button = st.button("🗑️ Limpiar")
    
    # Procesar envío
    if send_button and user_input and st.session_state.bot:
        # Agregar mensaje del usuario
        st.session_state.messages.append({"role": "user", "content": user_input})
        
        # Mostrar indicador de carga
        with st.spinner("🤔 Pensando..."):
            # Obtener respuesta del bot (con RAG si está habilitado)
            if st.session_state.rag_enabled and hasattr(st.session_state.bot, 'get_response_with_rag'):
                response = st.session_state.bot.get_response_with_rag(
                    user_input, 
                    temperature=temperature, 
                    max_tokens=max_tokens
                )
            else:
                response = st.session_state.bot.get_response(
                    user_input, 
                    temperature=temperature, 
                    max_tokens=max_tokens
                )
        
        # Agregar respuesta del asistente
        st.session_state.messages.append({"role": "assistant", "content": response})
        
        # Recargar la página para limpiar el input
        st.rerun()
    
    # Procesar limpieza
    if clear_button:
        st.session_state.messages = []
        if st.session_state.bot:
            st.session_state.bot.clear_history()
        st.rerun()
    
    # Información adicional
    if st.session_state.messages:
        st.info(f"💬 Total de mensajes: {len(st.session_state.messages)}")
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666; padding: 1rem;">
        <p>🤖 Chat Bot LLM - Desarrollado con Streamlit y OpenAI</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
