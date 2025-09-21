import os
import json
import hashlib
import re
from typing import List, Dict, Any, Optional
from pathlib import Path
import requests
from bot import ChatBot

class SimpleRAGSystem:
    """Sistema RAG simplificado usando solo Ollama para embeddings"""
    
    def __init__(self, ollama_host: str = "http://localhost:11434"):
        self.ollama_host = ollama_host
        self.documents = []
        self.embeddings = []
        
    def add_document(self, file_path: str, metadata: Dict[str, Any] = None) -> bool:
        """Agrega un documento al sistema"""
        try:
            # Leer el archivo
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Crear documento
            doc = {
                'id': len(self.documents),
                'file_path': file_path,
                'file_name': Path(file_path).name,
                'content': content,
                'metadata': metadata or {}
            }
            
            self.documents.append(doc)
            print(f"✅ Documento agregado: {doc['file_name']}")
            return True
            
        except Exception as e:
            print(f"❌ Error agregando documento {file_path}: {e}")
            return False
    
    def add_documents_from_folder(self, folder_path: str, metadata: Dict[str, Any] = None) -> Dict[str, bool]:
        """Agrega todos los documentos de una carpeta"""
        results = {}
        folder_path = Path(folder_path)
        
        if not folder_path.exists():
            print(f"❌ Carpeta no encontrada: {folder_path}")
            return results
        
        for file_path in folder_path.rglob("*"):
            if file_path.is_file() and file_path.suffix.lower() in {'.txt', '.md'}:
                results[str(file_path)] = self.add_document(str(file_path), metadata)
        
        return results
    
    def search_documents(self, query: str, n_results: int = 5) -> List[Dict[str, Any]]:
        """Busca documentos usando búsqueda de texto inteligente"""
        if not self.documents:
            return []
        
        # Limpiar y normalizar la consulta
        query_clean = re.sub(r'[^\w\s]', ' ', query.lower())
        query_words = [word for word in query_clean.split() if len(word) > 2]
        
        results = []
        
        for doc in self.documents:
            content_lower = doc['content'].lower()
            score = 0
            
            # Búsqueda por palabras exactas
            for word in query_words:
                score += content_lower.count(word) * 2
            
            # Búsqueda por frases completas
            if query_clean in content_lower:
                score += 10
            
            # Búsqueda por palabras parciales
            for word in query_words:
                if len(word) > 3:
                    partial_matches = sum(1 for doc_word in content_lower.split() 
                                       if word in doc_word or doc_word in word)
                    score += partial_matches
            
            # Bonus por coincidencia en título o nombre de archivo
            file_name_lower = doc['file_name'].lower()
            for word in query_words:
                if word in file_name_lower:
                    score += 5
            
            if score > 0:
                # Encontrar el contexto más relevante
                best_context = self._find_best_context(doc['content'], query_words)
                
                results.append({
                    'document': doc,
                    'score': score,
                    'content': best_context,
                    'relevance': min(score / 10, 1.0)  # Normalizar relevancia 0-1
                })
        
        # Ordenar por score y devolver los mejores
        results.sort(key=lambda x: x['score'], reverse=True)
        return results[:n_results]
    
    def _find_best_context(self, content: str, query_words: List[str], context_length: int = 500) -> str:
        """Encuentra el contexto más relevante en el contenido"""
        if len(content) <= context_length:
            return content
        
        content_lower = content.lower()
        best_start = 0
        best_score = 0
        
        # Buscar la mejor ventana de contexto
        for i in range(0, len(content) - context_length, 50):
            window = content[i:i + context_length].lower()
            score = sum(window.count(word) for word in query_words)
            
            if score > best_score:
                best_score = score
                best_start = i
        
        context = content[best_start:best_start + context_length]
        
        # Asegurar que el contexto comience y termine en palabras completas
        if best_start > 0:
            first_space = context.find(' ')
            if first_space > 0:
                context = context[first_space + 1:]
        
        if len(context) == context_length:
            last_space = context.rfind(' ')
            if last_space > 0:
                context = context[:last_space]
        
        return context + "..." if len(context) < len(content) else context
    
    def get_context_for_query(self, query: str, max_context_length: int = 3000) -> str:
        """Obtiene contexto relevante para una consulta"""
        results = self.search_documents(query, n_results=3)
        
        if not results:
            return ""
        
        context_parts = []
        current_length = 0
        
        for result in results:
            if current_length + len(result['content']) > max_context_length:
                break
            
            context_parts.append(f"**Fuente: {result['document']['file_name']}**\n{result['content']}\n")
            current_length += len(result['content'])
        
        return "\n".join(context_parts)
    
    def get_document_stats(self) -> Dict[str, Any]:
        """Obtiene estadísticas de la base de conocimientos"""
        return {
            'total_documents': len(self.documents),
            'files': [doc['file_name'] for doc in self.documents]
        }

class SimpleRAGChatBot(ChatBot):
    """ChatBot extendido con capacidades RAG simples"""
    
    def __init__(self, ollama_host: str = None, model: str = "llama2", rag_system: SimpleRAGSystem = None):
        super().__init__(ollama_host, model)
        self.rag_system = rag_system or SimpleRAGSystem(ollama_host)
    
    def get_response_with_rag(self, user_message: str, temperature: float = 0.7, max_tokens: int = 1000) -> str:
        """Obtiene respuesta usando RAG simple"""
        try:
            # Buscar contexto relevante
            context = self.rag_system.get_context_for_query(user_message)
            
            if context:
                # Crear prompt con contexto
                rag_prompt = f"""Basándote en la siguiente documentación de la organización, responde la pregunta del usuario de manera precisa y útil. Si la información no está en la documentación, indícalo claramente.

DOCUMENTACIÓN:
{context}

PREGUNTA: {user_message}

RESPUESTA:"""
                
                # Agregar prompt al historial
                self.add_user_message(rag_prompt)
            else:
                # Sin contexto, usar mensaje normal
                self.add_user_message(user_message)
            
            # Obtener respuesta del modelo
            response = self.get_response(user_message, temperature, max_tokens)
            
            # Agregar información sobre las fuentes si hay contexto
            if context:
                sources = self.rag_system.search_documents(user_message, n_results=3)
                if sources:
                    source_info = "\n\n**Fuentes consultadas:**\n"
                    for i, source in enumerate(sources, 1):
                        relevance = f"{source['relevance']:.2f}" if 'relevance' in source else f"{source['score']}"
                        source_info += f"{i}. {source['document']['file_name']} (relevancia: {relevance})\n"
                    response += source_info
            
            return response
            
        except Exception as e:
            error_msg = f"Error en RAG: {str(e)}"
            print(error_msg)
            return error_msg

# Funciones de utilidad
def create_simple_rag_bot(ollama_host: str = None, model: str = "llama2") -> SimpleRAGChatBot:
    """Crea un bot con capacidades RAG simples"""
    rag_system = SimpleRAGSystem(ollama_host)
    return SimpleRAGChatBot(ollama_host, model, rag_system)

def load_documents_to_simple_rag(rag_system: SimpleRAGSystem, documents_folder: str, metadata: Dict[str, Any] = None) -> Dict[str, bool]:
    """Carga documentos en el sistema RAG simple"""
    return rag_system.add_documents_from_folder(documents_folder, metadata)
