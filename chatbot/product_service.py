import logging
import os
from typing import List, Dict, Optional
from datetime import datetime
import uuid
from qdrant_client.http.models import PointStruct
from django.conf import settings

# Import existing services
from .vector_service import VectorDatabaseService
from .translation_service import translation_service
from .ada_product_recommendations import AdaProductRecommendationService

logger = logging.getLogger(__name__)

class ProductService:
    """
    Service for managing pre-translated product recommendations in multiple languages.
    Creates and manages a CMS collection in the vector database to avoid repeated translation calls.
    """
    
    def __init__(self):
        self.vector_service = VectorDatabaseService()
        self.product_recommendation_service = AdaProductRecommendationService()
        self.collection_name = "products"
        self.embeddings = None  # Will be initialized when needed
        
        # Select 5 primary languages for initial implementation
        self.target_languages = [
            "en-US",  # English (US)
            "de-DE",  # German
            "es-ES",  # Spanish (Spain)
            "fr-FR",  # French (France)
            "it-IT"   # Italian
        ]
        
        logger.info(f"ProductService initialized with languages: {self.target_languages}")
    
    def _initialize_embeddings(self):
        """Initialize embeddings lazily when needed"""
        if self.embeddings is None:
            from langchain_openai import OpenAIEmbeddings
            self.embeddings = OpenAIEmbeddings()
            logger.info("OpenAI embeddings initialized for product service")
    
    def ensure_products_collection_exists(self):
        """Create products collection if it doesn't exist"""
        try:
            collections = self.vector_service.client.get_collections().collections
            existing_collection_names = {c.name for c in collections}
            
            if self.collection_name not in existing_collection_names:
                logger.info(f"Creating '{self.collection_name}' collection...")
                from qdrant_client.http.models import VectorParams, Distance
                self.vector_service.client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=VectorParams(size=1536, distance=Distance.COSINE)
                )
                logger.info(f"Collection '{self.collection_name}' created successfully.")
                return True
            else:
                logger.info(f"Collection '{self.collection_name}' already exists.")
                return False
        except Exception as e:
            logger.error(f"Error ensuring products collection exists: {e}")
            raise
    
    def _generate_product_embedding(self, product_text: str) -> List[float]:
        """Generate embedding for product text"""
        self._initialize_embeddings()
        return self.embeddings.embed_query(product_text)
    
    def _format_product_recommendation(self, product_key: str, product_data: Dict, language: str) -> str:
        """
        Format product recommendation in the specified language using the same format as ada_product_recommendations
        """
        try:
            # Get translated content
            if language != "en-US":
                name = translation_service.translate_text(product_data['name'], language)
                description = translation_service.translate_text(product_data['description'], language)
                benefits = [translation_service.translate_text(benefit, language) for benefit in product_data['benefits']]
            else:
                name = product_data['name']
                description = product_data['description']
                benefits = product_data['benefits']
            
            # Format the recommendation
            recommendations = []
            recommendations.append(f"**{name}**")
            recommendations.append(f"{description}")
            recommendations.append("**Benefits:**")
            for benefit in benefits:
                recommendations.append(f"- {benefit}")
            recommendations.append(f'[Discover now]({product_data["url"]})')
            
            return "\n".join(recommendations)
            
        except Exception as e:
            logger.error(f"Error formatting product recommendation for {product_key} in {language}: {e}")
            # Fallback to English if translation fails
            if language != "en-US":
                return self._format_product_recommendation(product_key, product_data, "en-US")
            else:
                raise
    
    def _get_header_footer_text(self, language: str) -> Dict[str, str]:
        """Get header and footer texts from vector database storage"""
        
        # Try to get footer texts from vector database first
        footer_texts = self.get_footer_texts(language)
        if footer_texts:
            return footer_texts
        
        # If not found in vector database, use translation service as fallback
        try:
            return {
                "header": translation_service.translate_text("My IvyBears Recommendations for you:", language),
                "all_products_header": translation_service.translate_text("All our products are:", language),
                "vegan_gummies": translation_service.translate_text("100% vegan gummy bears", language),
                "no_additives": translation_service.translate_text("No artificial additives", language),
                "lab_tested": translation_service.translate_text("Laboratory tested quality", language),
                "made_in_germany": translation_service.translate_text("Made in Germany", language),
                "visit_store": translation_service.translate_text("Visit us at our online store for more information and order today!", language)
            }
        except Exception as e:
            logger.error(f"Error translating header/footer for {language}: {e}")
            # Fallback to English
            return self._get_header_footer_text("en-US")
    
    def store_footer_texts(self, language: str = None):
        """
        Store footer texts as separate documents with type='footer' in the vector database.
        If language is None, stores for all target languages.
        """
        try:
            # Ensure collection exists
            self.ensure_products_collection_exists()
            
            # Determine which languages to process
            if language:
                languages_to_process = [language]
            else:
                languages_to_process = self.target_languages
            
            points_to_upsert = []
            
            for lang in languages_to_process:
                logger.info(f"Processing footer texts for language: {lang}")
                
                # Get footer texts for this language
                footer_texts = self._get_header_footer_text(lang)
                
                # Create unique ID for this footer-language combination
                point_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"footer_{lang}"))
                
                # Format footer text as a single string for embedding
                footer_content = f"{footer_texts['all_products_header']}\n{footer_texts['vegan_gummies']}\n{footer_texts['no_additives']}\n{footer_texts['lab_tested']}\n{footer_texts['made_in_germany']}\n{footer_texts['visit_store']}"
                
                # Generate embedding for the footer content
                embedding = self._generate_product_embedding(footer_content)
                
                # Create payload for footer document
                payload = {
                    "type": "footer",
                    "language": lang,
                    "header_text": footer_texts["header"],
                    "all_products_header": footer_texts["all_products_header"],
                    "vegan_gummies": footer_texts["vegan_gummies"],
                    "no_additives": footer_texts["no_additives"],
                    "lab_tested": footer_texts["lab_tested"],
                    "made_in_germany": footer_texts["made_in_germany"],
                    "visit_store": footer_texts["visit_store"],
                    "formatted_footer": footer_content,
                    "created_at": datetime.now().isoformat(),
                    "updated_at": datetime.now().isoformat()
                }
                
                # Create point
                point = PointStruct(
                    id=point_id,
                    vector=embedding,
                    payload=payload
                )
                
                points_to_upsert.append(point)
                
                logger.info(f"Processed footer texts for language '{lang}'")
            
            # Upsert footer points
            if points_to_upsert:
                self.vector_service.client.upsert(
                    collection_name=self.collection_name,
                    points=points_to_upsert
                )
                logger.info(f"Successfully stored {len(points_to_upsert)} footer text documents")
            
            return True
            
        except Exception as e:
            logger.error(f"Error storing footer texts: {e}")
            return False
    
    def get_footer_texts(self, language: str) -> Optional[Dict]:
        """
        Retrieve footer texts for a specific language
        """
        try:
            # Create the same ID that was used during storage
            point_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"footer_{language}"))
            
            # Retrieve the point
            result = self.vector_service.client.retrieve(
                collection_name=self.collection_name,
                ids=[point_id],
                with_payload=True,
                with_vectors=False
            )
            
            if result and len(result) > 0:
                return result[0].payload
            else:
                logger.warning(f"Footer texts not found for language '{language}'")
                return None
                
        except Exception as e:
            logger.error(f"Error retrieving footer texts for '{language}': {e}")
            return None
    
    def store_product_recommendations(self, product_key: str = None, language: str = None):
        """
        Store product recommendations in the vector database.
        If product_key is None, stores all products.
        If language is None, stores for all target languages.
        """
        try:
            # Ensure collection exists
            self.ensure_products_collection_exists()
            
            # Store footer texts first
            self.store_footer_texts(language)
            
            # Determine which products to process
            if product_key:
                products_to_process = {product_key: self.product_recommendation_service.product_mapping[product_key]}
            else:
                products_to_process = self.product_recommendation_service.product_mapping
            
            # Determine which languages to process
            if language:
                languages_to_process = [language]
            else:
                languages_to_process = self.target_languages
            
            points_to_upsert = []
            
            for lang in languages_to_process:
                logger.info(f"Processing products for language: {lang}")
                
                # Get header/footer texts for this language
                header_footer = self._get_header_footer_text(lang)
                
                for prod_key, prod_data in products_to_process.items():
                    try:
                        # Format the product recommendation
                        formatted_recommendation = self._format_product_recommendation(prod_key, prod_data, lang)
                        
                        # Generate embedding for the recommendation
                        embedding = self._generate_product_embedding(formatted_recommendation)
                        
                        # Create unique ID for this product-language combination
                        point_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{prod_key}_{lang}"))
                        
                        # Create payload
                        payload = {
                            "product_key": prod_key,
                            "language": lang,
                            "type": "product",
                            "name": prod_data["name"],
                            "description": prod_data["description"],
                            "benefits": prod_data["benefits"],
                            "url": prod_data["url"],
                            "category": prod_data.get("category", "individual"),
                            "keywords": prod_data["keywords"],
                            "formatted_recommendation": formatted_recommendation,
                            "header_text": header_footer["header"],
                            "footer_texts": header_footer,
                            "created_at": datetime.now().isoformat(),
                            "updated_at": datetime.now().isoformat()
                        }
                        
                        # Add translated fields if not English
                        if lang != "en-US":
                            payload["translated_name"] = translation_service.translate_text(prod_data["name"], lang)
                            payload["translated_description"] = translation_service.translate_text(prod_data["description"], lang)
                            payload["translated_benefits"] = [translation_service.translate_text(benefit, lang) for benefit in prod_data["benefits"]]
                        
                        # Create point
                        point = PointStruct(
                            id=point_id,
                            vector=embedding,
                            payload=payload
                        )
                        
                        points_to_upsert.append(point)
                        
                        logger.info(f"Processed product '{prod_key}' for language '{lang}'")
                        
                    except Exception as e:
                        logger.error(f"Error processing product '{prod_key}' for language '{lang}': {e}")
                        continue
                
                # Upsert in batches to avoid memory issues
                if len(points_to_upsert) >= 50:
                    self.vector_service.client.upsert(
                        collection_name=self.collection_name,
                        points=points_to_upsert
                    )
                    logger.info(f"Upserted batch of {len(points_to_upsert)} product recommendations")
                    points_to_upsert = []
            
            # Upsert remaining points
            if points_to_upsert:
                self.vector_service.client.upsert(
                    collection_name=self.collection_name,
                    points=points_to_upsert
                )
                logger.info(f"Upserted final batch of {len(points_to_upsert)} product recommendations")
                logger.info(f"Upserted final batch of {len(points_to_upsert)} product recommendations")
            
            logger.info(f"Successfully stored product recommendations for {len(languages_to_process)} languages")
            return True
            
        except Exception as e:
            logger.error(f"Error storing product recommendations: {e}")
            return False
    
    def get_product_recommendation(self, product_key: str, language: str) -> Optional[Dict]:
        """
        Retrieve a specific product recommendation by product key and language
        """
        try:
            # Create the same ID that was used during storage
            point_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{product_key}_{language}"))
            
            # Retrieve the point
            result = self.vector_service.client.retrieve(
                collection_name=self.collection_name,
                ids=[point_id],
                with_payload=True,
                with_vectors=False
            )
            
            if result and len(result) > 0:
                return result[0].payload
            else:
                logger.warning(f"Product recommendation not found for '{product_key}' in '{language}'")
                return None
                
        except Exception as e:
            logger.error(f"Error retrieving product recommendation for '{product_key}' in '{language}': {e}")
            return None
    
    def search_product_recommendations(self, query: str, language: str, limit: int = 5) -> List[Dict]:
        """
        Search for product recommendations based on a query
        """
        try:
            self._initialize_embeddings()
            
            # Generate embedding for the search query
            query_embedding = self.embeddings.embed_query(query)
            
            # Search the collection
            from qdrant_client.http.models import Filter, FieldCondition, MatchValue
            search_result = self.vector_service.client.search(
                collection_name=self.collection_name,
                query_vector=query_embedding,
                query_filter=Filter(
                    must=[
                        FieldCondition(
                            key="language",
                            match=MatchValue(value=language)
                        ),
                        FieldCondition(
                            key="type",
                            match=MatchValue(value="product")
                        )
                    ]
                ),
                limit=limit
            )
            
            # Extract payloads from results
            results = []
            for point in search_result:
                if point.payload:
                    results.append(point.payload)
            
            logger.info(f"Found {len(results)} product recommendations for query '{query}' in '{language}'")
            return results
            
        except Exception as e:
            logger.error(f"Error searching product recommendations: {e}")
            return []
    
    def get_all_products_by_language(self, language: str) -> List[Dict]:
        """
        Get all products for a specific language
        """
        try:
            # Scroll through the collection to get all products for the language
            from qdrant_client.http.models import Filter, FieldCondition, MatchValue
            results = []
            offset = None
            
            while True:
                scroll_result = self.vector_service.client.scroll(
                    collection_name=self.collection_name,
                    scroll_filter=Filter(
                        must=[
                            FieldCondition(
                                key="language",
                                match=MatchValue(value=language)
                            ),
                            FieldCondition(
                                key="type",
                                match=MatchValue(value="product")
                            )
                        ]
                    ),
                    limit=100,
                    offset=offset
                )
                
                points, next_offset = scroll_result
                
                for point in points:
                    if point.payload:
                        results.append(point.payload)
                
                if next_offset is None:
                    break
                
                offset = next_offset
            
            logger.info(f"Retrieved {len(results)} products for language '{language}'")
            return results
            
        except Exception as e:
            logger.error(f"Error getting all products for language '{language}': {e}")
            return []

# Global instance
product_service = ProductService()