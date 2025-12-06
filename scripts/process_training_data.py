#!/usr/bin/env python3
"""
Training Data Processing Script for IvyBears Chatbot

This script processes training data files and:
1. Extracts meaningful questions from file titles
2. Reads and processes the content
3. Summarizes the content to 400-500 words
4. Adds questions directly to the question bank database

Usage:
    python scripts/process_training_data.py "path/to/file.txt"
    python scripts/process_training_data.py "path/to/directory/"
"""

import os
import sys
import argparse
import re
from pathlib import Path
import openai
from typing import List, Dict, Any

# Add the project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Django setup
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ivybears.settings')
import django
django.setup()

# Import after Django setup
from chatbot.question_bank_service import QuestionBankService


class TrainingDataProcessor:
    def __init__(self):
        self.question_bank = QuestionBankService()
        self.openai_client = openai.OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
    
    def extract_question_from_title(self, title):
        """
        Extract a meaningful question from the file title.
        """
        # Remove common prefixes and file extensions
        title = title.replace('shop.bodybuilding.com-', '')
        title = title.replace('.txt', '')
        
        # Convert to a question format
        if 'how to' in title.lower():
            return title + "?"
        elif 'what' in title.lower() or 'why' in title.lower() or 'when' in title.lower():
            return title + "?"
        elif 'types of' in title.lower():
            return f"What are the {title.lower()}?"
        elif 'ways' in title.lower():
            return f"What are the {title.lower()}?"
        elif 'benefits' in title.lower():
            return f"What are the {title.lower()}?"
        elif 'guide' in title.lower():
            return f"Can you provide a {title.lower()}?"
        else:
            # For other titles, create a general question
            return f"What should I know about {title.lower()}?"
    
    def summarize_content(self, content, target_words=450):
        """
        Summarize content to target word count using OpenAI API
        """
        try:
            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {
                        "role": "system",
                        "content": f"You are a helpful assistant that summarizes fitness and nutrition content. Provide a comprehensive summary in approximately {target_words} words that covers all key points, benefits, and practical information from the original text."
                    },
                    {
                        "role": "user",
                        "content": f"Please summarize this content in approximately {target_words} words:\n\n{content}"
                    }
                ],
                max_tokens=int(target_words * 1.5),  # Allow some buffer
                temperature=0.3
            )
            
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"Error summarizing content: {e}")
            return "Error generating summary. Please review the original content."
    
    def process_file(self, file_path: str) -> bool:
        """
        Process a single training data file and add to question bank
        Returns True if successful, False otherwise
        """
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read().strip()
            
            if not content:
                print(f"Warning: Empty file {file_path}")
                return False
            
            # Extract question from filename
            filename = os.path.basename(file_path)
            question = self.extract_question_from_title(filename)
            
            print(f"Processing: {question}")
            
            # Check if similar question already exists
            print(f"Checking for similar questions...")
            existing_question = self.question_bank.find_answer(question, threshold=0.85)
            
            if existing_question:
                print(f"⚠️  Similar question already exists (similarity: {existing_question['similarity_score']:.3f})")
                print(f"   Existing: {existing_question['question']}")
                print(f"   Skipping file: {filename}")
                return False
            
            # Summarize content
            print(f"Summarizing content...")
            answer = self.summarize_content(content)
            
            # Add to question bank
            entry_id = self.question_bank.add_question(
                question=question,
                answer=answer,
                category="FITNESS & NUTRITION",
                tags=["training-data", "imported", "bodybuilding"]
            )
            
            print(f"✓ Successfully added to question bank with ID: {entry_id}")
            return True
            
        except Exception as e:
            print(f"Error processing {file_path}: {e}")
            return False
    
    def process_directory(self, directory_path: str) -> Dict[str, int]:
        """
        Process all .txt files in a directory
        Returns dictionary with success and error counts
        """
        results = {"success": 0, "error": 0}
        
        directory = Path(directory_path)
        if not directory.exists() or not directory.is_dir():
            print(f"Error: {directory_path} is not a valid directory")
            return results
        
        txt_files = list(directory.glob("*.txt"))
        if not txt_files:
            print(f"No .txt files found in {directory_path}")
            return results
        
        print(f"Found {len(txt_files)} .txt files to process")
        
        for file_path in txt_files:
            if self.process_file(str(file_path)):
                results["success"] += 1
            else:
                results["error"] += 1
        
        return results
    



def main():
    parser = argparse.ArgumentParser(description='Process training data files and add to question bank')
    parser.add_argument('path', help='Path to file or directory to process')
    
    args = parser.parse_args()
    
    # Validate OpenAI API key
    if not os.getenv('OPENAI_API_KEY'):
        print("Error: OPENAI_API_KEY environment variable not set")
        sys.exit(1)
    
    processor = TrainingDataProcessor()
    path = Path(args.path)
    
    if not path.exists():
        print(f"Error: {args.path} does not exist")
        sys.exit(1)
    
    if path.is_file():
        print(f"Processing single file: {args.path}")
        success = processor.process_file(str(path))
        if success:
            print(f"\n✓ Successfully processed 1 file")
        else:
            print(f"\n✗ Failed to process file")
            sys.exit(1)
    
    elif path.is_dir():
        print(f"Processing directory: {args.path}")
        results = processor.process_directory(str(path))
        
        print(f"\n📊 Processing Results:")
        print(f"✓ Successfully processed: {results['success']} files")
        print(f"✗ Failed to process: {results['error']} files")
        print(f"📝 Total files processed: {results['success'] + results['error']}")
        
        if results['error'] > 0:
            sys.exit(1)
    
    else:
        print(f"Error: {args.path} is not a valid file or directory")
        sys.exit(1)


if __name__ == "__main__":
    main()