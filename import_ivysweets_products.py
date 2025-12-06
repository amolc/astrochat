#!/usr/bin/env python
"""
IvySweets Product Import Script

This script imports IvySweets product data into the database.
Based on research from https://ivysweets.de/ and IvyBears product information.
"""

import os
import sys
import django
from decimal import Decimal

# Setup Django environment
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ivybears.settings')
django.setup()

from chatbot.models import Product, ProductKeyword

def create_ivysweets_products():
    """Create IvySweets product catalog based on research data"""
    
    # Clear existing IvySweets products
    Product.objects.filter(brand='ivysweets').delete()
    print("Cleared existing IvySweets products")
    
    # IvySweets product data based on web research
    products_data = [
        {
            'name': 'Protein Boost',
            'brand': 'ivysweets',
            'category': 'fitness',
            'description': 'The world\'s first protein gummy with 5g Protein per bear. Boost muscle building and protect muscle gain! Perfect for fitness enthusiasts and those looking to fuel their muscles and elevate performance.',
            'short_description': 'World\'s first protein gummy with 5g protein per bear',
            'price': Decimal('49.90'),
            'currency': 'EUR',
            'product_url': 'https://ivysweets.de/products/protein-boost',
            'benefits': 'Muscle building support, Post-workout recovery, High protein content, Convenient gummy format',
            'usage_instructions': '1 month course of treatment. Take as directed for optimal muscle support.',
            'keywords': ['protein', 'muscle', 'workout', 'fitness', 'gym', 'strength', 'building', 'recovery', 'bcaa', 'amino acids', 'bodybuilding', 'fuel muscles', 'elevate performance', '5g protein']
        },
        {
            'name': 'Superpower Kids',
            'brand': 'ivysweets',
            'category': 'kids',
            'description': 'Superpower kids multi-vitamins, berry delicious! A tasty way to support your child\'s health with essential vitamins and nutrients designed specifically for growing children.',
            'short_description': 'Multi-vitamins for kids, berry delicious flavor',
            'price': Decimal('24.90'),
            'currency': 'EUR',
            'product_url': 'https://ivysweets.de/products/superpower-kids',
            'benefits': 'Immune system support for kids, Essential vitamins for growth, Delicious berry flavor, Child-friendly format',
            'usage_instructions': '1 month course of treatment. Age-appropriate dosing for children.',
            'keywords': ['kids', 'children', 'child', 'pediatric', 'young', 'growth', 'development', 'multivitamin', 'immune system kids', 'tasty way', 'child health', 'berry delicious']
        },
        {
            'name': 'Boost Tan',
            'brand': 'ivysweets',
            'category': 'tan',
            'description': 'Boost-A-Tan Gradual sunless tanning gummy. Achieve a beautiful glow without sun exposure. Perfect for those who want a healthy tan while protecting their skin.',
            'short_description': 'Gradual sunless tanning gummy for beautiful glow',
            'price': Decimal('29.90'),
            'currency': 'EUR',
            'product_url': 'https://ivysweets.de/products/boost-tan',
            'benefits': 'Sunless tanning, Skin protection, Beautiful natural glow, Gradual color development',
            'usage_instructions': '1 month course of treatment. Take consistently for gradual tanning effect.',
            'keywords': ['tan', 'tanning', 'sun', 'bronze', 'golden', 'skin color', 'melanin', 'healthy tan', 'beautiful glow', 'gradual sunless tanning', 'boost-a-tan']
        },
        {
            'name': 'Women\'s Hair Vitamins',
            'brand': 'ivysweets',
            'category': 'hair',
            'description': 'IvySweets Women\'s Hair Vitamins give your hair an extra portion of energy! With high-dose biotin, folic acid, zinc, and 9 essential vitamins for salon-quality hair, skin, and nails support.',
            'short_description': 'Hair vitamins with biotin, folic acid, and zinc',
            'price': Decimal('34.90'),
            'currency': 'EUR',
            'product_url': 'https://ivysweets.de/products/womens-hair-vitamins',
            'ingredients': 'Biotin, Folic Acid, Zinc, Collagen, Keratin, Vitamin B7, Essential Vitamins',
            'benefits': 'Hair growth support, Stronger hair structure, Reduced hair loss, Improved hair shine, Skin and nail support',
            'usage_instructions': 'Take daily as part of your beauty routine. 1 month supply per bottle.',
            'keywords': ['hair', 'hair loss', 'thinning hair', 'hair growth', 'biotin', 'women hair', 'female hair', 'beauty vitamin', 'hair energy boost', 'salon quality', 'folic acid', 'zinc', 'keratin', 'collagen']
        },
        {
            'name': 'Vibrant Skin',
            'brand': 'ivysweets',
            'category': 'skin',
            'description': 'Vibrant Skin gummies with hyaluronic acid and VERISOL collagen for radiant, healthy-looking skin. High-potency formula for the ultimate wow factor in your skincare routine.',
            'short_description': 'Skin gummies with hyaluronic acid and collagen',
            'price': Decimal('39.90'),
            'currency': 'EUR',
            'product_url': 'https://ivysweets.de/products/vibrant-skin',
            'ingredients': 'Hyaluronic Acid, VERISOL Collagen, Riboflavin, Skin-supporting vitamins',
            'benefits': 'Improved skin hydration, Reduced signs of aging, Enhanced skin elasticity, Radiant complexion, Anti-aging support',
            'usage_instructions': 'Take daily for optimal skin health benefits. Results visible with consistent use.',
            'keywords': ['skin', 'acne', 'complexion', 'glow', 'beauty', 'collagen', 'wrinkles', 'aging', 'radiant', 'hyaluronic acid', 'hyaluron', 'riboflavin', 'wow factor', 'skin health']
        },
        {
            'name': 'Restful Sleep',
            'brand': 'ivysweets',
            'category': 'sleep',
            'description': 'Sweet dreams are made of these! Maximize your recovery with our sleep support gummies containing melatonin and lemon balm for better sleep quality.',
            'short_description': 'Sleep support gummies with melatonin and lemon balm',
            'price': Decimal('16.95'),
            'currency': 'EUR',
            'product_url': 'https://ivysweets.de/products/restful-sleep',
            'ingredients': 'Melatonin, Lemon Balm (Zitronenmelisse), Sleep-supporting herbs',
            'benefits': 'Better sleep quality, Faster sleep onset, Improved recovery, Natural sleep support, Relaxation',
            'usage_instructions': 'Take 1-2 gummies 30-60 minutes before bedtime. Do not exceed recommended dose.',
            'keywords': ['sleep', 'insomnia', 'tired', 'fatigue', 'rest', 'bedtime', 'sleepy', 'drowsy', 'wake up', 'night', 'melatonin', 'lemon balm', 'zitronenmelisse', 'sweet dreams']
        },
        {
            'name': 'Boost Immune',
            'brand': 'ivysweets',
            'category': 'immune',
            'description': 'Boost Immune gummies provide extra power for your immune system with vitamin C and immune-supporting nutrients to help defend against seasonal challenges.',
            'short_description': 'Immune support gummies with vitamin C',
            'price': Decimal('27.90'),
            'currency': 'EUR',
            'product_url': 'https://ivysweets.de/products/boost-immune',
            'ingredients': 'Vitamin C, Immune-supporting vitamins and minerals',
            'benefits': 'Enhanced immune function, Seasonal support, Antioxidant protection, Overall health support',
            'usage_instructions': 'Take daily, especially during seasonal changes or when immune support is needed.',
            'keywords': ['immune', 'immunity', 'cold', 'flu', 'sick', 'infection', 'health', 'defense', 'protection', 'vitamin c', 'extra power', 'immune support']
        },
        {
            'name': 'Boost Energy',
            'brand': 'ivysweets',
            'category': 'energy',
            'description': 'Revitalize your mind and body with Boost Energy gummies. Combat fatigue and boost vitality with our energy-supporting vitamin complex.',
            'short_description': 'Energy-boosting gummies to combat fatigue',
            'price': Decimal('32.90'),
            'currency': 'EUR',
            'product_url': 'https://ivysweets.de/products/boost-energy',
            'benefits': 'Increased energy levels, Reduced fatigue, Enhanced vitality, Mental alertness, Physical stamina',
            'usage_instructions': 'Take in the morning or when energy boost is needed. Do not take close to bedtime.',
            'keywords': ['energy', 'tired', 'fatigue', 'exhausted', 'boost', 'vitality', 'stamina', 'alertness', 'active', 'revitalize mind', 'revitalize body']
        },
        {
            'name': 'Stress Relief',
            'brand': 'ivysweets',
            'category': 'stress',
            'description': 'Support your personal balance in stressful phases of life! Contains lactium, L-theanine and lemon balm to reduce symptoms of stress and promote calm.',
            'short_description': 'Stress relief gummies with lactium and L-theanine',
            'price': Decimal('31.90'),
            'currency': 'EUR',
            'product_url': 'https://ivysweets.de/products/stress-relief',
            'ingredients': 'Lactium, L-theanine, Lemon Balm, Stress-reducing compounds',
            'benefits': 'Stress reduction, Improved calm, Better mood balance, Anxiety relief, Personal balance support',
            'usage_instructions': 'Take during stressful periods or as needed for calm and balance.',
            'keywords': ['stress', 'anxiety', 'worried', 'tension', 'overwhelmed', 'pressure', 'calm', 'relax', 'nervous', 'lactium', 'l-theanine', 'personal balance']
        }
    ]
    
    created_count = 0
    
    for product_data in products_data:
        # Extract keywords from product data
        keywords = product_data.pop('keywords', [])
        
        # Create the product
        product = Product.objects.create(**product_data)
        
        # Add keywords
        for keyword in keywords:
            ProductKeyword.objects.create(
                product=product,
                keyword=keyword.lower(),
                weight=1
            )
        
        created_count += 1
        print(f"Created product: {product.name}")
    
    print(f"\nSuccessfully imported {created_count} IvySweets products!")
    return created_count

def main():
    """Main function to run the import"""
    print("Starting IvySweets Product Import...")
    print("=" * 50)
    
    try:
        count = create_ivysweets_products()
        print("=" * 50)
        print(f"Import completed successfully! {count} products imported.")
        
        # Display summary
        total_products = Product.objects.filter(brand='ivysweets').count()
        total_keywords = ProductKeyword.objects.filter(product__brand='ivysweets').count()
        
        print(f"\nDatabase Summary:")
        print(f"- Total IvySweets products: {total_products}")
        print(f"- Total keywords: {total_keywords}")
        
    except Exception as e:
        print(f"Error during import: {str(e)}")
        sys.exit(1)

if __name__ == '__main__':
    main()