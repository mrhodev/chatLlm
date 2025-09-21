import os
import json
import hashlib
from typing import List, Dict, Any, Optional
from pathlib import Path
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
import PyPDF2
from docx import Document
import requests
from bot import ChatBot

class DocumentProcessor:
    """Procesador de documentos para extraer texto"""
    
    def __init__(self):
        self.supported_extensions = {'.pdf', '.txt', '.docx', '.md'}
    
    def extract_text_from_pdf(self, file_path: str) -> str:
        """Extrae texto de archivos PDF"""
        try:
            with open(file_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                text = ""
                for page in reader.pages:
                    text += page.extract_text() + "\n"
                return text
        except Exception as e:
            print(f"Error procesando PDF {file_path}: {e}")
            return ""
    
    def extract_text_from_docx(self, file_path: str) -> str:
        """Extrae texto de archivos DOCX"""
        try:
            doc = Document(file_path)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text
        except Exception as e:
            print(f"Error procesando DOCX {file_path}: {e}")
            return ""
    
    def extract_text_from_txt(self, file_path: str) -> str:
        """Extrae texto de archivos TXT"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read()
        except Exception as e:
            print(f"Error procesando TXT {file_path}: {e}")
            return ""
    
    def extract_text_from_md(self, file_path: str) -> str:
        """Extrae texto de archivos Markdown"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read()
        except Exception as e:
            print(f"Error procesando MD {file_path}: {e}")
            return ""
    
    def process_document(self, file_path: str) -> Dict[str, Any]:
        """Procesa un documento y extrae su contenido"""
        file_path = Path(file_path)
        
        if file_path.suffix.lower() not in self.supported_extensions:
            raise ValueError(f"Tipo de archivo no soportado: {file_path.suffix}")
        
        # Extraer texto según el tipo de archivo
        if file_path.suffix.lower() == '.pdf':
            text = self.extract_text_from_pdf(str(file_path))
        elif file_path.suffix.lower() == '.docx':
            text = self.extract_text_from_docx(str(file_path))
        elif file_path.suffix.lower() == '.txt':
            text = self.extract_text_from_txt(str(file_path))
        elif file_path.suffix.lower() == '.md':
            text = self.extract_text_from_md(str(file_path))
        else:
            text = ""
        
        return {
            'file_path': str(file_path),
            'file_name': file_path.name,
            'file_type': file_path.suffix.lower(),
            'text': text,
            'file_size': file_path.stat().st_size,
            'file_hash': hashlib.md5(text.encode()).hexdigest()
        }

class RAGSystem:
    """Sistema RAG para búsqueda y generación basada en documentos"""
    
    def __init__(self, db_path: str = "./knowledge_base", model_name: str = "all-MiniLM-L6-v2"):
        self.db_path = db_path
        self.model_name = model_name
        
        # Inicializar ChromaDB
        self.chroma_client = chromadb.PersistentClient(
            path=db_path,
            settings=Settings(anonymized_telemetry=False)
        )
        
        # Inicializar modelo de embeddings
        self.embedding_model = SentenceTransformer(model_name)
        
        # Colección de documentos
        self.collection = self.chroma_client.get_or_create_collection(
            name="organizational_docs",
            metadata={"description": "Documentación organizacional"}
        )
        
        # Procesador de documentos
        self.doc_processor = DocumentProcessor()
    
    def chunk_text(self, text: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
        """Divide el texto en chunks para mejor procesamiento"""
        if len(text) <= chunk_size:
            return [text]
        
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + chunk_size
            
            # Intentar cortar en un punto lógico (final de oración)
            if end < len(text):
                # Buscar el último punto, exclamación o interrogación
                for i in range(end, start + chunk_size - 100, -1):
                    if text[i] in '.!?':
                        end = i + 1
                        break
            
            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)
            
            start = end - overlap
        
        return chunks
    
    def add_document(self, file_path: str, metadata: Dict[str, Any] = None) -> bool:
        """Agrega un documento a la base de conocimientos"""
        try:
            # Procesar documento
            doc_data = self.doc_processor.process_document(file_path)
            
            if not doc_data['text'].strip():
                print(f"Documento vacío: {file_path}")
                return False
            
            # Dividir en chunks
            chunks = self.chunk_text(doc_data['text'])
            
            # Preparar datos para ChromaDB
            chunk_ids = []
            chunk_texts = []
            chunk_embeddings = []
            chunk_metadatas = []
            
            for i, chunk in enumerate(chunks):
                chunk_id = f"{doc_data['file_hash']}_{i}"
                chunk_ids.append(chunk_id)
                chunk_texts.append(chunk)
                
                # Generar embedding
                embedding = self.embedding_model.encode(chunk).tolist()
                chunk_embeddings.append(embedding)
                
                # Metadata del chunk
                chunk_metadata = {
                    'file_name': doc_data['file_name'],
                    'file_type': doc_data['file_type'],
                    'file_path': doc_data['file_path'],
                    'chunk_index': i,
                    'total_chunks': len(chunks),
                    'file_size': doc_data['file_size'],
                    'file_hash': doc_data['file_hash']
                }
                
                if metadata:
                    chunk_metadata.update(metadata)
                
                chunk_metadatas.append(chunk_metadata)
            
            # Agregar a ChromaDB
            self.collection.add(
                ids=chunk_ids,
                documents=chunk_texts,
                embeddings=chunk_embeddings,
                metadatas=chunk_metadatas
            )
            
            print(f"✅ Documento agregado: {doc_data['file_name']} ({len(chunks)} chunks)")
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
            if file_path.is_file() and file_path.suffix.lower() in self.doc_processor.supported_extensions:
                results[str(file_path)] = self.add_document(str(file_path), metadata)
        
        return results
    
    def search_documents(self, query: str, n_results: int = 5) -> List[Dict[str, Any]]:
        """Busca documentos relevantes para una consulta"""
        try:
            # Generar embedding de la consulta
            query_embedding = self.embedding_model.encode(query).tolist()
            
            # Buscar en ChromaDB
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=n_results,
                include=['documents', 'metadatas', 'distances']
            )
            
            # Formatear resultados
            formatted_results = []
            for i in range(len(results['documents'][0])):
                formatted_results.append({
                    'text': results['documents'][0][i],
                    'metadata': results['metadatas'][0][i],
                    'similarity': 1 - results['distances'][0][i]  # Convertir distancia a similitud
                })
            
            return formatted_results
            
        except Exception as e:
            print(f"❌ Error en búsqueda: {e}")
            return []
    
    def get_context_for_query(self, query: str, max_context_length: int = 3000) -> str:
        """Obtiene contexto relevante para una consulta"""
        results = self.search_documents(query, n_results=5)
        
        if not results:
            return ""
        
        context_parts = []
        current_length = 0
        
        for result in results:
            if current_length + len(result['text']) > max_context_length:
                break
            
            context_parts.append(f"**Fuente: {result['metadata']['file_name']}**\n{result['text']}\n")
            current_length += len(result['text'])
        
        return "\n".join(context_parts)
    
    def get_document_stats(self) -> Dict[str, Any]:
        """Obtiene estadísticas de la base de conocimientos"""
        try:
            count = self.collection.count()
            
            # Obtener archivos únicos
            all_metadata = self.collection.get(include=['metadatas'])['metadatas']
            unique_files = set()
            for metadata in all_metadata:
                unique_files.add(metadata['file_name'])
            
            return {
                'total_chunks': count,
                'unique_files': len(unique_files),
                'files': list(unique_files)
            }
        except Exception as e:
            print(f"❌ Error obteniendo estadísticas: {e}")
            return {'total_chunks': 0, 'unique_files': 0, 'files': []}

