#!/usr/bin/env python3
"""
Comprehensive cache clearing script for IvyBears Chatbot
This script clears all caches that might contain the problematic "10 fantastic products" answer
"""

import os
import sys
import django
from django.core.cache import cache
import logging

# Set up Django environment
sys.path.append('/Users/amolc/2025/ivybears-chatbot')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ivybears.settings')
django.setup()

from chatbot.cache_service import QuestionAnswerCache
from chatbot.vector_cache_service import vector_qa_cache
from chatbot.models import ChatMessage
import qdrant_client
from qdrant_client.models import Filter, FieldCondition, MatchValue

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def clear_django_cache():
    """Clear Django's built-in cache"""
    try:
        cache.clear()
        logger.info("✓ Django cache cleared successfully")
        return True
    except Exception as e:
        logger.error(f"✗ Error clearing Django cache: {str(e)}")
        return False

def clear_qa_cache():
    """Clear the Question-Answer cache service"""
    try:
        qa_cache = QuestionAnswerCache()
        # Since there's no clear method, we'll invalidate specific entries
        # by finding and deleting entries with "10 fantastic products"
        logger.info("Searching for entries with '10 fantastic products' in QA cache...")
        
        # Get all positive feedback messages that might contain the problematic answer
        problematic_messages = ChatMessage.objects.filter(
            message_type='bot',
            feedback=1,
            content__icontains='10 fantastic products'
        )
        
        count = 0
        for message in problematic_messages:
            # Invalidate cache for this specific question
            qa_cache.invalidate_cache(message.user_question or "", message.assist_name, message.lang)
            count += 1
        
        logger.info(f"✓ Invalidated {count} entries in QA cache")
        return True
    except Exception as e:
        logger.error(f"✗ Error clearing QA cache: {str(e)}")
        return False

def clear_vector_cache():
    """Clear the vector database cache"""
    try:
        logger.info("Searching for entries with '10 fantastic products' in vector cache...")
        
        # Search for entries containing "10 fantastic products"
        search_results = vector_qa_cache.client.search(
            collection_name=vector_qa_cache.cache_collection_name,
            query_vector=[0.0] * 1536,  # Dummy vector for search
            limit=100,
            with_payload=True,
            query_filter=Filter(
                must=[
                    FieldCondition(
                        key="answer",
                        match=MatchValue(value="*10 fantastic products*")
                    )
                ]
            )
        )
        
        # Delete found entries
        deleted_count = 0
        for result in search_results:
            if "10 fantastic products" in result.payload.get("answer", ""):
                vector_qa_cache.delete_entry(str(result.id))
                deleted_count += 1
        
        logger.info(f"✓ Deleted {deleted_count} entries from vector cache")
        return True
    except Exception as e:
        logger.error(f"✗ Error clearing vector cache: {str(e)}")
        return False

def clear_chatbot_model_cache():
    """Clear any cached responses in ChatMessage model"""
    try:
        logger.info("Searching for ChatMessage entries with '10 fantastic products'...")
        
        # Find all bot messages with the problematic content
        problematic_messages = ChatMessage.objects.filter(
            message_type='bot',
            content__icontains='10 fantastic products'
        )
        
        count = problematic_messages.count()
        
        # Update these messages to remove the problematic content
        for message in problematic_messages:
            # Replace the problematic content
            message.content = message.content.replace(
                "I have 10 fantastic products in my product range for you",
                ""
            ).strip()
            message.save()
        
        logger.info(f"✓ Updated {count} ChatMessage entries")
        return True
    except Exception as e:
        logger.error(f"✗ Error updating ChatMessage entries: {str(e)}")
        return False

def search_all_caches():
    """Search all caches for the problematic answer"""
    logger.info("=== Searching for '10 fantastic products' in all caches ===")
    
    total_found = 0
    
    # Search Django cache
    try:
        # Django cache doesn't have a search method, so we can't easily search it
        logger.info("Django cache: Cannot search without specific keys")
    except Exception as e:
        logger.error(f"Error searching Django cache: {str(e)}")
    
    # Search QA cache via ChatMessage model
    try:
        qa_messages = ChatMessage.objects.filter(
            message_type='bot',
            content__icontains='10 fantastic products'
        )
        qa_count = qa_messages.count()
        logger.info(f"QA cache (ChatMessage): Found {qa_count} entries")
        total_found += qa_count
    except Exception as e:
        logger.error(f"Error searching QA cache: {str(e)}")
    
    # Search vector cache
    try:
        # Get all entries and search manually
        all_entries = vector_qa_cache.get_all_entries()
        vector_count = sum(1 for entry in all_entries if "10 fantastic products" in entry.get('answer', ''))
        logger.info(f"Vector cache: Found {vector_count} entries")
        total_found += vector_count
    except Exception as e:
        logger.error(f"Error searching vector cache: {str(e)}")
    
    logger.info(f"=== Total problematic entries found: {total_found} ===")
    return total_found

def main():
    """Main function to clear all caches"""
    logger.info("=== Starting comprehensive cache clearing ===")
    
    # First, search for the problematic content
    initial_count = search_all_caches()
    
    if initial_count == 0:
        logger.info("No problematic entries found. Exiting.")
        return
    
    # Clear all cache types
    results = []
    results.append(("Django Cache", clear_django_cache()))
    results.append(("QA Cache", clear_qa_cache()))
    results.append(("Vector Cache", clear_vector_cache()))
    results.append(("ChatMessage Model", clear_chatbot_model_cache()))
    
    # Verify clearing
    final_count = search_all_caches()
    
    logger.info("\n=== Cache Clearing Results ===")
    for cache_name, success in results:
        status = "✓ Success" if success else "✗ Failed"
        logger.info(f"{cache_name}: {status}")
    
    logger.info(f"\n=== Summary ===")
    logger.info(f"Initial problematic entries: {initial_count}")
    logger.info(f"Remaining problematic entries: {final_count}")
    logger.info(f"Entries removed: {initial_count - final_count}")
    
    if final_count == 0:
        logger.info("✓ All problematic entries have been removed!")
    else:
        logger.warning(f"⚠ {final_count} problematic entries may still exist")

if __name__ == "__main__":
    main()