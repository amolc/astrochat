#!/usr/bin/env python3
"""
Simple cache clearing script for IvyBears Chatbot
This script clears caches that might contain the problematic "10 fantastic products" answer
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

from chatbot.vector_cache_service import vector_qa_cache
from chatbot.models import QuestionBank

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

def clear_vector_cache():
    """Clear the vector database cache"""
    try:
        logger.info("Searching for entries with '10 fantastic products' in vector cache...")
        
        # Get all entries and search manually
        all_entries = vector_qa_cache.get_all_entries()
        problematic_entries = []
        
        for entry in all_entries:
            if "10 fantastic products" in entry.get('answer', ''):
                problematic_entries.append(entry['id'])
        
        # Delete found entries
        deleted_count = 0
        for entry_id in problematic_entries:
            if vector_qa_cache.delete_entry(entry_id):
                deleted_count += 1
        
        logger.info(f"✓ Deleted {deleted_count} entries from vector cache")
        return True
    except Exception as e:
        logger.error(f"✗ Error clearing vector cache: {str(e)}")
        return False

def clear_question_bank():
    """Clear QuestionBank entries with problematic content"""
    try:
        logger.info("Searching for QuestionBank entries with '10 fantastic products'...")
        
        # Find all QuestionBank entries with the problematic content
        problematic_questions = QuestionBank.objects.filter(
            answer__icontains='10 fantastic products'
        )
        
        count = problematic_questions.count()
        
        # Delete these entries
        deleted_count = problematic_questions.delete()[0]
        
        logger.info(f"✓ Deleted {deleted_count} QuestionBank entries")
        return True
    except Exception as e:
        logger.error(f"✗ Error clearing QuestionBank: {str(e)}")
        return False

def search_all_caches():
    """Search all caches for the problematic answer"""
    logger.info("=== Searching for '10 fantastic products' in all caches ===")
    
    total_found = 0
    
    # Search QuestionBank
    try:
        qb_count = QuestionBank.objects.filter(
            answer__icontains='10 fantastic products'
        ).count()
        logger.info(f"QuestionBank: Found {qb_count} entries")
        total_found += qb_count
    except Exception as e:
        logger.error(f"Error searching QuestionBank: {str(e)}")
    
    # Search vector cache
    try:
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
    results.append(("Vector Cache", clear_vector_cache()))
    results.append(("QuestionBank", clear_question_bank()))
    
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