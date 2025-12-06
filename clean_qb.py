#!/usr/bin/env python3
"""
Script to clean HTML content from the question bank
"""

import os
import sys
import django
from bs4 import BeautifulSoup

def clean_html(text):
    """Remove HTML tags from text"""
    if not text:
        return text
    soup = BeautifulSoup(text, 'html.parser')
    return soup.get_text()

def main():
    # Add the project directory to the Python path
    sys.path.insert(0, '/Users/amolc/2025/ivybears-chatbot')
    
    # Set up Django environment
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ivybears.settings')
    django.setup()
    
    from chatbot.models import QuestionBank
    
    # Find questions with HTML content
    questions_with_html = []
    all_questions = QuestionBank.objects.all()
    
    for question in all_questions:
        if question.question and ('<' in question.question or '>' in question.question):
            questions_with_html.append(question)
        elif question.answer and ('<' in question.answer or '>' in question.answer):
            questions_with_html.append(question)
    
    print(f"Found {len(questions_with_html)} questions with HTML content")
    
    # Clean HTML content
    cleaned_count = 0
    for question in questions_with_html:
        old_question = question.question
        old_answer = question.answer
        
        if old_question and ('<' in old_question or '>' in old_question):
            question.question = clean_html(old_question)
            print(f"Cleaned question: {old_question[:50]}... -> {question.question[:50]}...")
        
        if old_answer and ('<' in old_answer or '>' in old_answer):
            question.answer = clean_html(old_answer)
            print(f"Cleaned answer: {old_answer[:50]}... -> {question.answer[:50]}...")
        
        question.save()
        cleaned_count += 1
    
    print(f"Cleaned {cleaned_count} questions")
    
    # Look for specific problematic questions
    ivy_questions = QuestionBank.objects.filter(question__icontains='Ivybears')
    if ivy_questions.exists():
        print(f"Found {ivy_questions.count()} questions about Ivybears:")
        for q in ivy_questions:
            print(f"  ID: {q.id}, Question: {q.question[:100]}")
            if 'product' in q.question.lower():
                print(f"  Deleting question about products: {q.question}")
                q.delete()
                print("  Deleted!")

if __name__ == '__main__':
    main()