#!/usr/bin/env python3
"""
Debug script to test product recommendation logic for "back to school" question
"""
import os
import sys
import django

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ivybears.settings')
django.setup()

from chatbot.ada_product_recommendations import AdaProductRecommendationService

def test_product_recommendations():
    """Test the product recommendation service with the back to school question"""
    
    # Initialize the recommendation service
    recommender = AdaProductRecommendationService()
    
    # Test question
    question = "What is good to eat for back to school?"
    
    print("=" * 60)
    print(f"Testing question: '{question}'")
    print("=" * 60)
    
    # Test the analyze_query method
    print("\n1. Analyzing query...")
    relevant_categories = recommender.analyze_query(question)
    print(f"Found categories: {relevant_categories}")
    
    # Test the full recommendation generation
    print("\n2. Generating recommendations...")
    recommendations = recommender.get_recommendations_for_query(question, "en")
    
    if recommendations:
        print(f"Recommendations generated ({len(recommendations)} characters):")
        print("-" * 40)
        print(recommendations)
        print("-" * 40)
    else:
        print("❌ No recommendations generated")
    
    # Debug: Check what keywords are in the question
    print("\n3. Debugging keyword matching...")
    question_lower = question.lower()
    print(f"Question (lowercase): '{question_lower}'")
    
    # Check each product's keywords
    print("\nChecking product keywords against question:")
    for category, product_info in recommender.product_mapping.items():
        matched_keywords = []
        for keyword in product_info["keywords"]:
            if keyword.lower() in question_lower:
                matched_keywords.append(keyword)
        
        if matched_keywords:
            print(f"✅ {category}: Matched keywords: {matched_keywords}")
        else:
            # Show some keywords that might be relevant
            relevant_keywords = [kw for kw in product_info["keywords"] if 
                               any(word in kw.lower() for word in ['nutrition', 'health', 'vitamin', 'supplement'])]
            if relevant_keywords:
                print(f"🤔 {category}: Potentially relevant keywords: {relevant_keywords[:3]}")
    
    # Check general terms
    print("\n4. Checking general terms mapping:")
    for term, categories in recommender.general_terms.items():
        if term in question_lower:
            print(f"✅ General term '{term}' -> {categories}")
    
    # Test with some variations that might trigger recommendations
    print("\n5. Testing variations that might trigger recommendations:")
    test_questions = [
        "What vitamins should kids take for back to school?",
        "What supplements are good for students?", 
        "How can I boost my child's immunity for school?",
        "What nutrition do kids need for school?",
        "Tell me about your products for children"
    ]
    
    for test_question in test_questions:
        print(f"\nTesting: '{test_question}'")
        categories = recommender.analyze_query(test_question)
        if categories:
            print(f"  ✅ Found categories: {categories}")
            recs = recommender.get_recommendations_for_query(test_question, "en")
            if recs:
                print(f"  ✅ Generated {len(recs)} characters of recommendations")
            else:
                print(f"  ❌ No recommendations generated")
        else:
            print(f"  ❌ No categories found")

if __name__ == "__main__":
    test_product_recommendations()