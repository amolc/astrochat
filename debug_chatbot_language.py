#!/usr/bin/env python3
"""
Debug script to understand why chatbot language detection is failing
"""

import requests
import json
import time

def debug_chatbot_language():
    """Debug the chatbot language detection issue step by step"""
    
    base_url = "http://localhost:8000"
    
    # Test cases for different languages
    test_cases = [
        {
            "query": "Hello, how are you?",
            "expected": "en"
        },
        {
            "query": "Hola, ¿cómo estás?",
            "expected": "es"
        },
        {
            "query": "Bonjour, comment allez-vous?",
            "expected": "fr"
        },
        {
            "query": "Hallo, wie geht es dir?",
            "expected": "de"
        }
    ]
    
    print("Debugging chatbot language detection...")
    print("=" * 60)
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\nTest {i}: {test_case['query']}")
        print("-" * 40)
        
        # Step 1: Test direct language detection
        print("Step 1: Direct language detection")
        payload = {"text": test_case["query"]}
        try:
            response = requests.post(f"{base_url}/api/detect-language/", json=payload)
            if response.status_code == 200:
                data = response.json()
                direct_detected = data.get('language', 'NOT FOUND')
                print(f"   Direct detection: {direct_detected}")
            else:
                print(f"   Direct detection failed: {response.status_code}")
                direct_detected = None
        except Exception as e:
            print(f"   Direct detection error: {str(e)}")
            direct_detected = None
        
        # Step 2: Test chatbot response
        print("Step 2: Chatbot response")
        payload = {
            "query": test_case["query"],
            "session_id": f"debug_session_{i}",
            "assist_name": "ada"
        }
        
        try:
            response = requests.post(f"{base_url}/api/chat/", json=payload)
            
            if response.status_code == 200:
                data = response.json()
                chatbot_language = data.get('language', 'NOT FOUND')
                cached = data.get('cached', False)
                print(f"   Chatbot language: {chatbot_language}")
                print(f"   Cached: {cached}")
                
                if chatbot_language.startswith(test_case["expected"]):
                    print(f"   ✅ Chatbot language CORRECT")
                else:
                    print(f"   ❌ Chatbot language INCORRECT: expected {test_case['expected']}-XX, got {chatbot_language}")
            else:
                print(f"   ❌ Chatbot request failed: {response.status_code}")
                print(f"   Response: {response.text}")
                
        except Exception as e:
            print(f"   ❌ Chatbot request error: {str(e)}")
        
        # Small delay between tests
        time.sleep(0.5)

if __name__ == "__main__":
    debug_chatbot_language()