class RAGChatBot(ChatBot):
    """ChatBot extendido con capacidades RAG"""
    
    def __init__(self, ollama_host: str = None, model: str = "llama2", rag_system: RAGSystem = None):
        super().__init__(ollama_host, model)
        self.rag_system = rag_system or RAGSystem()
    
    def get_response_with_rag(self, user_message: str, temperature: float = 0.7, max_tokens: int = 1000) -> str:
        """Obtiene respuesta usando RAG"""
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
                        source_info += f"{i}. {source['metadata']['file_name']} (relevancia: {source['similarity']:.2f})\n"
                    response += source_info
            
            return response
            
        except Exception as e:
            error_msg = f"Error en RAG: {str(e)}"
            print(error_msg)
            return error_msg

# Funciones de utilidad
def create_rag_bot(ollama_host: str = None, model: str = "llama2", knowledge_base_path: str = "./knowledge_base") -> RAGChatBot:
    """Crea un bot con capacidades RAG"""
    rag_system = RAGSystem(db_path=knowledge_base_path)
    return RAGChatBot(ollama_host, model, rag_system)

def load_documents_to_rag(rag_system: RAGSystem, documents_folder: str, metadata: Dict[str, Any] = None) -> Dict[str, bool]:
    """Carga documentos en el sistema RAG"""
    return rag_system.add_documents_from_folder(documents_folder, metadata)
