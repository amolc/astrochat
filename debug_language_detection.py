#!/usr/bin/env python3
"""
Debug script to test language detection in detail
"""

import requests
import json

def test_language_detection():
    """Test language detection with detailed debugging"""
    
    base_url = "http://localhost:8000/api/chat/"
    
    # Test cases with different languages
    test_cases = [
        {
            "query": "Hello, how are you?",
            "expected_lang": "en",
            "description": "English"
        },
        {
            "query": "Hola, ¿cómo estás?",
            "expected_lang": "es", 
            "description": "Spanish"
        },
        {
            "query": "Bonjour, comment allez-vous?",
            "expected_lang": "fr",
            "description": "French"
        },
        {
            "query": "Hallo, wie geht es dir?",
            "expected_lang": "de",
            "description": "German"
        }
    ]
    
    print("Testing language detection with detailed debugging...")
    print("=" * 70)
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\nTest {i}: {test_case['description']}")
        print(f"Query: {test_case['query']}")
        print(f"Expected language: {test_case['expected_lang']}")
        
        try:
            # Test without explicit lang parameter
            response = requests.post(base_url, json={
                "query": test_case["query"],
                "assist_name": "Ada"
            })
            
            if response.status_code == 200:
                data = response.json()
                
                print(f"✅ Response received successfully!")
                print(f"   Detected language: {data.get('language', 'NOT FOUND')}")
                print(f"   lang parameter: {data.get('lang', 'NOT FOUND')}")
                print(f"   query: {data.get('query', 'NOT FOUND')}")
                
                # Check if language detection worked
                detected_lang = data.get('language', '').split('-')[0]  # Extract language part
                expected_lang = test_case['expected_lang']
                
                if detected_lang == expected_lang:
                    print(f"✅ Language detection CORRECT: {detected_lang}")
                else:
                    print(f"❌ Language detection INCORRECT: expected {expected_lang}, got {detected_lang}")
                    
                # Test explicit lang parameter
                print(f"\n   Testing with explicit lang='{expected_lang}':")
                response2 = requests.post(base_url, json={
                    "query": test_case["query"],
                    "assist_name": "Ada", 
                    "lang": expected_lang
                })
                
                if response2.status_code == 200:
                    data2 = response2.json()
                    explicit_lang = data2.get('language', '')
                    print(f"   With explicit lang: {explicit_lang}")
                    
                    if explicit_lang == f"{expected_lang}-{'US' if expected_lang == 'en' else expected_lang.upper()}":
                        print(f"✅ Explicit lang parameter working correctly!")
                    else:
                        print(f"❌ Explicit lang parameter not working as expected")
                
            else:
                print(f"❌ Request failed with status {response.status_code}")
                print(f"   Response: {response.text}")
                
        except Exception as e:
            print(f"❌ Error: {str(e)}")
        
        print("-" * 50)
    
    # Test the translation service directly
    print("\nTesting translation service language detection directly...")
    print("-" * 50)
    
    try:
        # Test the language detection endpoint
        detection_url = "http://localhost:8000/api/detect-language/"
        
        for test_case in test_cases:
            response = requests.post(detection_url, json={
                "text": test_case["query"]
            })
            
            if response.status_code == 200:
                data = response.json()
                detected = data.get('language', 'NOT FOUND')
                print(f"'{test_case['query'][:30]}...' -> {detected}")
            else:
                print(f"Detection failed for '{test_case['query'][:30]}...': {response.status_code}")
                
    except Exception as e:
        print(f"❌ Error testing detection endpoint: {str(e)}")

if __name__ == "__main__":
    test_language_detection()