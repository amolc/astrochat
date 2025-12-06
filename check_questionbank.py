#!/usr/bin/env python3
"""
Simple script to check and clear QuestionBank entries with problematic content
"""

import os
import sys
import django

# Set up Django environment
sys.path.append('/Users/amolc/2025/ivybears-chatbot')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ivybears.settings')
django.setup()

from chatbot.models import QuestionBank

def main():
    print("=== QuestionBank Cache Clearing ===")
    
    # Search for problematic content
    print("Searching QuestionBank for '10 fantastic products'...")
    
    try:
        # Find all QuestionBank entries with the problematic content
        problematic_questions = QuestionBank.objects.filter(
            answer__icontains='10 fantastic products'
        )
        
        count = problematic_questions.count()
        print(f"Found {count} QuestionBank entries with '10 fantastic products'")
        
        if count > 0:
            print("Entries found:")
            for q in problematic_questions:
                print(f"  - ID: {q.id}, Question: {q.question[:50]}..., Answer: {q.answer[:50]}...")
            
            # Delete these entries
            confirm = input(f"Delete these {count} entries? (y/n): ")
            if confirm.lower() == 'y':
                deleted_count = problematic_questions.delete()[0]
                print(f"✓ Deleted {deleted_count} QuestionBank entries")
            else:
                print("Deletion cancelled")
        else:
            print("No problematic QuestionBank entries found")
            
    except Exception as e:
        print(f"✗ Error: {str(e)}")
    
    print("=== Process completed ===")

if __name__ == "__main__":
    main()