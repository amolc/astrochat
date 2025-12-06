#!/usr/bin/env python3
"""
Check Django cache for problematic "10 fantastic products" content
"""

import os
import sys
import django
from django.conf import settings

# Add the project directory to the path
sys.path.append('/Users/amolc/2025/ivybears-chatbot')

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ivybears.settings')
django.setup()

from django.core.cache import cache
import json

def check_django_cache():
    """Check Django cache for problematic content"""
    print("=== Checking Django Cache ===")
    
    # Since Django cache doesn't have a search method, let's try to get some common keys
    # and check their values
    
    # Try to get cache stats if available
    try:
        # For Redis cache, we might be able to get some info
        if hasattr(cache, 'client'):
            print(f"Cache client: {type(cache.client)}")
            
            # Try to get some sample keys
            if hasattr(cache.client, 'keys'):
                keys = cache.client.keys('*')
                print(f"Found {len(keys)} cache keys")
                
                # Check first 10 keys for problematic content
                for key in keys[:10]:
                    try:
                        value = cache.get(key)
                        if value and isinstance(value, str):
                            if '10 fantastic products' in value:
                                print(f"FOUND: Key {key} contains problematic content")
                                print(f"Value: {value[:200]}...")
                        elif value and isinstance(value, dict):
                            value_str = json.dumps(value)
                            if '10 fantastic products' in value_str:
                                print(f"FOUND: Key {key} contains problematic content")
                                print(f"Value: {value_str[:200]}...")
                    except Exception as e:
                        print(f"Error checking key {key}: {e}")
                        
    except Exception as e:
        print(f"Error accessing cache client: {e}")
        
    # Try some common cache key patterns
    common_patterns = [
        'qa_cache_*',
        'vector_cache_*', 
        'chat_*',
        'question_*',
        'answer_*'
    ]
    
    for pattern in common_patterns:
        try:
            # This won't work for all cache backends, but worth trying
            if hasattr(cache, 'keys'):
                keys = cache.keys(pattern)
                if keys:
                    print(f"Found {len(keys)} keys matching {pattern}")
                    for key in keys:
                        value = cache.get(key)
                        if value and isinstance(value, str) and '10 fantastic products' in value:
                            print(f"FOUND: Key {key} contains problematic content")
                            print(f"Value: {value[:200]}...")
        except Exception as e:
            print(f"Error checking pattern {pattern}: {e}")

if __name__ == "__main__":
    check_django_cache()