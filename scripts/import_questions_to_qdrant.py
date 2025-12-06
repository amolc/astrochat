#!/usr/bin/env python
"""
Script to import questions from text files to Qdrant question bank
"""

import os
import sys
import glob
import logging
import argparse
from typing import List, Dict, Any

# Add parent directory to path to import from chatbot package
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from chatbot.question_bank_service import QuestionBankService

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def parse_question_file(file_path: str) -> List[Dict[str, Any]]:
    """
    Parse a question file and extract questions
    
    Format expected:
    1. Question one?
    2. Question two?
    ...
    
    Returns a list of dictionaries with question and category
    """
    questions = []
    category = os.path.basename(file_path).replace('ivybears_questions_', '').replace('.txt', '')
    
    # Clean up category name
    if '_' in category:
        parts = category.split('_')
        if parts[0].isdigit():
            category = '_'.join(parts[1:])
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            # Remove number prefix if present
            if '. ' in line[:10]:  # Look for numbering in first 10 chars
                parts = line.split('. ', 1)
                if parts[0].isdigit():
                    line = parts[1]
            
            questions.append({
                "question": line,
                "answer": "",  # Empty answer to be filled later
                "category": category,
                "tags": [category]
            })
            
        logger.info(f"Parsed {len(questions)} questions from {file_path}")
        return questions
        
    except Exception as e:
        logger.error(f"Error parsing file {file_path}: {str(e)}")
        return []

def main():
    parser = argparse.ArgumentParser(description='Import questions from text files to Qdrant')
    parser.add_argument('--data-dir', type=str, default='../data',
                        help='Directory containing question files')
    parser.add_argument('--pattern', type=str, default='ivybears_questions_*.txt',
                        help='File pattern to match')
    parser.add_argument('--dry-run', action='store_true',
                        help='Parse files but do not import to Qdrant')
    
    args = parser.parse_args()
    
    # Find all question files
    data_dir = os.path.abspath(args.data_dir)
    file_pattern = os.path.join(data_dir, args.pattern)
    files = glob.glob(file_pattern)
    
    if not files:
        logger.error(f"No files found matching pattern {file_pattern}")
        return
    
    logger.info(f"Found {len(files)} question files")
    
    # Parse all files
    all_questions = []
    for file_path in files:
        questions = parse_question_file(file_path)
        all_questions.extend(questions)
    
    logger.info(f"Total questions parsed: {len(all_questions)}")
    
    if args.dry_run:
        logger.info("Dry run mode - not importing to Qdrant")
        return
    
    # Import to Qdrant
    try:
        question_bank = QuestionBankService()
        success, errors = question_bank.bulk_import_questions(all_questions)
        logger.info(f"Import completed: {success} succeeded, {errors} failed")
    except Exception as e:
        logger.error(f"Error importing questions to Qdrant: {str(e)}")

if __name__ == "__main__":
    main()