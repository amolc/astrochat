#!/usr/bin/env python3
"""
Quick cache test for Ada chatbot with key beauty and wellness questions
"""

import requests
import time

def test_ada_chatbot(question, session_id):
    """Test the Ada chatbot with a specific question"""
    url = "http://127.0.0.1:8000/api/chat/"
    headers = {"Content-Type": "application/json"}
    
    payload = {
        "question": question,
        "assist_name": "Ada",
        "session_id": session_id
    }
    
    try:
        response = requests.post(url, headers=headers, json=payload)
        if response.status_code == 200:
            return response.json()
        else:
            return None
    except Exception as e:
        print(f"Error: {e}")
        return None

def main():
    """Test key beauty and wellness questions to populate cache"""
    
    # Key questions that represent the most common beauty and wellness topics
    key_questions = [
        # Product Count Questions (5)
        "How many products does IvyBears have?",
        "Wie viele Produkte hat IvyBears?",
        "What products do you offer?",
        "Tell me about your product range",
        "Which IvyBears products are available?",
        
        # Hair Care (15)
        "How can I make my hair grow faster?",
        "What vitamins are best for hair growth?",
        "Why is my hair falling out so much?",
        "How long does it take to see results from hair vitamins?",
        "What are the benefits of IvyBears Hair Vitamins?",
        "How do I reduce hair breakage?",
        "What's the best treatment for dry hair?",
        "How can I get thicker hair naturally?",
        "Can stress cause hair loss?",
        "What foods help with hair health?",
        "How important is scalp health for hair growth?",
        "What causes split ends and how to prevent them?",
        "How can I protect my hair from heat damage?",
        "What hairstyles are best for hair growth?",
        "Is it normal to lose hair every day?",
        
        # Skin Care (15)
        "What's the best skincare routine for beginners?",
        "How can I get glowing skin naturally?",
        "What vitamins are essential for skin health?",
        "What are the benefits of IvyBears Skin Vitamins?",
        "How can I reduce dark spots on my face?",
        "What causes acne and how to prevent it?",
        "How much water should I drink for healthy skin?",
        "What foods are good for clear skin?",
        "What's the importance of sunscreen?",
        "How do I choose the right moisturizer?",
        "What are the signs of aging skin?",
        "How can I minimize pores naturally?",
        "How often should I exfoliate my skin?",
        "What ingredients should I avoid in skincare?",
        "How can I reduce under-eye bags?",
        
        # Nail Care (10)
        "How can I strengthen my nails naturally?",
        "What vitamins help nail growth?",
        "What are the benefits of IvyBears Nail Vitamins?",
        "What causes brittle nails?",
        "What foods promote healthy nails?",
        "How fast do nails grow normally?",
        "What are signs of unhealthy nails?",
        "How can I make my nails grow faster?",
        "Can vitamins really improve nail appearance?",
        "How does hydration affect nail health?",
        
        # General Wellness (15)
        "How can I boost my energy naturally?",
        "What are the benefits of taking vitamins daily?",
        "How do I know if I have vitamin deficiencies?",
        "What's the best time to take vitamins?",
        "How can I improve my sleep quality naturally?",
        "What foods boost the immune system?",
        "How much sleep do adults really need?",
        "What are the signs of stress on the body?",
        "How can I reduce stress naturally?",
        "What vitamins support brain health?",
        "How important is hydration for health?",
        "How can I improve my concentration naturally?",
        "What are adaptogens and how do they work?",
        "How can I boost my mood naturally?",
        "What are signs of good health?",
        
        # Beauty Supplements (10)
        "Do beauty supplements really work?",
        "How long before I see results from beauty vitamins?",
        "What's the difference between topical and ingestible beauty products?",
        "Are gummy vitamins as effective as pills?",
        "What should I look for in beauty supplements?",
        "Can I take multiple beauty supplements together?",
        "What are the best vitamins for anti-aging?",
        "How do I choose the right beauty supplement for me?",
        "Are there side effects to beauty vitamins?",
        "What makes IvyBears different from other brands?",
    ]
    
    total_questions = len(key_questions)
    successful = 0
    cached = 0
    
    print(f"🐻 Testing {total_questions} key beauty & wellness questions with Ada...")
    print("=" * 60)
    
    for i, question in enumerate(key_questions, 1):
        print(f"\n[{i:2d}/{total_questions}] {question}")
        
        # Test the question
        result = test_ada_chatbot(question, f"quick-test-{i}")
        
        if result:
            successful += 1
            is_cached = result.get('cached', False)
            if is_cached:
                cached += 1
                status = "📦 CACHED"
            else:
                status = "🆕 NEW"
            
            response_time = result.get('response_time', 0)
            similarity = result.get('cache_similarity', 0)
            print(f"         ✅ {status} (similarity: {similarity:.3f}, time: {response_time:.2f}s)")
            
            # Show preview for product-related questions
            if any(word in question.lower() for word in ['product', 'produkte', 'ivy']):
                answer_preview = result.get('answer', '')[:80]
                if len(result.get('answer', '')) > 80:
                    answer_preview += "..."
                print(f"         📝 Preview: {answer_preview}")
        else:
            print(f"         ❌ Failed")
        
        # Small delay to avoid overwhelming the server
        time.sleep(0.2)
        
        # Progress update every 10 questions
        if i % 10 == 0:
            print(f"\n📊 Progress: {i}/{total_questions} completed")
            print(f"    ✅ Successful: {successful}")
            print(f"    📦 Cached: {cached}")
            print("-" * 40)
    
    # Final summary
    print("\n" + "=" * 60)
    print("🏁 QUICK CACHE TEST COMPLETE!")
    print("=" * 60)
    print(f"Total questions tested: {total_questions}")
    print(f"Successful responses: {successful}")
    print(f"Cached responses: {cached}")
    print(f"Success rate: {(successful/total_questions)*100:.1f}%")
    print(f"Cache hit rate: {(cached/successful)*100:.1f}%")
    
    if successful == total_questions:
        print("\n🎉 All questions processed successfully!")
        print("🐻 Ada's cache is now populated with key beauty & wellness knowledge!")
    else:
        print(f"\n⚠️  {total_questions - successful} questions failed")
    
    print("\n✅ The most important beauty and wellness questions are now cached!")

if __name__ == "__main__":
    print("🚀 Ada Chatbot Quick Cache Test")
    print("Testing key beauty & wellness questions to populate cache efficiently")
    print()
    
    # Check if server is running
    try:
        response = requests.get("http://127.0.0.1:8000/api/chat/", timeout=5)
        print("✅ Django server is accessible")
    except:
        print("❌ Django server is not accessible. Please start it first with:")
        print("   python manage.py runserver")
        exit(1)
    
    main()