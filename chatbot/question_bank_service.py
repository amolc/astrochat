"""
Question Bank Service using Qdrant for storing and retrieving question-answer pairs
This provides fast access to pre-defined Q&A pairs for common questions
"""

import os
import logging
import uuid
import time
from typing import Dict, Any, Optional, List, Tuple
from datetime import datetime
from qdrant_client import QdrantClient
from qdrant_client.http import models
from qdrant_client.http.models import Distance, VectorParams, PointStruct, Filter, FieldCondition, MatchValue
from openai import OpenAI

logger = logging.getLogger(__name__)

class QuestionBankService:
    """
    Question Bank Service using Qdrant for semantic similarity matching
    Stores predefined Q&A pairs with embeddings for fast retrieval
    """
    
    def __init__(self, similarity_threshold: float = 0.90):
        self.qdrant_host = os.getenv('QDRANT_HOST', 'localhost')
        self.qdrant_port = int(os.getenv('QDRANT_PORT', 6333))
        self.collection_name = "question_bank"
        self.similarity_threshold = similarity_threshold
        
        url = os.getenv('QDRANT_URL')
        api_key = os.getenv('QDRANT_API_KEY')
        prefer_grpc = os.getenv('QDRANT_PREFER_GRPC', 'false').lower() in ("1", "true", "yes")
        use_https = os.getenv('QDRANT_HTTPS', os.getenv('QDRANT_USE_TLS', 'false')).lower() in ("1", "true", "yes")
        timeout = int(os.getenv('QDRANT_TIMEOUT', '60'))
        if url:
            self.client = QdrantClient(url=url, api_key=api_key, timeout=timeout, prefer_grpc=prefer_grpc)
        else:
            self.client = QdrantClient(host=self.qdrant_host, port=self.qdrant_port, timeout=timeout, https=use_https, prefer_grpc=prefer_grpc)
        
        # Initialize OpenAI client
        self.openai_client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
        
        # Ensure collection exists
        self._ensure_collection_exists()
    
    def _ensure_collection_exists(self):
        attempts = int(os.getenv('QDRANT_RETRY_ATTEMPTS', '3'))
        delay = float(os.getenv('QDRANT_RETRY_DELAY', '2'))
        for i in range(int(attempts)):
            try:
                collections = self.client.get_collections()
                collection_names = [col.name for col in collections.collections]
                if self.collection_name not in collection_names:
                    logger.info(f"Creating question bank collection: {self.collection_name}")
                    self.client.create_collection(
                        collection_name=self.collection_name,
                        vectors_config=VectorParams(
                            size=1536,
                            distance=Distance.COSINE
                        )
                    )
                    logger.info(f"Question bank collection {self.collection_name} created successfully")
                else:
                    logger.info(f"Question bank collection {self.collection_name} already exists")
                return
            except Exception as e:
                logger.error(f"Error ensuring question bank collection exists: {str(e)}")
                if i < attempts - 1:
                    time.sleep(delay * (2 ** i))
        raise RuntimeError("Failed to ensure question bank collection exists")
    
    def add_question(self, question: str, answer: str, category: str = "", tags: List[str] = None) -> str:
        """
        Add a question-answer pair to the question bank
        Returns the ID of the created entry
        """
        try:
            # Generate embedding for the question
            response = self.openai_client.embeddings.create(
                input=question,
                model="text-embedding-3-small"
            )
            question_embedding = response.data[0].embedding
            
            # Create a unique ID
            point_id = str(uuid.uuid4())
            
            # Prepare tags
            if tags is None:
                tags = []
            elif isinstance(tags, str):
                tags = [tag.strip() for tag in tags.split(',')] if tags else []
            
            # Add to Qdrant
            self.client.upsert(
                collection_name=self.collection_name,
                points=[
                    PointStruct(
                        id=point_id,
                        vector=question_embedding,
                        payload={
                            "question": question,
                            "answer": answer,
                            "category": category,
                            "tags": tags,
                            "positive_feedback": 0,
                            "negative_feedback": 0,
                            "created_at": datetime.now().isoformat(),
                            "updated_at": datetime.now().isoformat()
                        }
                    )
                ]
            )
            
            logger.info(f"Added question to bank with ID: {point_id}")
            return point_id
            
        except Exception as e:
            logger.error(f"Error adding question to bank: {str(e)}")
            raise
    
    def find_answer(self, question: str, threshold: float = None) -> Optional[Dict[str, Any]]:
        """
        Find the best matching question-answer pair for a given question
        Returns None if no good match is found
        """
        if threshold is None:
            threshold = self.similarity_threshold
            
        try:
            # Generate embedding for the question
            response = self.openai_client.embeddings.create(
                input=question,
                model="text-embedding-3-small"
            )
            question_embedding = response.data[0].embedding
            
            # Search for similar questions
            search_results = self.client.search(
                collection_name=self.collection_name,
                query_vector=question_embedding,
                limit=1,  # Get only the best match
                with_payload=True,
                score_threshold=threshold
            )
            
            # Return the best match if found
            if search_results and len(search_results) > 0:
                result = search_results[0]
                return {
                    "id": result.id,
                    "question": result.payload.get("question"),
                    "answer": result.payload.get("answer"),
                    "category": result.payload.get("category", ""),
                    "tags": result.payload.get("tags", ""),
                    "similarity_score": result.score,
                    "positive_feedback": result.payload.get("positive_feedback", 0),
                    "negative_feedback": result.payload.get("negative_feedback", 0)
                }
            
            return None
        
        except Exception as e:
            logger.error(f"Error finding answer in question bank: {str(e)}")
            return None

    def search_questions(self, query: str, limit: int = 50, threshold: Optional[float] = None,
                         category: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Perform semantic search in the question bank and return relevant entries
        - query: search text
        - limit: number of results to return
        - threshold: minimum similarity score (None to return all sorted by similarity)
        - category: optional category filter
        Returns a list of entries with payload and similarity scores
        """
        try:
            # Generate embedding for the query
            response = self.openai_client.embeddings.create(
                input=query,
                model="text-embedding-3-small"
            )
            query_embedding = response.data[0].embedding

            # Build optional filter
            search_filter = None
            if category:
                search_filter = models.Filter(
                    must=[
                        models.FieldCondition(
                            key="category",
                            match=models.MatchValue(value=category)
                        )
                    ]
                )

            # Execute search
            search_kwargs = {
                "collection_name": self.collection_name,
                "query_vector": query_embedding,
                "limit": limit,
                "with_payload": True,
            }
            if threshold is not None:
                search_kwargs["score_threshold"] = float(threshold)
            if search_filter is not None:
                search_kwargs["query_filter"] = search_filter

            search_results = self.client.search(**search_kwargs)

            # Format results
            results: List[Dict[str, Any]] = []
            for result in search_results:
                payload = result.payload or {}
                results.append({
                    "id": result.id,
                    "question": payload.get("question", ""),
                    "answer": payload.get("answer", ""),
                    "category": payload.get("category", ""),
                    "tags": payload.get("tags", []),
                    "positive_feedback": payload.get("positive_feedback", 0),
                    "negative_feedback": payload.get("negative_feedback", 0),
                    "created_at": payload.get("created_at", ""),
                    "updated_at": payload.get("updated_at", ""),
                    "similarity_score": result.score
                })

            return results
        except Exception as e:
            logger.error(f"Error performing semantic search: {str(e)}")
            return []
    
    def update_feedback(self, question_id: str, positive: bool = True) -> bool:
        """
        Update feedback for a question-answer pair
        Returns True if successful, False otherwise
        """
        try:
            # Get the current point from Qdrant
            points = self.client.retrieve(
                collection_name=self.collection_name,
                ids=[question_id],
                with_payload=True
            )
            
            if not points:
                logger.error(f"Question with ID {question_id} not found")
                return False
            
            point = points[0]
            payload = point.payload
            
            # Update feedback counts
            if positive:
                payload["positive_feedback"] = payload.get("positive_feedback", 0) + 1
            else:
                payload["negative_feedback"] = payload.get("negative_feedback", 0) + 1
            
            # Update timestamp
            payload["updated_at"] = datetime.now().isoformat()
            
            # Update in Qdrant
            self.client.set_payload(
                collection_name=self.collection_name,
                payload=payload,
                points=[question_id]
            )
            
            logger.info(f"Updated feedback for question ID: {question_id}")
            return True
        except Exception as e:
            logger.error(f"Error updating feedback: {str(e)}")
            return False
    
    def get_question_by_id(self, question_id: str) -> Optional[Dict[str, Any]]:
        """
        Get a question by its ID
        Returns None if not found
        """
        try:
            # Get the point from Qdrant
            points = self.client.retrieve(
                collection_name=self.collection_name,
                ids=[question_id],
                with_payload=True
            )
            
            if not points:
                logger.error(f"Question with ID {question_id} not found")
                return None
            
            point = points[0]
            payload = point.payload
            
            # Return the question data
            return {
                "id": point.id,
                "question": payload.get("question", ""),
                "answer": payload.get("answer", ""),
                "category": payload.get("category", ""),
                "tags": payload.get("tags", []),
                "positive_feedback": payload.get("positive_feedback", 0),
                "negative_feedback": payload.get("negative_feedback", 0),
                "created_at": payload.get("created_at", ""),
                "updated_at": payload.get("updated_at", "")
            }
            
        except Exception as e:
            logger.error(f"Error getting question by ID: {str(e)}")
            return None
            
    def update_question(self, question_id: str, question_data: Dict[str, Any]) -> bool:
        """
        Update a question in the question bank
        Returns True if successful, False otherwise
        """
        try:
            # Update in Qdrant
            self.client.set_payload(
                collection_name=self.collection_name,
                payload=question_data,
                points=[question_id]
            )
            
            logger.info(f"Updated question with ID: {question_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error updating question: {str(e)}")
            return False
    
    def delete_question(self, question_id: str) -> bool:
        """
        Delete a question from the question bank
        Returns True if successful, False otherwise
        """
        try:
            # Delete from Qdrant
            self.client.delete(
                collection_name=self.collection_name,
                points_selector=models.PointIdsList(
                    points=[question_id]
                )
            )
            
            logger.info(f"Deleted question with ID: {question_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error deleting question: {str(e)}")
            return False
    
    def bulk_import_questions(self, questions_data: List[Dict[str, Any]]) -> Tuple[int, int]:
        """
        Bulk import questions into the question bank
        Returns tuple of (success_count, error_count)
        
        questions_data format:
        [
            {
                "question": "Question text",
                "answer": "Answer text",
                "category": "Category name",
                "tags": ["tag1", "tag2", "tag3"]  # List of strings
            },
            ...
        ]
        """
        success_count = 0
        error_count = 0
        
        for data in questions_data:
            try:
                self.add_question(
                    question=data.get("question", ""),
                    answer=data.get("answer", ""),
                    category=data.get("category", ""),
                    tags=data.get("tags", [])
                )
                success_count += 1
            except Exception as e:
                logger.error(f"Error importing question: {str(e)}")
                error_count += 1
                
        logger.info(f"Bulk import completed: {success_count} succeeded, {error_count} failed")
        return success_count, error_count
