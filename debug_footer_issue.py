#!/usr/bin/env python3
"""
Debug script to understand the footer text issue
"""

import uuid
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def debug_footer_storage():
    """Debug the footer text storage and retrieval logic"""
    
    print("=== Debugging Footer Text Issue ===")
    
    # Test the ID generation logic
    language = "en-US"
    expected_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"footer_{language}"))
    print(f"Expected ID for footer_{language}: {expected_id}")
    
    # Test different language variations
    test_languages = ["en-US", "en", "de", "fr", "es", "hi", "mr", "bn"]
    
    print("\n=== Testing ID generation for different languages ===")
    for lang in test_languages:
        footer_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"footer_{lang}"))
        print(f"Language: {lang} -> ID: {footer_id}")
    
    # Check what the issue might be
    print("\n=== Potential Issues ===")
    print("1. Footer texts might not be stored in the vector database")
    print("2. ID mismatch between storage and retrieval")
    print("3. Collection might not exist or be accessible")
    print("4. Language code mismatch (en-US vs en)")
    
    # Suggest solution
    print("\n=== Solution ===")
    print("The footer texts need to be stored in the vector database first.")
    print("This can be done by calling product_service.store_footer_texts()")
    print("However, this requires the OpenAI API key for embeddings.")
    print("")
    print("Alternative: Modify the code to use the manual translations")
    print("directly from _get_header_footer_text() instead of relying on")
    print("the vector database for footer texts.")

def suggest_code_fix():
    """Suggest a code fix that doesn't rely on vector database for footer texts"""
    
    print("\n=== Suggested Code Fix ===")
    print("""
    # In ada_product_recommendations.py, modify the get_recommendations_for_query method
    # to use _get_header_footer_text() directly instead of get_footer_texts()
    
    # Replace this:
    footer_texts = product_service.get_footer_texts(language)
    
    # With this:
    header_footer = product_service._get_header_footer_text(language)
    footer_texts = {
        'all_products_header': header_footer['all_products_header'],
        'vegan_gummies': header_footer['vegan_gummies'],
        'no_additives': header_footer['no_additives'],
        'lab_tested': header_footer['lab_tested'],
        'made_in_germany': header_footer['made_in_germany'],
        'visit_store': header_footer['visit_store']
    }
    """)

if __name__ == "__main__":
    debug_footer_storage()
    suggest_code_fix()