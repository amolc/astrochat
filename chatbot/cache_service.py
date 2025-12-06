"""
Question-Answer Cache Service for IvyBears Chatbot
Provides instant responses for questions with positive feedback to meet 3-second SLA
"""

import hashlib
import re
from typing import Optional, Dict, List, Tuple
from django.core.cache import cache
from django.db.models import Q
from .models import ChatMessage
import logging

logger = logging.getLogger(__name__)

class QuestionAnswerCache:
    """
    Intelligent caching system for chatbot responses based on positive feedback
    """
    
    def __init__(self):
        self.cache_prefix = "qa_cache"
        self.similarity_threshold = 0.7  # Minimum similarity score for cache hit
        self.cache_timeout = 86400 * 365  # 1 year cache timeout
    
    def normalize_question(self, question: str) -> str:
        """
        Normalize question text for better matching
        """
        # Convert to lowercase
        normalized = question.lower().strip()
        
        # Remove extra whitespace
        normalized = re.sub(r'\s+', ' ', normalized)
        
        # Remove common punctuation at the end
        normalized = re.sub(r'[?!.]+$', '', normalized)
        
        # Remove common filler words that don't affect meaning
        filler_words = ['please', 'can you', 'could you', 'would you', 'i want to know', 'tell me']
        for filler in filler_words:
            normalized = normalized.replace(filler, '').strip()
        
        return normalized
    
    def calculate_similarity(self, text1: str, text2: str) -> float:
        """
        Calculate similarity between two text strings using Jaccard similarity
        """
        # Normalize both texts
        norm1 = self.normalize_question(text1)
        norm2 = self.normalize_question(text2)
        
        # Split into word sets
        words1 = set(norm1.split())
        words2 = set(norm2.split())
        
        # Calculate Jaccard similarity
        if not words1 and not words2:
            return 1.0
        if not words1 or not words2:
            return 0.0
            
        intersection = words1.intersection(words2)
        union = words1.union(words2)
        
        return len(intersection) / len(union)
    
    def get_cache_key(self, question: str, assist_name: str = "Nuno", lang: str = "en") -> str:
        """
        Generate cache key for a question
        """
        normalized = self.normalize_question(question)
        key_string = f"{assist_name}_{lang}_{normalized}"
        return f"{self.cache_prefix}_{hashlib.md5(key_string.encode()).hexdigest()}"
    
    def find_similar_cached_response(self, question: str, assist_name: str = "Nuno", lang: str = "en") -> Optional[Dict]:
        """
        Find a cached response for similar questions with positive feedback
        """
        try:
            # Get all positive feedback messages for the same assistant and language
            positive_messages = ChatMessage.objects.filter(
                message_type='bot',
                feedback=1,  # Positive feedback only
                assist_name=assist_name,
                lang=lang
            ).exclude(
                user_question__isnull=True
            ).exclude(
                user_question__exact=''
            ).order_by('-timestamp')[:50]  # Limit to recent 50 for performance
            
            best_match = None
            best_similarity = 0.0
            
            for message in positive_messages:
                if message.user_question:
                    similarity = self.calculate_similarity(question, message.user_question)
                    
                    if similarity > best_similarity and similarity >= self.similarity_threshold:
                        best_similarity = similarity
                        best_match = {
                            'answer': message.content,
                            'original_question': message.user_question,
                            'similarity_score': similarity,
                            'message_id': str(message.id),
                            'response_time': float(message.response_time) if message.response_time else None,
                            'timestamp': message.timestamp.isoformat()
                        }
            
            if best_match:
                logger.info(f"Cache hit: Found similar question with {best_similarity:.2f} similarity")
                
                # Cache this match for faster future lookups
                cache_key = self.get_cache_key(question, assist_name, lang)
                cache.set(cache_key, best_match, self.cache_timeout)
                
                return best_match
            
            return None
            
        except Exception as e:
            logger.error(f"Error finding similar cached response: {str(e)}")
            return None
    
    def get_cached_response(self, question: str, assist_name: str = "Nuno", lang: str = "en") -> Optional[Dict]:
        """
        Get cached response for a question
        """
        try:
            # First check direct cache
            cache_key = self.get_cache_key(question, assist_name, lang)
            cached_response = cache.get(cache_key)
            
            if cached_response:
                logger.info("Direct cache hit")
                return cached_response
            
            # If no direct cache hit, search for similar questions
            return self.find_similar_cached_response(question, assist_name, lang)
            
        except Exception as e:
            logger.error(f"Error getting cached response: {str(e)}")
            return None
    
    def cache_response(self, question: str, answer: str, assist_name: str = "Nuno", lang: str = "en"):
        """
        Cache a response (called when feedback is positive)
        """
        try:
            cache_key = self.get_cache_key(question, assist_name, lang)
            cache_data = {
                'answer': answer,
                'original_question': question,
                'similarity_score': 1.0,  # Perfect match for original question
                'cached_at': 'now'
            }
            
            cache.set(cache_key, cache_data, self.cache_timeout)
            logger.info(f"Cached response for question: {question[:50]}...")
            
        except Exception as e:
            logger.error(f"Error caching response: {str(e)}")
    
    def invalidate_cache(self, question: str, assist_name: str = "Nuno", lang: str = "en"):
        """
        Invalidate cache for a specific question (called when feedback becomes negative)
        """
        try:
            cache_key = self.get_cache_key(question, assist_name, lang)
            cache.delete(cache_key)
            logger.info(f"Invalidated cache for question: {question[:50]}...")
            
        except Exception as e:
            logger.error(f"Error invalidating cache: {str(e)}")
    
    def get_cache_stats(self) -> Dict:
        """
        Get cache statistics for monitoring
        """
        try:
            # Count positive feedback messages (potential cache sources)
            positive_count = ChatMessage.objects.filter(
                message_type='bot',
                feedback=1
            ).exclude(
                user_question__isnull=True
            ).exclude(
                user_question__exact=''
            ).count()
            
            return {
                'positive_feedback_messages': positive_count,
                'similarity_threshold': self.similarity_threshold,
                'cache_timeout_days': self.cache_timeout / 86400
            }
            
        except Exception as e:
            logger.error(f"Error getting cache stats: {str(e)}")
            return {}

# Global cache instance
qa_cache = QuestionAnswerCache()