#!/usr/bin/env python3
"""
Script to search for and delete the old "I have 10 fantastic IvyBears products" message
from the question bank collection.
"""

import os
import sys
import django
from django.conf import settings

# Add the project directory to the path
sys.path.append('/Users/amolc/2025/ivybears-chatbot')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ivybears.settings')
django.setup()

from chatbot.question_bank_service import QuestionBankService
from openai import OpenAI
from qdrant_client.http import models
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def search_and_delete_old_questions():
    """Search for and delete questions containing the old message"""
    
    # Initialize question bank service
    qbs = QuestionBankService()
    
    # Search terms to look for the old message
    search_terms = [
        "How many products does Ivybears have?",
        "What products do you offer?",
        "Tell me about your product range",
        "Which IvyBears products are available?"
    ]
    
    old_message_indicators = [
        "I have 10 fantastic IvyBears products",
        "IvyBears Product Overview",
        "Product Range:",
        "100% vegan gummy bears",
        "Laboratory tested quality",
        "Made in Germany"
    ]
    
    total_deleted = 0
    
    logger.info("=== Searching Question Bank for old messages ===")
    
    try:
        # Get collection info
        collections = qbs.client.get_collections()
        collection_names = [col.name for col in collections.collections]
        
        if "question_bank" not in collection_names:
            logger.warning("Question bank collection doesn't exist")
            return 0
            
        logger.info("Question bank collection exists")
        
        # Search for each question term
        for search_term in search_terms:
            logger.info(f"Searching for questions similar to: '{search_term}'")
            
            # Find matching questions
            result = qbs.find_answer(search_term, threshold=0.7)
            
            if result:
                logger.info(f"Found potential match with similarity score: {result['similarity_score']}")
                logger.info(f"Question: {result['question']}")
                logger.info(f"Answer preview: {result['answer'][:200]}...")
                
                # Check if the answer contains old message indicators
                answer_text = result['answer']
                found_old = False
                
                for indicator in old_message_indicators:
                    if indicator in answer_text:
                        logger.warning(f"Found OLD MESSAGE indicator: '{indicator}'")
                        found_old = True
                        break
                
                if found_old:
                    logger.warning(f"Deleting question with ID: {result['id']}")
                    
                    # Delete this question
                    if qbs.delete_question(result['id']):
                        logger.info(f"Successfully deleted question {result['id']}")
                        total_deleted += 1
                    else:
                        logger.error(f"Failed to delete question {result['id']}")
            else:
                logger.info(f"No matching questions found for '{search_term}'")
    
    except Exception as e:
        logger.error(f"Error searching question bank: {e}")
    
    logger.info(f"\n=== SUMMARY ===")
    logger.info(f"Total old questions deleted: {total_deleted}")
    
    return total_deleted

def search_all_questions():
    """Search through all questions in the question bank"""
    
    qbs = QuestionBankService()
    
    old_message_indicators = [
        "I have 10 fantastic IvyBears products",
        "IvyBears Product Overview",
        "Product Range:",
        "100% vegan gummy bears",
        "Laboratory tested quality",
        "Made in Germany"
    ]
    
    total_found = 0
    total_deleted = 0
    
    logger.info("=== Searching All Questions in Question Bank ===")
    
    try:
        # Get all points from the question bank collection
        scroll_result, next_offset = qbs.client.scroll(
            collection_name="question_bank",
            limit=1000,  # Get up to 1000 questions
            with_payload=True,
            with_vectors=False
        )
        
        logger.info(f"Found {len(scroll_result)} questions in question bank")
        
        # Check each question
        for point in scroll_result:
            payload = point.payload
            question_text = payload.get("question", "")
            answer_text = payload.get("answer", "")
            
            # Check if answer contains old message indicators
            found_old = False
            for indicator in old_message_indicators:
                if indicator in answer_text:
                    found_old = True
                    break
            
            if found_old:
                total_found += 1
                logger.warning(f"Found OLD MESSAGE in question bank!")
                logger.warning(f"Question: {question_text}")
                logger.warning(f"Answer preview: {answer_text[:200]}...")
                logger.warning(f"Question ID: {point.id}")
                
                # Delete this question
                if qbs.delete_question(point.id):
                    logger.info(f"Successfully deleted question {point.id}")
                    total_deleted += 1
                else:
                    logger.error(f"Failed to delete question {point.id}")
        
        logger.info(f"\nTotal old questions found: {total_found}")
        logger.info(f"Total old questions deleted: {total_deleted}")
        
    except Exception as e:
        logger.error(f"Error searching all questions: {e}")
    
    return total_deleted

if __name__ == "__main__":
    print("Starting question bank cleanup...")
    
    # First try targeted search
    deleted_count = search_and_delete_old_questions()
    
    if deleted_count == 0:
        print("No old questions found in targeted search. Searching all questions...")
        deleted_count = search_all_questions()
    
    print(f"Successfully removed {deleted_count} old questions from question bank!")
    print("Question bank cleanup complete!")