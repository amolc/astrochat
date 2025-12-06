#!/usr/bin/env python3
"""
Direct cache clearing script for IvyBears Chatbot
"""

import os
import sys
import django
import logging

# Set up Django environment
sys.path.append('/Users/amolc/2025/ivybears-chatbot')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ivybears.settings')
django.setup()

from django.core.cache import cache
from chatbot.models import QuestionBank

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def main():
    """Main function to clear caches"""
    logger.info("=== Starting cache clearing process ===")
    
    # Search QuestionBank for problematic content
    logger.info("Searching QuestionBank for '10 fantastic products'...")
    
    try:
        # Find all QuestionBank entries with the problematic content
        problematic_questions = QuestionBank.objects.filter(
            answer__icontains='10 fantastic products'
        )
        
        count = problematic_questions.count()
        logger.info(f"Found {count} QuestionBank entries with '10 fantastic products'")
        
        if count > 0:
            # Delete these entries
            deleted_count = problematic_questions.delete()[0]
            logger.info(f"✓ Deleted {deleted_count} QuestionBank entries")
        else:
            logger.info("No problematic QuestionBank entries found")
            
    except Exception as e:
        logger.error(f"✗ Error searching/deleting QuestionBank: {str(e)}")
    
    # Clear Django cache
    logger.info("Clearing Django cache...")
    try:
        cache.clear()
        logger.info("✓ Django cache cleared successfully")
    except Exception as e:
        logger.error(f"✗ Error clearing Django cache: {str(e)}")
    
    logger.info("=== Cache clearing completed ===")

if __name__ == "__main__":
    main()