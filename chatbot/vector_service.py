import os
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
from qdrant_client import QdrantClient
from qdrant_client.http import models
from qdrant_client.http.models import Distance, VectorParams, PointStruct
from langchain_openai import OpenAIEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document
import uuid
from django.conf import settings
import time

# Configure logging for this module
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

# Use Django's logging configuration instead of hardcoded file path
# This will use the console handler defined in Django settings
if not logger.handlers:
    # Only add handler if none exists to avoid duplicates
    handler = logging.StreamHandler()
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    handler.setFormatter(formatter)
    logger.addHandler(handler)

class VectorDatabaseService:
    _instance = None
    CHAT_MESSAGE_LOGS_VECTOR_SIZE = 1024

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(VectorDatabaseService, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if not self._initialized:
            self._initialize()
            self._initialized = True

    def _initialize(self):
        logger.info("Initializing VectorDatabaseService...")
        
        # Initialize embeddings
        self.embeddings = OpenAIEmbeddings()
        
        # Initialize text splitter
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )
        
        # Set collection names
        self.collection_name = "documents"
        self.chat_logs_collection_name = "chat_message_logs"
        self.ada_knowledgebase_collection_name = "ada_knowledgebase"
        
        url = os.environ.get("QDRANT_URL")
        api_key = os.environ.get("QDRANT_API_KEY")
        qdrant_host = os.environ.get("QDRANT_HOST", "localhost")
        qdrant_port = int(os.environ.get("QDRANT_PORT", "6333"))
        prefer_grpc = os.environ.get("QDRANT_PREFER_GRPC", "false").lower() in ("1", "true", "yes")
        use_https = os.environ.get("QDRANT_HTTPS", os.environ.get("QDRANT_USE_TLS", "false")).lower() in ("1", "true", "yes")
        timeout = int(os.environ.get("QDRANT_TIMEOUT", "30"))
        try:
            if url:
                logger.info(f"Connecting to Qdrant at {url}")
                self.client = QdrantClient(url=url, api_key=api_key, timeout=timeout, prefer_grpc=prefer_grpc)
            else:
                logger.info(f"Connecting to Qdrant at {qdrant_host}:{qdrant_port}")
                self.client = QdrantClient(host=qdrant_host, port=qdrant_port, timeout=timeout, https=use_https, prefer_grpc=prefer_grpc)
            logger.info("Qdrant client initialized successfully.")
            ok_logs = self._ensure_collection_exists(self.chat_logs_collection_name, VectorDatabaseService.CHAT_MESSAGE_LOGS_VECTOR_SIZE)
            ok_docs = self._ensure_collection_exists(self.collection_name, 1536)
            ok_kb = self._ensure_collection_exists(self.ada_knowledgebase_collection_name, 1536)
            if ok_logs and ok_docs and ok_kb:
                logger.info("Qdrant collections ready")
            else:
                logger.error("Failed to ensure one or more Qdrant collections")
        except Exception as e:
            logger.error(f"Error during VectorDatabaseService initialization: {e}", exc_info=True)

    def _ensure_chat_logs_collection_exists(self):
        """Create chat logs collection if it doesn't exist"""
        logger.info(f"Attempting to ensure collection 'chat_message_logs' exists.")
        try:
            collections = self.client.get_collections().collections
            existing_collection_names = {c.name for c in collections}

            if "chat_message_logs" not in existing_collection_names:
                logger.info(f"Collection 'chat_message_logs' does not exist. Creating it...")
                self.client.create_collection(
                    collection_name="chat_message_logs",
                    vectors_config=models.VectorParams(size=1024, distance=models.Distance.COSINE),
                )
                logger.info(f"Collection 'chat_message_logs' created successfully.")
            else:
                logger.info(f"Collection 'chat_message_logs' already exists.")
        except Exception as e:
            logger.error(f"Error ensuring collection 'chat_message_logs' exists: {e}")

    def _ensure_collection_exists(self, collection_name: str, vector_size: int) -> bool:
        logger.info(f"Attempting to ensure collection '{collection_name}' exists.")
        attempts = int(os.environ.get("QDRANT_RETRY_ATTEMPTS", "3"))
        delay = float(os.environ.get("QDRANT_RETRY_DELAY", "2"))
        for i in range(attempts):
            try:
                collections = self.client.get_collections().collections
                existing_collection_names = {c.name for c in collections}
                if collection_name not in existing_collection_names:
                    logger.info(f"Collection '{collection_name}' does not exist. Creating it...")
                    self.client.create_collection(
                        collection_name=collection_name,
                        vectors_config=models.VectorParams(size=vector_size, distance=models.Distance.COSINE),
                    )
                    logger.info(f"Collection '{collection_name}' created successfully.")
                else:
                    logger.info(f"Collection '{collection_name}' already exists.")
                return True
            except Exception as e:
                logger.error(f"Error ensuring collection '{collection_name}' exists: {e}")
                if i < attempts - 1:
                    time.sleep(delay * (2 ** i))
        return False

    def add_chat_message_log(self, message_id: str, session_id: str, message_type: str, content: str,
                             query: Optional[str] = None, response_time: Optional[float] = None,
                             ip_address: Optional[str] = None, user_agent: Optional[str] = None,
                             lang: Optional[str] = None, assist_name: Optional[str] = None,
                             feedback: Optional[int] = None, country: Optional[str] = None,
                             timezone: Optional[str] = None, platform: Optional[str] = None,
                             device_type: Optional[str] = None, os_info: Optional[str] = None,
                             browser_lang: Optional[str] = None, screen_resolution: Optional[str] = None,
                             timestamp: Optional[str] = None, start_time: Optional[float] = None,
                             end_time: Optional[float] = None, detected_language: Optional[str] = None) -> bool:
        """Add a chat message log to the vector database"""
        try:
            # Generate embedding for the message content, with fail-safe fallback
            try:
                message_embedding = self.embeddings.embed_query(content)
            except Exception as embed_err:
                logger.error(f"Embedding failed for message {message_id}: {embed_err}. Using zero vector fallback.")
                # Fallback to a zero vector to ensure the log is still stored
                message_embedding = [0.0] * VectorDatabaseService.CHAT_MESSAGE_LOGS_VECTOR_SIZE

            # Prepare payload
            payload = {
                "message_id": message_id,
                "session_id": session_id,
                "message_type": message_type,
                "content": content,
                "timestamp": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            }
            if query:
                payload["query"] = query
            if response_time is not None:
                payload["response_time"] = response_time
            if ip_address:
                payload["ip_address"] = ip_address
            if user_agent: payload["user_agent"] = user_agent
            if lang: payload["lang"] = lang
            if assist_name: payload["assist_name"] = assist_name
            if feedback is not None: payload["feedback"] = feedback
            if detected_language: payload["detected_language"] = detected_language
            
            # Enhanced session data from rich session_id parsing
            if country: payload["country"] = country
            if timezone: payload["timezone"] = timezone
            if platform: payload["platform"] = platform
            if device_type: payload["device_type"] = device_type
            if os_info: payload["os_info"] = os_info
            if browser_lang: payload["browser_lang"] = browser_lang
            if screen_resolution: payload["screen_resolution"] = screen_resolution
            if timestamp: payload["session_timestamp"] = timestamp  # Store original session timestamp
            
            # Convert Unix timestamps to human-readable format
            if start_time:
                try:
                    # Convert Unix timestamp to datetime and format as ISO string
                    start_dt = datetime.fromtimestamp(float(start_time))
                    payload["start_time"] = start_dt.strftime('%Y-%m-%d %H:%M:%S')
                except (ValueError, TypeError):
                    # If conversion fails, store as-is
                    payload["start_time"] = str(start_time)
            
            if end_time:
                try:
                    # Convert Unix timestamp to datetime and format as ISO string
                    end_dt = datetime.fromtimestamp(float(end_time))
                    payload["end_time"] = end_dt.strftime('%Y-%m-%d %H:%M:%S')
                except (ValueError, TypeError):
                    # If conversion fails, store as-is
                    payload["end_time"] = str(end_time)
            
            # Create point for Qdrant - convert message_id to UUID if it's not already
            try:
                # Try to parse as UUID first
                point_id = uuid.UUID(message_id)
            except ValueError:
                # If not a valid UUID, generate a new one and store original in payload
                point_id = uuid.uuid4()
                payload["original_message_id"] = message_id
            
            point = PointStruct(
                id=str(point_id),
                vector=message_embedding,
                payload=payload
            )
            
            # Upload point to Qdrant
            self.client.upsert(
                collection_name=self.chat_logs_collection_name,
                points=[point]
            )
            
            logger.info(f"\033[92mSuccessfully added {message_type} chat message log (ID: {message_id}) to vector database\033[0m")
            return True
            
        except Exception as e:
            logger.error(f"\033[91mError adding {message_type} chat message log (ID: {message_id}) to vector database: {str(e)}\033[0m")
            return False
    
    def get_chat_message_log(self, message_id: str) -> Optional[dict]:
        """Retrieves a single chat message log by its message_id from the vector database."""
        try:
            # First, try to retrieve using the message_id directly (for UUID format)
            retrieved_points = self.client.retrieve(
                collection_name=self.chat_logs_collection_name,
                ids=[message_id],
                with_payload=True,
                with_vectors=False
            )
            if retrieved_points:
                return retrieved_points[0].payload
            
            # If not found by direct ID, try searching by original_message_id in payload
            # This handles cases where the message_id was not a valid UUID and got converted
            search_result = self.client.scroll(
                collection_name=self.chat_logs_collection_name,
                scroll_filter=models.Filter(
                    must=[
                        models.FieldCondition(
                            key="original_message_id",
                            match=models.MatchValue(value=message_id),
                        )
                    ]
                ),
                limit=1,
                with_payload=True,
                with_vectors=False
            )
            
            if search_result[0]:
                return search_result[0][0].payload
            
            return None
        except Exception as e:
            logger.error(f"Error retrieving chat message log {message_id} from Qdrant: {e}")
            return None

    def update_chat_message_log(self, message_id: str, new_payload: dict) -> bool:
        """Updates the payload of an existing chat message log in the vector database."""
        try:
            # Qdrant's upsert method can be used to update existing points
            # We need to ensure the point exists and then update its payload
            # For a simple payload update, we can just upsert with the existing ID and new payload
            self.client.upsert(
                collection_name=self.chat_logs_collection_name,
                points=[
                    PointStruct(
                        id=message_id,
                        payload=new_payload,
                    )
                ]
            ).wait()
            logger.info(f"Updated chat message log {message_id} in Qdrant.")
            return True
        except Exception as e:
            logger.error(f"Error updating chat message log {message_id} in Qdrant: {e}")
            return False

    def get_chat_history(self, session_id: str = None) -> list[dict]:
        """Retrieves chat messages for a given session_id, or all messages if session_id is None, ordered by timestamp.
        This method now scrolls through the entire collection to avoid the previous 1000-record cap.
        """
        try:
            all_points = []
            offset = None
            
            while True:
                if not session_id:
                    # Get all messages, processed in batches
                    points, next_offset = self.client.scroll(
                        collection_name=self.chat_logs_collection_name,
                        limit=200,  # batch size for scrolling
                        offset=offset,
                        with_payload=True,
                        with_vectors=False
                    )
                else:
                    # Validate session_id is a non-empty string
                    if not isinstance(session_id, str) or not session_id.strip():
                        logger.warning(f"Invalid session_id provided: {session_id}")
                        return []
                    
                    # Get messages for specific session, processed in batches
                    points, next_offset = self.client.scroll(
                        collection_name=self.chat_logs_collection_name,
                        scroll_filter=models.Filter(
                            must=[
                                models.FieldCondition(
                                    key="session_id",
                                    match=models.MatchValue(value=session_id.strip()),
                                )
                            ]
                        ),
                        limit=200,
                        offset=offset,
                        with_payload=True,
                        with_vectors=False
                    )

                all_points.extend(points)
                if next_offset is None:
                    break
                offset = next_offset

            # Extract payloads and sort by timestamp
            chat_messages = [point.payload for point in all_points if getattr(point, 'payload', None)]
            # Filter out any messages with None or invalid session_id values
            chat_messages = [msg for msg in chat_messages if msg.get('session_id')]
            chat_messages.sort(key=lambda x: x.get('timestamp', ''))  # Assuming timestamp is ISO format string
            
            return chat_messages
        except Exception as e:
            logger.error(f"Error retrieving chat history for session {session_id} from Qdrant: {e}")
            return []
    
    def add_documents(self, documents: List[Document]) -> bool:
        """Add documents to the vector database"""
        try:
            # Split documents into chunks
            chunks = self.text_splitter.split_documents(documents)
            
            if not chunks:
                logger.warning("No chunks to add")
                return False
            
            # Generate embeddings for chunks
            texts = [chunk.page_content for chunk in chunks]
            embeddings = self.embeddings.embed_documents(texts)
            
            # Prepare points for Qdrant
            points = []
            for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
                point_id = str(uuid.uuid4())
                
                # Prepare metadata
                metadata = {
                    "text": chunk.page_content,
                    "source": chunk.metadata.get("source", "unknown"),
                    "file_type": chunk.metadata.get("file_type", "unknown"),
                    "chunk_index": i,
                    "total_chunks": len(chunks)
                }
                
                # Add any additional metadata from the document
                metadata.update(chunk.metadata)
                
                points.append(
                    PointStruct(
                        id=point_id,
                        vector=embedding,
                        payload=metadata
                    )
                )
            
            # Upload points to Qdrant
            self.client.upsert(
                collection_name=self.collection_name,
                points=points
            )
            
            logger.info(f"Successfully added {len(points)} chunks to vector database")
            return True
            
        except Exception as e:
            logger.error(f"Error adding documents to vector database: {str(e)}")
            return False
    
    def search_similar_documents(self, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Search for similar documents in the vector database"""
        try:
            # Generate embedding for the query
            query_embedding = self.embeddings.embed_query(query)
            
            # Search in Qdrant
            search_results = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_embedding,
                limit=limit,
                with_payload=True
            )
            
            # Format results
            results = []
            for result in search_results:
                results.append({
                    "text": result.payload.get("text", ""),
                    "source": result.payload.get("source", "unknown"),
                    "file_type": result.payload.get("file_type", "unknown"),
                    "score": result.score,
                    "metadata": result.payload
                })
            
            return results
            
        except Exception as e:
            logger.error(f"Error searching vector database: {str(e)}")
            return []
    
    def get_collection_info(self) -> Dict[str, Any]:
        """Get information about the collection"""
        try:
            collection_info = self.client.get_collection(self.collection_name)
            return {
                "name": collection_info.config.params.vectors.size,
                "vectors_count": collection_info.vectors_count,
                "indexed_vectors_count": collection_info.indexed_vectors_count,
                "points_count": collection_info.points_count
            }
        except Exception as e:
            logger.error(f"Error getting collection info: {str(e)}")
            return {}
    
    def clear_collection(self) -> bool:
        """Clear all documents from the collection"""
        try:
            self.client.delete_collection(self.collection_name)
            self._ensure_collection_exists()
            logger.info(f"Collection {self.collection_name} cleared successfully")
            return True
        except Exception as e:
            logger.error(f"Error clearing collection: {str(e)}")
            return False

    def add_ada_knowledge(self, content: str, source: str = "unknown", 
                         category: str = "general", metadata: dict = None) -> bool:
        """Add knowledge content to the ada_knowledgebase collection"""
        try:
            # Generate embedding for the content
            content_embedding = self.embeddings.embed_query(content)
            
            # Prepare payload with knowledge base specific fields
            payload = {
                "content": content,
                "source": source,
                "category": category,
                "timestamp": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            }
            
            # Add any additional metadata
            if metadata:
                payload.update(metadata)
            
            # Create point for Qdrant
            point_id = str(uuid.uuid4())
            
            point = PointStruct(
                id=point_id,
                vector=content_embedding,
                payload=payload
            )
            
            # Upload point to Qdrant
            self.client.upsert(
                collection_name=self.ada_knowledgebase_collection_name,
                points=[point]
            )
            
            logger.info(f"Successfully added knowledge entry to ada_knowledgebase (ID: {point_id})")
            return True
            
        except Exception as e:
            logger.error(f"Error adding knowledge to ada_knowledgebase: {str(e)}")
            return False

    def search_ada_knowledge(self, query: str, limit: int = 5, 
                           category: str = None) -> List[Dict[str, Any]]:
        """Search for relevant knowledge in the ada_knowledgebase collection"""
        try:
            # Generate embedding for the query
            query_embedding = self.embeddings.embed_query(query)
            
            # Build filter if category is specified
            filter_conditions = []
            if category:
                filter_conditions.append(
                    models.FieldCondition(
                        key="category",
                        match=models.MatchValue(value=category),
                    )
                )
            
            search_filter = None
            if filter_conditions:
                search_filter = models.Filter(must=filter_conditions)
            
            # Search in Qdrant
            search_results = self.client.search(
                collection_name=self.ada_knowledgebase_collection_name,
                query_vector=query_embedding,
                limit=limit,
                query_filter=search_filter,
                with_payload=True
            )
            
            # Format results
            results = []
            for result in search_results:
                results.append({
                    "content": result.payload.get("content", ""),
                    "source": result.payload.get("source", "unknown"),
                    "category": result.payload.get("category", "general"),
                    "timestamp": result.payload.get("timestamp", ""),
                    "score": result.score,
                    "metadata": result.payload
                })
            
            return results
            
        except Exception as e:
            logger.error(f"Error searching ada_knowledgebase: {str(e)}")
            return []

    def get_ada_knowledgebase_info(self) -> Dict[str, Any]:
        """Get information about the ada_knowledgebase collection"""
        try:
            collection_info = self.client.get_collection(self.ada_knowledgebase_collection_name)
            return {
                "name": self.ada_knowledgebase_collection_name,
                "vector_size": collection_info.config.params.vectors.size,
                "vectors_count": collection_info.vectors_count,
                "indexed_vectors_count": collection_info.indexed_vectors_count,
                "points_count": collection_info.points_count
            }
        except Exception as e:
            logger.error(f"Error getting ada_knowledgebase info: {str(e)}")
            return {}

    def clear_ada_knowledgebase(self) -> bool:
        """Clear all entries from the ada_knowledgebase collection"""
        try:
            self.client.delete_collection(self.ada_knowledgebase_collection_name)
            self._ensure_collection_exists(self.ada_knowledgebase_collection_name, 1536)
            logger.info(f"Collection {self.ada_knowledgebase_collection_name} cleared successfully")
            return True
        except Exception as e:
            logger.error(f"Error clearing ada_knowledgebase: {str(e)}")
            return False

# Global instance (lazy initialization)
_vector_db_instance = None

def get_vector_db():
    """Get the global vector database instance (lazy initialization)"""
    global _vector_db_instance
    if _vector_db_instance is None:
        _vector_db_instance = VectorDatabaseService()
    return _vector_db_instance

# For backward compatibility (lazy property)
class VectorDBProxy:
    def __getattr__(self, name):
        return getattr(get_vector_db(), name)
    
    def __call__(self, *args, **kwargs):
        return get_vector_db()(*args, **kwargs)

vector_db = VectorDBProxy()
