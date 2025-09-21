#!/usr/bin/env python3
"""
Ejemplo de uso del ChatBot sin interfaz web
"""

from bot import create_bot
import os

def main():
    print("🤖 Ejemplo de uso del ChatBot")
    print("=" * 40)
    
    # Verificar API key
    if not os.getenv("OPENAI_API_KEY"):
        print("❌ Error: OPENAI_API_KEY no configurada")
        print("Crea un archivo .env con tu API key de OpenAI")
        return
    
    # Crear bot con prompt personalizado
    system_prompt = """
    Eres un asistente de programación especializado en Python. 
    Ayudas a los desarrolladores con código, debugging y mejores prácticas.
    Responde de manera técnica pero clara.
    """
    
    bot = create_bot(system_prompt)
    
    print("✅ Bot inicializado correctamente")
    print("Escribe 'salir' para terminar la conversación")
    print("-" * 40)
    
    while True:
        # Obtener input del usuario
        user_input = input("\n👤 Tú: ").strip()
        
        if user_input.lower() in ['salir', 'exit', 'quit']:
            print("👋 ¡Hasta luego!")
            break
        
        if not user_input:
            continue
        
        # Obtener respuesta del bot
        print("🤖 Bot: ", end="", flush=True)
        try:
            response = bot.get_response(user_input)
            print(response)
        except Exception as e:
            print(f"❌ Error: {str(e)}")
    
    # Mostrar estadísticas
    history = bot.get_history()
    print(f"\n📊 Estadísticas de la conversación:")
    print(f"   Total de mensajes: {len(history)}")
    print(f"   Mensajes del usuario: {len([m for m in history if m['role'] == 'user'])}")
    print(f"   Respuestas del bot: {len([m for m in history if m['role'] == 'assistant'])}")

if __name__ == "__main__":
    main()
