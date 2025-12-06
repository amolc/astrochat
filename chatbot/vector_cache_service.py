"""
Vector-based cache service using Qdrant for semantic similarity matching
This provides much better question matching than simple text similarity
"""

import os
import logging
import time
from typing import Dict, Any, Optional, List, Tuple
from datetime import datetime, timedelta
from qdrant_client import QdrantClient
from qdrant_client.http import models
from qdrant_client.http.models import Distance, VectorParams, PointStruct, Filter, FieldCondition, MatchValue
from langchain_openai import OpenAIEmbeddings
import uuid
from django.conf import settings
from .question_bank_service import QuestionBankService

logger = logging.getLogger(__name__)

class VectorCacheService:
    """
    Vector-based cache service using Qdrant for semantic similarity matching
    Stores cached Q&A pairs with embeddings for better retrieval
    """
    
    def __init__(self, similarity_threshold: float = 0.85, cache_timeout_days: int = 7):
        self.qdrant_host = os.getenv('QDRANT_HOST', 'localhost')
        self.qdrant_port = int(os.getenv('QDRANT_PORT', 6333))
        self.cache_collection_name = "qa_cache"
        self.similarity_threshold = similarity_threshold
        self.cache_timeout_days = cache_timeout_days
        
        url = os.getenv('QDRANT_URL')
        api_key = os.getenv('QDRANT_API_KEY')
        prefer_grpc = os.getenv('QDRANT_PREFER_GRPC', 'false').lower() in ("1", "true", "yes")
        use_https = os.getenv('QDRANT_HTTPS', os.getenv('QDRANT_USE_TLS', 'false')).lower() in ("1", "true", "yes")
        timeout = int(os.getenv('QDRANT_TIMEOUT', '60'))
        if url:
            self.client = QdrantClient(url=url, api_key=api_key, timeout=timeout, prefer_grpc=prefer_grpc)
        else:
            self.client = QdrantClient(host=self.qdrant_host, port=self.qdrant_port, timeout=timeout, https=use_https, prefer_grpc=prefer_grpc)
        
        # Initialize OpenAI embeddings (same as main vector DB)
        self.embeddings = OpenAIEmbeddings(
            model="text-embedding-3-small",
            openai_api_key=os.getenv('OPENAI_API_KEY')
        )
        
        # Initialize question bank service
        self.question_bank = QuestionBankService()
        
        # Ensure cache collection exists
        self._ensure_cache_collection_exists()
    
    def _ensure_cache_collection_exists(self):
        attempts = int(os.getenv('QDRANT_RETRY_ATTEMPTS', '3'))
        delay = float(os.getenv('QDRANT_RETRY_DELAY', '2'))
        for i in range(attempts):
            try:
                collections = self.client.get_collections()
                collection_names = [col.name for col in collections.collections]
                if self.cache_collection_name not in collection_names:
                    logger.info(f"Creating cache collection: {self.cache_collection_name}")
                    self.client.create_collection(
                        collection_name=self.cache_collection_name,
                        vectors_config=VectorParams(
                            size=1536,
                            distance=Distance.COSINE
                        )
                    )
                    logger.info(f"Cache collection {self.cache_collection_name} created successfully")
                else:
                    logger.info(f"Cache collection {self.cache_collection_name} already exists")
                return
            except Exception as e:
                logger.error(f"Error ensuring cache collection exists: {str(e)}")
                if i < attempts - 1:
                    time.sleep(delay * (2 ** i))
        raise RuntimeError("Failed to ensure cache collection exists")
    
    def get_cached_response(self, question: str, assist_name: str = "Nuno", lang: str = "en") -> Optional[Dict[str, Any]]:
        """
        Retrieve cached response using semantic similarity
        Returns the most similar cached response if similarity > threshold
        
        First checks question bank for exact matches, then falls back to cache
        """
        try:
            # First check question bank for a match (higher threshold for better quality)
            question_bank_result = self.question_bank.find_answer(question, threshold=0.90)
            if question_bank_result:
                logger.info(f"Found question bank match with score: {question_bank_result['similarity_score']}")
                return {
                    "question": question_bank_result["question"],
                    "answer": question_bank_result["answer"],
                    "source": "question_bank",
                    "question_bank_id": question_bank_result["id"],
                    "similarity_score": question_bank_result["similarity_score"]
                }
            
            # Generate embedding for the question
            question_embedding = self.embeddings.embed_query(question)
            
            # Calculate cutoff date for cache expiration
            cutoff_date = datetime.now() - timedelta(days=self.cache_timeout_days)
            
            # Search for similar cached responses
            search_results = self.client.search(
                collection_name=self.cache_collection_name,
                query_vector=question_embedding,
                limit=5,  # Get top 5 to find best match
                with_payload=True,
                query_filter=Filter(
                    must=[
                        FieldCondition(
                            key="assist_name",
                            match=MatchValue(value=assist_name)
                        ),
                        FieldCondition(
                            key="lang",
                            match=MatchValue(value=lang)
                        ),
                        FieldCondition(
                            key="cached_at",
                            range=models.DatetimeRange(
                                gte=cutoff_date.isoformat()
                            )
                        )
                    ]
                )
            )
            
            # Check if we have a good match
            if search_results and search_results[0].score >= self.similarity_threshold:
                best_match = search_results[0]
                
                logger.info(f"Vector cache hit! Similarity: {best_match.score:.3f}")
                
                return {
                    "answer": best_match.payload["answer"],
                    "similarity_score": best_match.score,
                    "cached_at": best_match.payload["cached_at"],
                    "original_question": best_match.payload["question"],
                    "cache_id": best_match.id
                }
            
            similarity_score = search_results[0].score if search_results else 0.0
            logger.info(f"No vector cache hit. Best similarity: {similarity_score:.3f}")
            return None
            
        except Exception as e:
            logger.error(f"Error retrieving cached response: {str(e)}")
            return None
    
    def cache_response(self, question: str, answer: str, assist_name: str = "Nuno", lang: str = "en") -> bool:
        """
        Cache a Q&A pair with semantic embedding
        """
        try:
            # Generate embedding for the question
            question_embedding = self.embeddings.embed_query(question)
            
            # Create cache entry
            cache_id = str(uuid.uuid4())
            cache_entry = PointStruct(
                id=cache_id,
                vector=question_embedding,
                payload={
                    "question": question,
                    "answer": answer,
                    "assist_name": assist_name,
                    "lang": lang,
                    "cached_at": datetime.now().isoformat(),
                    "cache_type": "positive_feedback",
                    "access_count": 0,
                    "last_accessed": datetime.now().isoformat()
                }
            )
            
            # Store in Qdrant
            self.client.upsert(
                collection_name=self.cache_collection_name,
                points=[cache_entry]
            )
            
            logger.info(f"Successfully cached response for question: {question[:50]}...")
            return True
            
        except Exception as e:
            logger.error(f"Error caching response: {str(e)}")
            return False
    
    def invalidate_cache(self, question: str, assist_name: str = "Nuno", lang: str = "en") -> bool:
        """
        Invalidate cache entries for similar questions
        """
        try:
            # Find similar cached entries
            question_embedding = self.embeddings.embed_query(question)
            
            search_results = self.client.search(
                collection_name=self.cache_collection_name,
                query_vector=question_embedding,
                limit=10,
                with_payload=True,
                query_filter=Filter(
                    must=[
                        FieldCondition(
                            key="assist_name",
                            match=MatchValue(value=assist_name)
                        ),
                        FieldCondition(
                            key="lang",
                            match=MatchValue(value=lang)
                        )
                    ]
                )
            )
            
            # Delete entries with high similarity
            deleted_count = 0
            for result in search_results:
                if result.score >= self.similarity_threshold:
                    self.client.delete(
                        collection_name=self.cache_collection_name,
                        points_selector=models.PointIdsList(
                            points=[result.id]
                        )
                    )
                    deleted_count += 1
            
            if deleted_count > 0:
                logger.info(f"Invalidated {deleted_count} cache entries for question: {question[:50]}...")
            
            return True
            
        except Exception as e:
            logger.error(f"Error invalidating cache: {str(e)}")
            return False
    
    def update_access_stats(self, cache_id: str, response_time: float = None, session_id: str = None, ip_address: str = None) -> bool:
        """
        Update access statistics for a cached entry with comprehensive tracking
        """
        try:
            # Get current entry
            result = self.client.retrieve(
                collection_name=self.cache_collection_name,
                ids=[cache_id],
                with_payload=True
            )
            
            if result:
                entry = result[0]
                # Update comprehensive statistics
                updated_payload = entry.payload.copy()
                updated_payload["access_count"] = updated_payload.get("access_count", 0) + 1
                updated_payload["last_accessed"] = datetime.now().isoformat()
                
                # Track response times for cache hits
                if response_time is not None:
                    cache_response_times = updated_payload.get("cache_response_times", [])
                    cache_response_times.append(response_time)
                    # Keep only last 100 response times to prevent payload bloat
                    updated_payload["cache_response_times"] = cache_response_times[-100:]
                
                # Track unique sessions for usage analytics
                if session_id:
                    unique_sessions = set(updated_payload.get("unique_sessions", []))
                    unique_sessions.add(session_id)
                    updated_payload["unique_sessions"] = list(unique_sessions)[-50:]  # Keep last 50 sessions
                
                # Track IP addresses for geographic analytics
                if ip_address:
                    unique_ips = set(updated_payload.get("unique_ips", []))
                    unique_ips.add(ip_address)
                    updated_payload["unique_ips"] = list(unique_ips)[-30:]  # Keep last 30 IPs
                
                # Update the entry
                self.client.set_payload(
                    collection_name=self.cache_collection_name,
                    payload=updated_payload,
                    points=[cache_id]
                )
                
                return True
            
        except Exception as e:
            logger.error(f"Error updating access stats: {str(e)}")
            return False
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """
        Get comprehensive cache statistics from vector database
        """
        try:
            collection_info = self.client.get_collection(self.cache_collection_name)
            
            # Get all entries to analyze comprehensive statistics
            all_results = self.client.scroll(
                collection_name=self.cache_collection_name,
                limit=1000,  # Increased limit for better statistics
                with_payload=True
            )
            
            # Initialize statistics
            total_entries = collection_info.points_count
            entries_by_assistant = {}
            entries_by_language = {}
            total_access_count = 0
            total_cache_hits = 0
            all_cache_response_times = []
            unique_sessions_total = set()
            unique_ips_total = set()
            
            # Analyze each cache entry
            for point in all_results[0]:
                payload = point.payload
                assist_name = payload.get("assist_name", "unknown")
                lang = payload.get("lang", "unknown")
                access_count = payload.get("access_count", 0)
                
                # Count by assistant and language
                entries_by_assistant[assist_name] = entries_by_assistant.get(assist_name, 0) + 1
                entries_by_language[lang] = entries_by_language.get(lang, 0) + 1
                
                # Accumulate access statistics
                total_access_count += access_count
                total_cache_hits += access_count
                
                # Collect response times from cache hits
                cache_response_times = payload.get("cache_response_times", [])
                all_cache_response_times.extend(cache_response_times)
                
                # Collect unique sessions and IPs
                unique_sessions = payload.get("unique_sessions", [])
                unique_ips = payload.get("unique_ips", [])
                unique_sessions_total.update(unique_sessions)
                unique_ips_total.update(unique_ips)
            
            # Calculate average cache response time
            avg_cache_response_time = (
                sum(all_cache_response_times) / len(all_cache_response_times) 
                if all_cache_response_times else 0.0
            )
            
            return {
                "total_cached_entries": total_entries,
                "similarity_threshold": self.similarity_threshold,
                "cache_timeout_days": self.cache_timeout_days,
                "entries_by_assistant": entries_by_assistant,
                "entries_by_language": entries_by_language,
                "total_cache_hits": total_cache_hits,
                "avg_cache_response_time": avg_cache_response_time,
                "unique_sessions_served": len(unique_sessions_total),
                "unique_ips_served": len(unique_ips_total),
                "cache_efficiency": {
                    "total_responses_from_cache": total_cache_hits,
                    "avg_accesses_per_entry": total_access_count / total_entries if total_entries > 0 else 0,
                    "most_popular_assistant": max(entries_by_assistant.items(), key=lambda x: x[1])[0] if entries_by_assistant else "none",
                    "most_popular_language": max(entries_by_language.items(), key=lambda x: x[1])[0] if entries_by_language else "none"
                },
                "collection_size_mb": collection_info.config.params.vectors.size * total_entries * 4 / (1024 * 1024) if total_entries > 0 else 0
            }
            
        except Exception as e:
            logger.error(f"Error getting cache stats: {str(e)}")
            return {
                "total_cached_entries": 0,
                "similarity_threshold": self.similarity_threshold,
                "cache_timeout_days": self.cache_timeout_days,
                "error": str(e)
            }
    
    def get_all_entries(self) -> List[Dict[str, Any]]:
        """Get all cached entries for admin panel display"""
        try:
            all_entries = []
            offset = None
            
            while True:
                # Scroll through all points in the collection
                scroll_result = self.client.scroll(
                    collection_name=self.cache_collection_name,
                    limit=100,  # Process in batches
                    offset=offset,
                    with_payload=True,
                    with_vectors=False  # We don't need vectors for display
                )
                
                points, next_offset = scroll_result
                
                for point in points:
                    payload = point.payload
                    
                    # Calculate average response time from cache_response_times
                    cache_response_times = payload.get('cache_response_times', [])
                    avg_response_time = None
                    if cache_response_times:
                        avg_response_time = sum(cache_response_times) / len(cache_response_times)
                    
                    entry = {
                        'id': str(point.id),
                        'question': payload.get('question', ''),
                        'answer': payload.get('answer', ''),
                        'assist_name': payload.get('assist_name', 'Unknown'),
                        'lang': payload.get('lang', 'en'),
                        'cached_at': payload.get('cached_at', ''),
                        'access_count': payload.get('access_count', 0),
                        'last_accessed': payload.get('last_accessed', ''),
                        'cache_type': payload.get('cache_type', 'unknown'),
                        'response_time': avg_response_time,
                        'session_id': payload.get('session_id', ''),
                        'ip_address': payload.get('ip_address', ''),
                        'similarity_score': payload.get('similarity_score', 0.0),
                        'timestamp': payload.get('timestamp', 0),
                        'created_at': payload.get('cached_at', ''),  # Alias for compatibility
                        'unique_sessions': payload.get('unique_sessions', []),
                        'unique_ips': payload.get('unique_ips', []),
                        'cache_response_times': cache_response_times
                    }
                    all_entries.append(entry)
                
                # Check if we've reached the end
                if next_offset is None:
                    break
                offset = next_offset
            
            # Sort by cached_at (newest first)
            all_entries.sort(key=lambda x: x['cached_at'], reverse=True)
            return all_entries
            
        except Exception as e:
            logger.error(f"Error getting all cache entries: {str(e)}")
            return []

    def get_entry_by_id(self, entry_id: str) -> Optional[Dict[str, Any]]:
        """Get a specific cache entry by ID"""
        try:
            result = self.client.retrieve(
                collection_name=self.cache_collection_name,
                ids=[entry_id],
                with_payload=True
            )
            
            if result:
                point = result[0]
                payload = point.payload
                
                # Calculate average response time from cache_response_times
                cache_response_times = payload.get('cache_response_times', [])
                avg_response_time = None
                if cache_response_times:
                    avg_response_time = sum(cache_response_times) / len(cache_response_times)
                
                return {
                    'id': str(point.id),
                    'question': payload.get('question', ''),
                    'answer': payload.get('answer', ''),
                    'assist_name': payload.get('assist_name', 'Unknown'),
                    'lang': payload.get('lang', 'en'),
                    'cached_at': payload.get('cached_at', ''),
                    'access_count': payload.get('access_count', 0),
                    'last_accessed': payload.get('last_accessed', ''),
                    'cache_type': payload.get('cache_type', 'unknown'),
                    'response_time': avg_response_time,
                    'session_id': payload.get('session_id', ''),
                    'ip_address': payload.get('ip_address', ''),
                    'similarity_score': payload.get('similarity_score', 0.0),
                    'timestamp': payload.get('timestamp', 0),
                    'created_at': payload.get('cached_at', ''),  # Alias for compatibility
                    'unique_sessions': payload.get('unique_sessions', []),
                    'unique_ips': payload.get('unique_ips', []),
                    'cache_response_times': cache_response_times
                }
            
            return None
            
        except Exception as e:
            logger.error(f"Error getting cache entry by ID {entry_id}: {str(e)}")
            return None

    def get_cached_entry_details(self, entry_id: str) -> Optional[Dict[str, Any]]:
        """Alias for get_entry_by_id for backward compatibility"""
        return self.get_entry_by_id(entry_id)

    def delete_entry(self, entry_id: str) -> bool:
        """
        Delete a specific cache entry by ID
        """
        try:
            # Check if entry exists first
            existing_entry = self.get_entry_by_id(entry_id)
            if not existing_entry:
                logger.warning(f"Cache entry with ID {entry_id} not found")
                return False
            
            # Delete the entry from Qdrant
            self.client.delete(
                collection_name=self.cache_collection_name,
                points_selector=models.PointIdsList(points=[entry_id])
            )
            
            logger.info(f"Successfully deleted cache entry with ID: {entry_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error deleting cache entry {entry_id}: {str(e)}")
            return False

    def delete_cached_entry(self, entry_id: str) -> Dict[str, Any]:
        """
        Delete a cached entry and return result status (for backward compatibility)
        """
        success = self.delete_entry(entry_id)
        return {
            'success': success,
            'entry_id': entry_id,
            'message': f"Entry {entry_id} {'deleted successfully' if success else 'deletion failed'}"
        }

    def cleanup_expired_cache(self) -> int:
        """
        Remove expired cache entries
        """
        try:
            cutoff_date = datetime.now() - timedelta(days=self.cache_timeout_days)
            
            # Find expired entries
            scroll_result = self.client.scroll(
                collection_name=self.cache_collection_name,
                scroll_filter=Filter(
                    must=[
                        FieldCondition(
                            key="cached_at",
                            range=models.DatetimeRange(
                                lt=cutoff_date.isoformat()
                            )
                        )
                    ]
                ),
                limit=1000,
                with_payload=True
            )
            
            expired_ids = [point.id for point in scroll_result[0]]
            
            if expired_ids:
                self.client.delete(
                    collection_name=self.cache_collection_name,
                    points_selector=models.PointIdsList(points=expired_ids)
                )
                
                logger.info(f"Cleaned up {len(expired_ids)} expired cache entries")
            
            return len(expired_ids)
            
        except Exception as e:
            logger.error(f"Error cleaning up expired cache: {str(e)}")
            return 0

# Global instance
vector_qa_cache = VectorCacheService()
