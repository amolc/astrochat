#!/usr/bin/env python3
"""
Simple script to ask the chatbot "How many products does Ivybears have?"
and capture the response.
"""

import requests
import json
import sys

def ask_chatbot_question():
    """Send the product count question to the chatbot API."""
    
    # Try different possible API endpoints
    possible_urls = [
        'http://localhost:8888/api/chat/',
        'http://localhost:8000/api/chat/',
        'http://localhost:8888/chat/',
        'http://localhost:8000/chat/'
    ]
    
    question = "How many products does Ivybears have?"
    
    for url in possible_urls:
        try:
            print(f"Trying to connect to: {url}")
            
            # Prepare the request data
            data = {
                'query': question,
                'session_id': 'test_session_123',
                'lang': 'en'
            }
            
            # Make the request
            response = requests.post(
                url,
                json=data,
                headers={'Content-Type': 'application/json'},
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"\n✅ Successfully connected to {url}")
                print(f"Question: {question}")
                print(f"Response: {result.get('response', 'No response field found')}")
                
                # Save the full response for analysis
                with open('chatbot_response.json', 'w') as f:
                    json.dump(result, f, indent=2)
                
                return result
            else:
                print(f"❌ Failed with status code: {response.status_code}")
                
        except requests.exceptions.RequestException as e:
            print(f"❌ Connection failed to {url}: {str(e)}")
            continue
    
    print("\n❌ Could not connect to any of the API endpoints")
    print("Please make sure the chatbot server is running")
    return None

if __name__ == "__main__":
    print("🤖 Asking chatbot: How many products does Ivybears have?")
    print("=" * 60)
    
    result = ask_chatbot_question()
    
    if result:
        print("\n📄 Full response saved to: chatbot_response.json")
        sys.exit(0)
    else:
        sys.exit(1)