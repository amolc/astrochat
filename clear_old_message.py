#!/usr/bin/env python3
"""
Script to search for and delete the old "I have 10 fantastic IvyBears products" message
from the vector database collections.
"""

import os
import sys
import django
from django.conf import settings

# Add the project directory to the path
sys.path.append('/Users/amolc/2025/ivybears-chatbot')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ivybears.settings')
django.setup()

from chatbot.vector_service import get_vector_db
from qdrant_client.http import models
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def search_and_delete_old_message():
    """Search for and delete the old message containing '10 fantastic IvyBears products'"""
    vector_db = get_vector_db()
    
    # Search terms to look for the old message
    search_terms = [
        "I have 10 fantastic IvyBears products",
        "IvyBears Product Overview",
        "Product Range:",
        "100% vegan gummy bears",
        "Laboratory tested quality",
        "Made in Germany"
    ]
    
    collections_to_check = [
        ("chat_message_logs", "content"),
        ("documents", "text"),
        ("ada_knowledgebase", "content")
    ]
    
    total_deleted = 0
    
    for collection_name, content_field in collections_to_check:
        logger.info(f"\n=== Checking collection: {collection_name} ===")
        
        try:
            # Get collection info
            try:
                collection_info = vector_db.client.get_collection(collection_name)
                logger.info(f"Collection exists with {collection_info.points_count} points")
            except Exception as e:
                logger.warning(f"Collection {collection_name} doesn't exist or error: {e}")
                continue
            
            # Search for each term
            for search_term in search_terms:
                logger.info(f"Searching for: '{search_term}' in {collection_name}")
                
                try:
                    # Generate embedding for search
                    query_embedding = vector_db.embeddings.embed_query(search_term)
                    
                    # Search in the collection
                    search_results = vector_db.client.search(
                        collection_name=collection_name,
                        query_vector=query_embedding,
                        limit=50,  # Get more results to be thorough
                        with_payload=True,
                        score_threshold=0.7  # Only get high similarity matches
                    )
                    
                    if search_results:
                        logger.info(f"Found {len(search_results)} potential matches for '{search_term}'")
                        
                        # Check each result for the old message content
                        for result in search_results:
                            content = result.payload.get(content_field, "")
                            
                            # Check if this contains the old message pattern
                            if ("10 fantastic IvyBears products" in content or 
                                "IvyBears Product Overview" in content or
                                ("Product Range:" in content and "Hair Vitamins" in content and "Skin Vitamins" in content)):
                                
                                logger.warning(f"Found OLD MESSAGE in {collection_name}!")
                                logger.warning(f"Content preview: {content[:200]}...")
                                logger.warning(f"Score: {result.score}")
                                
                                # Delete this point
                                try:
                                    vector_db.client.delete(
                                        collection_name=collection_name,
                                        points_selector=models.PointIdsList(
                                            points=[result.id]
                                        )
                                    )
                                    logger.info(f"Successfully deleted point {result.id}")
                                    total_deleted += 1
                                except Exception as delete_error:
                                    logger.error(f"Failed to delete point {result.id}: {delete_error}")
                    else:
                        logger.info(f"No matches found for '{search_term}'")
                        
                except Exception as search_error:
                    logger.error(f"Error searching for '{search_term}': {search_error}")
                    
        except Exception as collection_error:
            logger.error(f"Error processing collection {collection_name}: {collection_error}")
    
    logger.info(f"\n=== SUMMARY ===")
    logger.info(f"Total old messages deleted: {total_deleted}")
    
    return total_deleted

def clear_all_caches():
    """Clear all cached responses to ensure fresh answers"""
    vector_db = get_vector_db()
    
    logger.info("\n=== Clearing all vector database caches ===")
    
    try:
        # Clear chat message logs
        logger.info("Clearing chat_message_logs collection...")
        vector_db.client.delete_collection("chat_message_logs")
        vector_db._ensure_collection_exists("chat_message_logs", 1024)
        logger.info("Chat message logs cleared")
    except Exception as e:
        logger.error(f"Error clearing chat_message_logs: {e}")
    
    try:
        # Clear documents
        logger.info("Clearing documents collection...")
        vector_db.client.delete_collection("documents")
        vector_db._ensure_collection_exists("documents", 1536)
        logger.info("Documents collection cleared")
    except Exception as e:
        logger.error(f"Error clearing documents: {e}")
    
    try:
        # Clear ada knowledgebase
        logger.info("Clearing ada_knowledgebase collection...")
        vector_db.client.delete_collection("ada_knowledgebase")
        vector_db._ensure_collection_exists("ada_knowledgebase", 1536)
        logger.info("ADA knowledgebase cleared")
    except Exception as e:
        logger.error(f"Error clearing ada_knowledgebase: {e}")
    
    logger.info("All caches cleared successfully!")

if __name__ == "__main__":
    print("Starting old message cleanup...")
    
    # First try to find and delete specific old messages
    deleted_count = search_and_delete_old_message()
    
    if deleted_count == 0:
        print("No specific old messages found. Would you like to clear all caches?")
        response = input("Clear all vector database caches? (yes/no): ").lower()
        if response == 'yes':
            clear_all_caches()
    else:
        print(f"Successfully removed {deleted_count} old messages!")
        
    print("Cleanup complete!")