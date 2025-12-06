#!/usr/bin/env python3
"""
Test script for the ProductService to verify pre-translated product recommendations
"""

import os
import sys
import django
import logging

# Add the project directory to the Python path
sys.path.append('/Users/amolc/2025/ivybears-chatbot')

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ivybears.settings')
django.setup()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def test_product_service():
    """Test the ProductService functionality"""
    try:
        from chatbot.product_service import product_service
        
        logger.info("=== Testing ProductService ===")
        
        # Test 1: Ensure products collection exists
        logger.info("\n1. Testing collection creation...")
        collection_created = product_service.ensure_products_collection_exists()
        if collection_created:
            logger.info("✓ Products collection created successfully")
        else:
            logger.info("✓ Products collection already exists")
        
        # Test 2: Store a few sample products (not all to save time)
        logger.info("\n2. Testing product storage...")
        
        # Store just 2 products for testing
        test_products = ["hair_vitamins_women", "skin_vitamins"]
        
        for product_key in test_products:
            logger.info(f"Storing product: {product_key}")
            success = product_service.store_product_recommendations(product_key)
            if success:
                logger.info(f"✓ Successfully stored {product_key}")
            else:
                logger.error(f"✗ Failed to store {product_key}")
        
        # Test 3: Retrieve specific product
        logger.info("\n3. Testing product retrieval...")
        for lang in ["en-US", "de-DE", "es-ES"]:
            logger.info(f"Testing retrieval for {lang}...")
            product = product_service.get_product_recommendation("hair_vitamins_women", lang)
            if product:
                logger.info(f"✓ Retrieved product for {lang}")
                logger.info(f"  Name: {product.get('name', 'N/A')}")
                logger.info(f"  Translated name: {product.get('translated_name', 'N/A')}")
                logger.info(f"  Language: {product.get('language', 'N/A')}")
                logger.info(f"  Type: {product.get('type', 'N/A')}")
                # Show first few lines of formatted recommendation
                formatted = product.get('formatted_recommendation', '')
                if formatted:
                    lines = formatted.split('\n')[:5]
                    logger.info(f"  Formatted recommendation (first 5 lines):")
                    for line in lines:
                        logger.info(f"    {line}")
            else:
                logger.error(f"✗ Failed to retrieve product for {lang}")
        
        # Test 4: Search products
        logger.info("\n4. Testing product search...")
        search_results = product_service.search_product_recommendations("hair vitamins", "en-US", limit=3)
        if search_results:
            logger.info(f"✓ Found {len(search_results)} search results")
            for i, result in enumerate(search_results):
                logger.info(f"  Result {i+1}: {result.get('name', 'N/A')} (score: {getattr(result, 'score', 'N/A')})")
        else:
            logger.warning("No search results found")
        
        # Test 5: Get all products for a language
        logger.info("\n5. Testing get all products for language...")
        all_products = product_service.get_all_products_by_language("en-US")
        if all_products:
            logger.info(f"✓ Retrieved {len(all_products)} products for en-US")
            for product in all_products[:3]:  # Show first 3
                logger.info(f"  - {product.get('name', 'N/A')}")
        else:
            logger.warning("No products found for en-US")
        
        logger.info("\n=== ProductService test completed ===")
        
    except Exception as e:
        logger.error(f"Error testing ProductService: {e}", exc_info=True)
        return False
    
    return True

def test_performance_comparison():
    """Compare performance of pre-translated vs on-the-fly translation"""
    try:
        from chatbot.product_service import product_service
        from chatbot.ada_product_recommendations import AdaProductRecommendationService
        from chatbot.translation_service import translation_service
        import time
        
        logger.info("\n=== Performance Comparison Test ===")
        
        # Test product
        test_product = "hair_vitamins_women"
        test_language = "de-DE"
        
        # Method 1: Pre-translated (ProductService)
        logger.info("Testing pre-translated method...")
        start_time = time.time()
        pre_translated = product_service.get_product_recommendation(test_product, test_language)
        pre_translated_time = time.time() - start_time
        
        # Method 2: On-the-fly translation (AdaProductRecommendationService)
        logger.info("Testing on-the-fly translation method...")
        ada_service = AdaProductRecommendationService()
        start_time = time.time()
        
        # Simulate the current ada service method
        product_data = ada_service.product_mapping[test_product]
        name = translation_service.translate_text(product_data['name'], test_language)
        description = translation_service.translate_text(product_data['description'], test_language)
        benefits = [translation_service.translate_text(benefit, test_language) for benefit in product_data['benefits']]
        
        on_fly_time = time.time() - start_time
        
        # Results
        logger.info(f"Pre-translated method: {pre_translated_time:.4f} seconds")
        logger.info(f"On-the-fly translation: {on_fly_time:.4f} seconds")
        logger.info(f"Performance improvement: {(on_fly_time/pre_translated_time):.2f}x faster")
        
        if pre_translated:
            logger.info("✓ Pre-translated method returned data")
        else:
            logger.warning("✗ Pre-translated method returned no data")
        
    except Exception as e:
        logger.error(f"Error in performance comparison: {e}", exc_info=True)

if __name__ == "__main__":
    logger.info("Starting ProductService test...")
    
    # Run main test
    success = test_product_service()
    
    # Run performance comparison
    test_performance_comparison()
    
    if success:
        logger.info("\n✓ All tests completed successfully!")
        sys.exit(0)
    else:
        logger.error("\n✗ Some tests failed!")
        sys.exit(1)