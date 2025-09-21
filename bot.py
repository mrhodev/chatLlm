import os
import requests
from dotenv import load_dotenv
from typing import List, Dict, Any
import json

# Cargar variables de entorno
load_dotenv()

class ChatBot:
    def __init__(self, ollama_host: str = None, model: str = "llama2"):
        """
        Inicializa el bot de chat con Ollama
        
        Args:
            ollama_host: URL del servidor Ollama (opcional, se puede obtener de .env)
            model: Modelo de Ollama a usar
        """
        self.ollama_host = ollama_host or os.getenv("OLLAMA_HOST", "http://localhost:11434")
        self.model = model
        self.conversation_history = []
        
        # Verificar que Ollama esté disponible
        self._check_ollama_connection()
        
    def add_system_message(self, message: str):
        """Agrega un mensaje del sistema al historial"""
        self.conversation_history.append({
            "role": "system",
            "content": message
        })
    
    def add_user_message(self, message: str):
        """Agrega un mensaje del usuario al historial"""
        self.conversation_history.append({
            "role": "user",
            "content": message
        })
    
    def add_assistant_message(self, message: str):
        """Agrega un mensaje del asistente al historial"""
        self.conversation_history.append({
            "role": "assistant",
            "content": message
        })
    
    def _check_ollama_connection(self):
        """Verifica que Ollama esté disponible"""
        try:
            response = requests.get(f"{self.ollama_host}/api/tags", timeout=5)
            if response.status_code == 200:
                print("✅ Conexión con Ollama establecida")
            else:
                print("⚠️ Ollama no responde correctamente")
        except Exception as e:
            print(f"❌ Error conectando con Ollama: {str(e)}")
            print(f"Verifica que Ollama esté ejecutándose en {self.ollama_host}")
    
    def get_response(self, user_message: str, temperature: float = 0.7, max_tokens: int = 1000) -> str:
        """
        Obtiene una respuesta del modelo LLM de Ollama
        
        Args:
            user_message: Mensaje del usuario
            temperature: Controla la creatividad (0.0-1.0)
            max_tokens: Máximo número de tokens en la respuesta
            
        Returns:
            Respuesta del modelo
        """
        try:
            # Agregar mensaje del usuario al historial
            self.add_user_message(user_message)
            
            # Preparar el prompt para Ollama
            prompt = self._format_prompt_for_ollama()
            
            # Crear la solicitud a Ollama
            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": temperature,
                    "num_predict": max_tokens
                }
            }
            
            response = requests.post(
                f"{self.ollama_host}/api/generate",
                json=payload,
                timeout=60
            )
            
            if response.status_code == 200:
                result = response.json()
                assistant_message = result.get("response", "No se pudo obtener respuesta")
                
                # Agregar respuesta del asistente al historial
                self.add_assistant_message(assistant_message)
                
                return assistant_message
            else:
                error_msg = f"Error de Ollama: {response.status_code} - {response.text}"
                print(error_msg)
                return error_msg
            
        except Exception as e:
            error_msg = f"Error al obtener respuesta: {str(e)}"
            print(error_msg)
            return error_msg
    
    def _format_prompt_for_ollama(self) -> str:
        """Formatea el historial de conversación para Ollama"""
        prompt_parts = []
        
        for message in self.conversation_history:
            role = message["role"]
            content = message["content"]
            
            if role == "system":
                prompt_parts.append(f"System: {content}")
            elif role == "user":
                prompt_parts.append(f"Human: {content}")
            elif role == "assistant":
                prompt_parts.append(f"Assistant: {content}")
        
        # Agregar prompt para la siguiente respuesta
        prompt_parts.append("Assistant:")
        
        return "\n\n".join(prompt_parts)
    
    def clear_history(self):
        """Limpia el historial de conversación"""
        self.conversation_history = []
    
    def get_history(self) -> List[Dict[str, str]]:
        """Retorna el historial de conversación"""
        return self.conversation_history.copy()
    
    def save_conversation(self, filename: str):
        """Guarda la conversación en un archivo JSON"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.conversation_history, f, ensure_ascii=False, indent=2)
    
    def load_conversation(self, filename: str):
        """Carga una conversación desde un archivo JSON"""
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                self.conversation_history = json.load(f)
        except FileNotFoundError:
            print(f"Archivo {filename} no encontrado")
        except json.JSONDecodeError:
            print(f"Error al decodificar el archivo {filename}")

# Función de utilidad para crear una instancia del bot
def create_bot(system_prompt: str = None, model: str = "llama2") -> ChatBot:
    """
    Crea una instancia del bot con un prompt del sistema opcional
    
    Args:
        system_prompt: Prompt inicial del sistema para configurar el comportamiento del bot
        model: Modelo de Ollama a usar
        
    Returns:
        Instancia de ChatBot configurada
    """
    bot = ChatBot(model=model)
    
    if system_prompt:
        bot.add_system_message(system_prompt)
    
    return bot
