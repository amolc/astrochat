#!/usr/bin/env python3
"""
Final cleanup script to ensure all traces of the old message are removed
"""

import os
import sys
import django
from django.conf import settings

# Add the project directory to the path
sys.path.append('/Users/amolc/2025/ivybears-chatbot')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ivybears.settings')
django.setup()

from chatbot.vector_service import VectorDatabaseService
from chatbot.question_bank_service import QuestionBankService
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def final_cleanup():
    """Perform final cleanup of all collections"""
    
    logger.info("=== FINAL CLEANUP - Removing all traces of old messages ===")
    
    # Clear vector database collections
    vector_service = VectorDatabaseService()
    
    # Clear chat message logs
    logger.info("Clearing chat message logs collection...")
    vector_service.clear_collection()
    logger.info("Chat message logs cleared!")
    
    # Clear documents collection
    logger.info("Clearing documents collection...")
    vector_service.clear_collection(collection_name="documents")
    logger.info("Documents collection cleared!")
    
    # Clear ADA knowledgebase
    logger.info("Clearing ADA knowledgebase collection...")
    vector_service.clear_ada_knowledgebase()
    logger.info("ADA knowledgebase cleared!")
    
    # Clear question bank
    logger.info("Clearing question bank collection...")
    question_bank = QuestionBankService()
    
    try:
        # Get all questions and delete them
        scroll_result, next_offset = question_bank.client.scroll(
            collection_name="question_bank",
            limit=1000,
            with_payload=True,
            with_vectors=False
        )
        
        deleted_count = 0
        for point in scroll_result:
            if question_bank.delete_question(point.id):
                deleted_count += 1
        
        logger.info(f"Deleted {deleted_count} questions from question bank")
        
    except Exception as e:
        logger.error(f"Error clearing question bank: {e}")
    
    logger.info("=== FINAL CLEANUP COMPLETE ===")
    logger.info("All collections have been cleared of old messages!")

if __name__ == "__main__":
    print("Starting final cleanup...")
    final_cleanup()
    print("Final cleanup complete!")