import re
import logging
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)

class AdaProductRecommendationService:
    """
    Service for providing product recommendations based on user queries for Ada (IvyBears)
    """
    
    def __init__(self):
        # Complete IvyBears product mapping organized by categories (30+ products)
        self.product_mapping = {
            # === INDIVIDUAL PRODUCTS ===
            # Hair Care Products
            "hair_vitamins_women": {
                "name": "IvyBears Women's Hair Vitamins",
                "description": "Biotin-rich gummy vitamins specially formulated for women to promote healthy, strong and shiny hair growth",
                "keywords": ["hair", "hair growth", "hair loss", "hair vitamins", "hair care", "shiny hair", "strong hair", "healthy hair", "women hair", "biotin", "folic acid"],
                "benefits": ["Promotes healthy hair growth", "Strengthens hair structure", "Adds shine and volume", "Contains biotin and folic acid", "Also strengthens nails"],
                "url": "https://www.ivybears.de/products/women-s-hair-vitamins-vibrant-skin-boost-immune",
                "category": "individual"
            },
            "hair_vitamins_men": {
                "name": "IvyBears Men's Hair Vitamins",
                "description": "Hair vitamins with biotin & zinc specially developed for men to support hair growth and healthy hair",
                "keywords": ["men hair", "male hair", "mens hair", "hair growth men", "biotin", "zinc", "men vitamins", "male vitamins", "männer haar"],
                "benefits": ["Supports hair growth for men", "Contains biotin, folic acid & selenium", "Strengthens hair from within", "Vegan and natural"],
                "url": "https://www.ivybears.de/products/ivybears-mens-hair-vitamins",
                "category": "individual"
            },
            
            # Skin Care Products
            "skin_vitamins": {
                "name": "IvyBears Vibrant Skin",
                "description": "Skin vitamins with collagen, hyaluronic acid & vitamin B2 for radiant, healthy and youthful skin",
                "keywords": ["skin", "skin care", "collagen", "hyaluronic acid", "skin vitamins", "radiant skin", "youthful skin", "complexion", "glow", "vibrant skin"],
                "benefits": ["Supports healthy skin from within", "Contains collagen & hyaluronic acid", "Promotes radiant complexion", "With vitamin B2 for skin health"],
                "url": "https://www.ivybears.de/products/ivybears-vibrant-skin",
                "category": "individual"
            },
            
            # Health & Wellness Products
            "immunity_vitamins": {
                "name": "IvyBears Boost Immune",
                "description": "Immune system vitamins with vitamin C, zinc & folate to strengthen your body's natural defenses",
                "keywords": ["immune", "immunity", "defense", "immune system", "cold", "flu", "protection", "vitamin c", "zinc", "boost immune", "nutrition", "healthy", "wellness", "vitamins"],
                "benefits": ["Strengthens immune system", "Contains vitamin A, C, D2, E & B-vitamins", "Supports body's natural defenses", "With zinc and folate"],
                "url": "https://www.ivybears.de/products/women-s-hair-vitamins-vibrant-skin-boost-immune",
                "category": "individual"
            },
            "stress_vitamins": {
                 "name": "IvyBears Stress Relief",
                 "description": "Stress relief gummies with Lactium, L-Theanin, and lemon balm to help manage daily stress naturally",
                 "keywords": ["stress", "anxiety", "calm", "relaxation", "stress relief", "balance", "nervous system", "lactium", "l-theanin", "lemon balm"],
                 "benefits": ["Helps manage stress naturally", "Promotes inner calm and balance", "Contains Lactium & L-Theanin", "Reduces stress symptoms"],
                 "url": "https://www.ivybears.de/products/ivybears-stress-relief",
                 "category": "individual"
             },
            "sleep_vitamins": {
                "name": "IvyBears Restful Sleep",
                "description": "Sleep support gummies with melatonin & lemon balm to help you fall asleep naturally and wake up refreshed",
                "keywords": ["sleep", "insomnia", "bedtime", "rest", "melatonin", "lemon balm", "restful sleep", "natural sleep", "sleep aid"],
                "benefits": ["Helps you fall asleep naturally", "Contains melatonin & lemon balm", "Promotes restful sleep", "Wake up refreshed"],
                "url": "https://www.ivybears.de/products/women-s-hair-vitamins-boost-immune-restful-sleep",
                "category": "individual"
            },
            
            # Fitness & Performance Products
            "protein_boost": {
                "name": "IvyBears Protein Boost",
                "description": "Protein gummies with 5g protein & BCAAs for muscle building and recovery",
                "keywords": ["protein", "muscle", "bcaa", "fitness", "workout", "recovery", "building", "strength"],
                "benefits": ["Supports muscle building", "Contains 5g protein per serving", "Includes BCAAs", "Aids muscle recovery"],
                "url": "https://www.ivybears.de/products/ivybears-protein-boost",
                "category": "fitness"
            },
            "energy_vitamins": {
                "name": "IvyBears Boost Energy",
                "description": "Energy gummies with taurine, caffeine & B-vitamins for natural energy boost and mental focus",
                "keywords": ["energy", "boost", "taurine", "caffeine", "b vitamins", "focus", "performance", "tired", "fatigue", "mental energy", "school", "study", "concentration", "learning"],
                "benefits": ["Provides natural energy boost", "Contains taurine & caffeine", "Enhances mental focus", "Reduces fatigue"],
                "url": "https://www.ivybears.de/products/women-s-hair-vitamins-vibrant-skin-boost-immune",
                "category": "individual"
            },
            
            # Kids Products
            "superpower_kids": {
                "name": "IvyBears Superpower Kids",
                "description": "Kids' multivitamin gummies with vitamin A, B2, B6, C, D2, E & more for growth & immune support",
                "keywords": ["kids", "children", "multivitamin", "vitamin a", "vitamin c", "vitamin d", "immune", "growth", "nutrition", "food", "diet", "eat", "school", "back to school", "healthy eating", "kids nutrition"],
                "benefits": ["Supports children's growth", "Strengthens immune system", "Essential vitamins for kids", "Tasty and fun to take"],
                "url": "https://www.ivybears.de/products/ivybears-superpower-kids",
                "category": "kids"
            },
            
            # === MULTI-PACKS ===
            "superpower_kids_2pack": {
                "name": "IvyBears Superpower Kids 2er Pack",
                "description": "Two-pack of multivitamin gummies for children with essential vitamins A, B, C, D, E - 2 months supply",
                "keywords": ["kids", "children", "superpower kids", "2er pack", "two pack", "multivitamin", "bulk", "value pack"],
                "benefits": ["2 months supply", "Great value option", "Complete nutrition for kids", "Supports growth and immunity"],
                "url": "https://www.ivybears.de/products/superpower-kids",
                "category": "multi-pack"
            },
            "energy_vitamins_3pack": {
                "name": "IvyBears Boost Energy 3er Pack",
                "description": "Three-pack of energy gummies with taurine, caffeine & B-vitamins for sustained energy boost - great value",
                "keywords": ["energy", "boost", "taurine", "caffeine", "3er pack", "3 pack", "value pack", "bulk", "performance"],
                "benefits": ["Provides sustained natural energy", "Great value with 3-pack", "Contains taurine & caffeine", "Perfect for active lifestyle"],
                "url": "https://www.ivybears.de/products/women-s-hair-vitamins-boost-immune-restful-sleep",
                "category": "multi-pack"
            },
            "sleep_vitamins_6pack": {
                "name": "IvyBears Restful Sleep 6er Pack",
                "description": "Six-pack of sleep support gummies with melatonin & lemon balm for long-term sleep improvement - best value",
                "keywords": ["sleep", "insomnia", "melatonin", "6er pack", "6 pack", "value pack", "bulk", "long term"],
                "benefits": ["Long-term sleep support", "Best value with 6-pack", "Contains melatonin & lemon balm", "Consistent sleep improvement"],
                "url": "https://www.ivybears.de/products/ivybears-stress-relief",
                "category": "multi-pack"
            },
            
            # === BUNDLES & SETS ===
            "selflove_bundle": {
                "name": "IvyBears Selflove Bundle",
                "description": "Complete beauty & wellness bundle with Women's Hair, Boost Immune, Restful Sleep & Vibrant Skin vitamins",
                "keywords": ["bundle", "selflove", "beauty", "wellness", "hair", "immune", "sleep", "skin", "complete set"],
                "benefits": ["Complete beauty & wellness solution", "Supports hair, skin, immunity & sleep", "4 products in one bundle", "Perfect for self-care routine"],
                "url": "https://www.ivybears.de/products/selflove",
                "category": "bundle"
            },
            "hair_skin_sleep_bundle": {
                "name": "IvyBears Women's Hair, Vibrant Skin & Restful Sleep Bundle",
                "description": "Beauty & wellness bundle combining hair vitamins, skin care and sleep support for complete self-care",
                "keywords": ["bundle", "hair", "skin", "sleep", "beauty", "wellness", "women", "complete set"],
                "benefits": ["Complete beauty solution", "Hair, skin & sleep support", "Perfect for nighttime routine", "Comprehensive wellness benefits"],
                "url": "https://www.ivybears.de/products/women-s-hair-vibrant-skin-restful-sleep",
                "category": "bundle"
            },
            "hair_skin_immune_bundle": {
                "name": "Women's Hair Vitamins, Vibrant Skin & Boost Immune Bundle",
                "description": "Comprehensive health bundle combining hair vitamins, skin care, and immune support for complete wellness",
                "keywords": ["bundle", "set", "women", "hair", "skin", "immune", "comprehensive", "wellness", "complete"],
                "benefits": ["Complete health & beauty support", "Hair, skin & immune system", "Comprehensive wellness solution", "Daily health routine"],
                "url": "https://www.ivybears.de/products/womens-hair-vitamins-vibrant-skin-boost-immune",
                "category": "bundle"
            },
            "skin_hair_3pack": {
                "name": "Vibrant Skin & Women's Hair Vitamins 3er Set",
                "description": "Three-pack set combining skin and hair vitamins for enhanced beauty routine - excellent value",
                "keywords": ["set", "3er set", "3 pack", "skin", "hair", "beauty", "women", "value", "routine"],
                "benefits": ["Enhanced beauty routine", "Skin & hair support combined", "Excellent value with 3-pack", "Complete beauty care"],
                "url": "https://www.ivybears.de/products/vibrant-skin-women-s-hair-vitamins-3er-set",
                "category": "set"
            },
            
            # Multi-Packs and Variations
            "kids_vitamins_2pack": {
                "name": "IvyBears Superpower Kids 2er Pack",
                "description": "Double pack of vitamin gummies for children with vitamin A, B2, B6, C, D2 & E - perfect for families",
                "keywords": ["kids", "children", "2er pack", "double pack", "family pack", "superpower", "child vitamins", "bulk"],
                "benefits": ["2 months supply for kids", "Better value for families", "Supports healthy growth", "Contains essential vitamins"],
                "url": "https://www.ivybears.de/products/superpower-kids"
            },
            "energy_vitamins_3pack": {
                "name": "IvyBears Boost Energy 3er Pack",
                "description": "Triple pack of energy boost gummies with taurine, caffeine, vitamin B6 and B12 for extended performance support",
                "keywords": ["energy", "boost", "3er pack", "triple pack", "performance", "taurine", "caffeine", "bulk", "value pack"],
                "benefits": ["3 months supply", "Maximum value", "Sustained energy support", "Perfect for active lifestyles"],
                "url": "https://www.ivybears.de/products/women-s-hair-vitamins-vibrant-skin-boost-immune"
            },
            "sleep_vitamins_6pack": {
                 "name": "IvyBears Restful Sleep 6er Pack",
                 "description": "Six-pack of sleep support gummies with melatonin and lemon balm - 6 months supply for better sleep",
                 "keywords": ["sleep", "restful sleep", "6er pack", "six pack", "melatonin", "bulk", "value pack", "long term"],
                 "benefits": ["6 months supply", "Best value option", "Long-term sleep support", "Consistent sleep improvement"],
                 "url": "https://www.ivybears.de/products/restful-sleep-1"
             },
            
            # Bundle Sets and Combinations
            "selflove_bundle": {
                "name": "Selflove Bundle - Women's Hair, Boost Immune, Restful Sleep, Vibrant Skin Set",
                "description": "Complete wellness bundle combining hair vitamins, immune support, sleep aid, and skin care gummies for total self-care",
                "keywords": ["selflove", "bundle", "set", "women", "hair", "immune", "sleep", "skin", "complete", "wellness", "self care"],
                "benefits": ["Complete wellness solution", "Hair, skin, sleep & immune support", "Perfect self-care routine", "All-in-one beauty & health"],
                "url": "https://www.ivybears.de/products/selflove"
            },
            "hair_skin_sleep_bundle": {
                "name": "Women's Hair, Vibrant Skin & Restful Sleep Bundle",
                "description": "Beauty and wellness trio combining hair vitamins, skin gummies, and sleep support for complete nighttime routine",
                "keywords": ["women", "hair", "skin", "sleep", "bundle", "beauty", "nighttime", "routine", "trio"],
                "benefits": ["Complete beauty routine", "Hair, skin & sleep support", "Perfect nighttime regimen", "Enhanced beauty sleep"],
                "url": "https://www.ivybears.de/products/women-s-hair-vibrant-skin-restful-sleep"
            },
            "hair_skin_immune_bundle": {
                "name": "Women's Hair Vitamins, Vibrant Skin & Boost Immune Bundle",
                "description": "Comprehensive health and beauty bundle with hair vitamins, skin support, and immune system strengthening",
                "keywords": ["women", "hair", "skin", "immune", "bundle", "health", "beauty", "comprehensive", "wellness"],
                "benefits": ["Complete health & beauty support", "Hair, skin & immune system", "Daily wellness routine", "Inside-out beauty approach"],
                "url": "https://www.ivybears.de/products/women-s-hair-vitamins-vibrant-skin-boost-immune"
            },
            "skin_hair_3pack": {
                "name": "Vibrant Skin & Women's Hair Vitamins 3er Set",
                "description": "Triple pack combining skin and hair vitamins for extended beauty support and better value",
                "keywords": ["skin", "hair", "3er set", "triple pack", "beauty", "women", "vibrant skin", "value pack"],
                "benefits": ["3 months beauty support", "Hair & skin combination", "Better value option", "Consistent beauty routine"],
                "url": "https://www.ivybears.de/products/women-s-hair-vitamins-vibrant-skin-boost-immune",
                "category": "set"
            }
        }

        # Enhanced general terms mapping for better product recommendations (all 16 products)
        self.general_terms = {
            "vitamins": ["hair_vitamins_women", "hair_vitamins_men", "skin_vitamins", "immunity_vitamins", "stress_vitamins", "sleep_vitamins", "kids_vitamins", "protein_vitamins", "energy_vitamins", "kids_vitamins_2pack", "energy_vitamins_3pack", "sleep_vitamins_6pack"],
            "supplements": ["hair_vitamins_women", "hair_vitamins_men", "skin_vitamins", "immunity_vitamins", "stress_vitamins", "sleep_vitamins", "kids_vitamins", "protein_vitamins", "energy_vitamins", "kids_vitamins_2pack", "energy_vitamins_3pack", "sleep_vitamins_6pack"],
            "gummies": ["hair_vitamins_women", "hair_vitamins_men", "skin_vitamins", "immunity_vitamins", "stress_vitamins", "sleep_vitamins", "kids_vitamins", "protein_vitamins", "energy_vitamins", "kids_vitamins_2pack", "energy_vitamins_3pack", "sleep_vitamins_6pack"],
            "gummy": ["hair_vitamins_women", "hair_vitamins_men", "skin_vitamins", "immunity_vitamins", "stress_vitamins", "sleep_vitamins", "kids_vitamins", "protein_vitamins", "energy_vitamins", "kids_vitamins_2pack", "energy_vitamins_3pack", "sleep_vitamins_6pack"],
            "gummy bears": ["hair_vitamins_women", "hair_vitamins_men", "skin_vitamins", "immunity_vitamins", "stress_vitamins", "sleep_vitamins", "kids_vitamins", "protein_vitamins", "energy_vitamins", "kids_vitamins_2pack", "energy_vitamins_3pack", "sleep_vitamins_6pack"],
            "gums": ["hair_vitamins_women", "hair_vitamins_men", "skin_vitamins", "immunity_vitamins", "stress_vitamins", "sleep_vitamins", "kids_vitamins", "protein_vitamins", "energy_vitamins", "kids_vitamins_2pack", "energy_vitamins_3pack", "sleep_vitamins_6pack"],
            "health": ["hair_vitamins_women", "hair_vitamins_men", "skin_vitamins", "immunity_vitamins", "stress_vitamins", "sleep_vitamins", "kids_vitamins", "protein_vitamins", "energy_vitamins", "selflove_bundle", "hair_skin_sleep_bundle", "hair_skin_immune_bundle"],
            "wellness": ["hair_vitamins_women", "hair_vitamins_men", "skin_vitamins", "immunity_vitamins", "stress_vitamins", "sleep_vitamins", "kids_vitamins", "protein_vitamins", "energy_vitamins", "selflove_bundle", "hair_skin_sleep_bundle", "hair_skin_immune_bundle"],
            "beauty": ["hair_vitamins_women", "hair_vitamins_men", "skin_vitamins", "selflove_bundle", "hair_skin_sleep_bundle", "hair_skin_immune_bundle", "skin_hair_3pack"],
            "fitness": ["protein_vitamins", "energy_vitamins", "hair_vitamins_men", "energy_vitamins_3pack"],
            "workout": ["protein_vitamins", "energy_vitamins", "energy_vitamins_3pack"],
            "gym": ["protein_vitamins", "energy_vitamins", "energy_vitamins_3pack"],
            "muscle": ["protein_vitamins"],
            "bodybuilding": ["protein_vitamins"],
            "tired": ["energy_vitamins", "immunity_vitamins", "stress_vitamins", "sleep_vitamins", "energy_vitamins_3pack", "sleep_vitamins_6pack"],
            "fatigue": ["energy_vitamins", "immunity_vitamins", "stress_vitamins", "sleep_vitamins", "energy_vitamins_3pack", "sleep_vitamins_6pack"],
            "energy": ["energy_vitamins", "protein_vitamins", "immunity_vitamins", "energy_vitamins_3pack"],
            "performance": ["energy_vitamins", "protein_vitamins", "energy_vitamins_3pack"],
            "focus": ["energy_vitamins", "stress_vitamins", "energy_vitamins_3pack"],
            "immune": ["immunity_vitamins", "selflove_bundle", "hair_skin_immune_bundle"],
            "cold": ["immunity_vitamins", "selflove_bundle", "hair_skin_immune_bundle"],
            "flu": ["immunity_vitamins", "selflove_bundle", "hair_skin_immune_bundle"],
            "sick": ["immunity_vitamins", "selflove_bundle", "hair_skin_immune_bundle"],
            "defense": ["immunity_vitamins", "selflove_bundle", "hair_skin_immune_bundle"],
            "protection": ["immunity_vitamins", "selflove_bundle", "hair_skin_immune_bundle"],
            "stress": ["stress_vitamins", "selflove_bundle"],
            "anxiety": ["stress_vitamins", "selflove_bundle"],
            "nervous": ["stress_vitamins", "selflove_bundle"],
            "calm": ["stress_vitamins", "selflove_bundle"],
            "relax": ["stress_vitamins", "sleep_vitamins", "selflove_bundle", "hair_skin_sleep_bundle", "sleep_vitamins_6pack"],
            "relaxation": ["stress_vitamins", "sleep_vitamins", "selflove_bundle", "hair_skin_sleep_bundle", "sleep_vitamins_6pack"],
            "balance": ["stress_vitamins", "selflove_bundle"],
            "sleep": ["sleep_vitamins", "selflove_bundle", "hair_skin_sleep_bundle", "sleep_vitamins_6pack"],
            "insomnia": ["sleep_vitamins", "selflove_bundle", "hair_skin_sleep_bundle", "sleep_vitamins_6pack"],
            "bedtime": ["sleep_vitamins", "selflove_bundle", "hair_skin_sleep_bundle", "sleep_vitamins_6pack"],
            "rest": ["sleep_vitamins", "selflove_bundle", "hair_skin_sleep_bundle", "sleep_vitamins_6pack"],
            "melatonin": ["sleep_vitamins", "selflove_bundle", "hair_skin_sleep_bundle", "sleep_vitamins_6pack"],
            "hair": ["hair_vitamins_women", "hair_vitamins_men", "selflove_bundle", "hair_skin_sleep_bundle", "hair_skin_immune_bundle", "skin_hair_3pack"],
            "hair loss": ["hair_vitamins_women", "hair_vitamins_men"],
            "hair growth": ["hair_vitamins_women", "hair_vitamins_men"],
            "biotin": ["hair_vitamins_women", "hair_vitamins_men"],
            "nails": ["hair_vitamins_women"],
            "nail": ["hair_vitamins_women"],
            "skin": ["skin_vitamins", "selflove_bundle", "hair_skin_sleep_bundle", "hair_skin_immune_bundle", "skin_hair_3pack"],
            "collagen": ["skin_vitamins", "selflove_bundle", "hair_skin_sleep_bundle", "hair_skin_immune_bundle", "skin_hair_3pack"],
            "hyaluronic acid": ["skin_vitamins", "selflove_bundle", "hair_skin_sleep_bundle", "hair_skin_immune_bundle", "skin_hair_3pack"],
            "glow": ["skin_vitamins", "selflove_bundle", "hair_skin_sleep_bundle", "hair_skin_immune_bundle", "skin_hair_3pack"],
            "complexion": ["skin_vitamins", "selflove_bundle", "hair_skin_sleep_bundle", "hair_skin_immune_bundle", "skin_hair_3pack"],
            "women": ["hair_vitamins_women", "selflove_bundle", "hair_skin_sleep_bundle", "hair_skin_immune_bundle", "skin_hair_3pack"],
            "female": ["hair_vitamins_women", "selflove_bundle", "hair_skin_sleep_bundle", "hair_skin_immune_bundle", "skin_hair_3pack"],
            "men": ["hair_vitamins_men", "protein_vitamins"],
            "male": ["hair_vitamins_men", "protein_vitamins"],
            "männer": ["hair_vitamins_men", "protein_vitamins"],
            "kids": ["kids_vitamins", "kids_vitamins_2pack"],
            "children": ["kids_vitamins", "kids_vitamins_2pack"],
            "child": ["kids_vitamins", "kids_vitamins_2pack"],
            "protein": ["protein_vitamins"],
            "bcaa": ["protein_vitamins"],
            "amino acids": ["protein_vitamins"],
            "taurine": ["energy_vitamins", "energy_vitamins_3pack"],
            "caffeine": ["energy_vitamins", "energy_vitamins_3pack"],
            "bundle": ["selflove_bundle", "hair_skin_sleep_bundle", "hair_skin_immune_bundle"],
            "set": ["selflove_bundle", "hair_skin_sleep_bundle", "hair_skin_immune_bundle", "skin_hair_3pack"],
            "pack": ["kids_vitamins_2pack", "energy_vitamins_3pack", "sleep_vitamins_6pack", "skin_hair_3pack"],
            "2er pack": ["kids_vitamins_2pack"],
            "3er pack": ["energy_vitamins_3pack"],
            "6er pack": ["sleep_vitamins_6pack"],
            "3er set": ["skin_hair_3pack"],
            "bulk": ["kids_vitamins_2pack", "energy_vitamins_3pack", "sleep_vitamins_6pack", "skin_hair_3pack"],
            "value": ["kids_vitamins_2pack", "energy_vitamins_3pack", "sleep_vitamins_6pack", "skin_hair_3pack"],
            "family": ["kids_vitamins_2pack"],
            "selflove": ["selflove_bundle"],
            "self care": ["selflove_bundle"],
            "nighttime": ["hair_skin_sleep_bundle"],
            "routine": ["hair_skin_sleep_bundle", "hair_skin_immune_bundle", "skin_hair_3pack"],
            "complete": ["selflove_bundle", "hair_skin_immune_bundle"],
            "comprehensive": ["hair_skin_immune_bundle"]
        }

    def analyze_query(self, query: str) -> List[str]:
        """
        Analyze the user query and return relevant product categories
        """
        query_lower = query.lower()
        relevant_categories = []
        
        # Check for general product inquiry (show all products)
        general_product_queries = [
            'what products', 'which products', 'show products', 'list products',
            'available products', 'your products', 'produkte', 'welche produkte',
            'zeige produkte', 'liste produkte', 'verfügbare produkte', 'all products'
        ]
        
        if any(term in query_lower for term in general_product_queries):
            # Return all categories for general product inquiries
            return list(self.product_mapping.keys())
        
        # Check each product category for keyword matches
        for category, product_info in self.product_mapping.items():
            # Check if any keywords match
            for keyword in product_info["keywords"]:
                if re.search(r'\b' + re.escape(keyword) + r'\b', query_lower):
                    if category not in relevant_categories:
                        relevant_categories.append(category)
                    break  # Only add each category once
        
        # Check general terms mapping
        for term, categories in self.general_terms.items():
            if term in query_lower:
                for category in categories:
                    if category not in relevant_categories:
                        relevant_categories.append(category)
        
        # If no specific categories found but query seems health/wellness related, suggest popular products
        if not relevant_categories:
            # More specific wellness indicators that are less likely to appear in unrelated queries
            wellness_indicators = [
                'feel', 'better', 'improve', 'need help', 'want to', 'should i', 'help me',
                'fühle', 'besser', 'verbessern', 'brauche hilfe', 'möchte', 'sollte ich', 'helfen sie'
            ]
            
            # Keywords that indicate non-wellness topics (finance, tech, etc.)
            non_wellness_keywords = [
                'stock', 'market', 'investment', 'finance', 'trading', 'shares', 'portfolio',
                'company', 'business', 'revenue', 'profit', 'price', 'market cap',
                'infosys', 'tesla', 'apple', 'google', 'microsoft', 'amazon',
                'crypto', 'bitcoin', 'blockchain', 'nft', 'defi',
                'programming', 'coding', 'software', 'development', 'api', 'database'
            ]
            
            # Check for non-wellness keywords first - if found, don't suggest products
            has_non_wellness = any(keyword in query_lower for keyword in non_wellness_keywords)
            if has_non_wellness:
                logger.info(f"Query contains non-wellness keywords, skipping product recommendations")
                return []
            
            # Only suggest products if wellness indicators are found and no non-wellness keywords
            if any(indicator in query_lower for indicator in wellness_indicators):
                relevant_categories = ["hair_vitamins_women", "skin_vitamins", "immunity_vitamins"]
        
        logger.info(f"Query analysis for '{query}': Found categories {relevant_categories}")
        return relevant_categories

    def format_recommendations(self, categories: List[str], language: str = "en") -> str:
        """
        Format product recommendations for the given categories
        """
        if not categories:
            return ""
        
        recommendations = []
        
        # Translate header text if language is not English
        header_text = "My IvyBears Recommendations for you:"
        if language != "en":
            from .translation_service import translation_service
            header_text = translation_service.translate_text(header_text, language)
        
        recommendations.append(f"\n\n**{header_text}**")
        
        for category in categories[:3]:  # Limit to 3 recommendations
            if category in self.product_mapping:
                product = self.product_mapping[category]
                
                # Use translated text if language is not English
                if language != "en-US":
                    from .translation_service import translation_service
                    name = translation_service.translate_text(product['name'], language)
                    description = translation_service.translate_text(product['description'], language)
                    benefits = [translation_service.translate_text(benefit, language) for benefit in product['benefits']]
                else:
                    name = product['name']
                    description = product['description']
                    benefits = product['benefits']
                
                recommendations.append(f"\n**{name}**")
                recommendations.append(f"{description}")
                recommendations.append("**Benefits:**")
                for benefit in benefits:
                    recommendations.append(f"- {benefit}")
                recommendations.append(f'[Discover now]({product["url"]})')
        
        # Import product service for footer text
        from .product_service import product_service
        
        # Get footer texts from product service
        footer_texts = product_service.get_footer_texts(language)
        
        if not footer_texts:
            # Fallback to hardcoded footer texts if not found in product service
            logger.warning(f"Footer texts not found in product service for language '{language}', using fallback")
            footer_texts = {
                "all_products_header": "All our products are:",
                "vegan_gummies": "100% vegan gummy bears",
                "no_additives": "No artificial additives", 
                "lab_tested": "Laboratory tested quality",
                "made_in_germany": "Made in Germany",
                "visit_store": "Visit us at [our online store](https://www.ivybears.de/) for more information and order today!"
            }
            
            # Translate footer texts if language is not English
            if language != "en":
                from .translation_service import translation_service
                try:
                    translated_footer = {}
                    for key, text in footer_texts.items():
                        if key == "visit_store":
                            # Handle the markdown link separately
                            link_text = "Visit us at our online store for more information and order today!"
                            translated_link = translation_service.translate_text(link_text, language)
                            translated_footer[key] = f"**{translated_link.replace('our online store', '[our online store](https://www.ivybears.de/)')}**"
                        else:
                            translated_footer[key] = translation_service.translate_text(text, language)
                    footer_texts = translated_footer
                except Exception as e:
                    logger.error(f"Error translating footer text: {e}")
                    # Fall back to English if translation fails
        
        recommendations.append(f"\n**{footer_texts['all_products_header']}**")
        recommendations.append(f"- {footer_texts['vegan_gummies']}")
        recommendations.append(f"- {footer_texts['no_additives']}")
        recommendations.append(f"- {footer_texts['lab_tested']}")
        recommendations.append(f"- {footer_texts['made_in_germany']}")
        
        recommendations.append(f'\n**{footer_texts["visit_store"]}**')
        
        return "\n".join(recommendations)

    def get_recommendations_for_query(self, query: str, language: str = "en") -> str:
        """
        Main method to get product recommendations for a user query
        Now uses the vector-based product service for better performance and consistency
        """
        try:
            logger.info(" ")
            logger.info("---------ada recommendations---------")
            logger.info(f"Generating recommendations for query: '{query}' in language: '{language}'")
            
            # Import product service
            from .product_service import product_service
            from .translation_service import translation_service
            
            # Search for product recommendations using the vector database
            search_results = product_service.search_product_recommendations(query, language, limit=3)
            
            if not search_results:
                logger.info("No product recommendations found in vector database")
                return ""
            
            # Format the recommendations in the same style as before
            recommendations = []
            
            # Translate header text if language is not English
            header_text = "My IvyBears Recommendations for you:"
            if language != "en":
                header_text = translation_service.translate_text(header_text, language)
            
            recommendations.append(f"\n\n**{header_text}**")
            
            # Format each product recommendation
            for result in search_results:
                # Use the pre-formatted recommendation if available, otherwise build from components
                if 'formatted_recommendation' in result and result['formatted_recommendation']:
                    # Use the pre-formatted recommendation but clean it up
                    formatted_rec = result['formatted_recommendation']
                    recommendations.append(formatted_rec)
                else:
                    # Build recommendation from components
                    name = result.get('translated_name', result.get('name', ''))
                    description = result.get('translated_description', result.get('description', ''))
                    benefits = result.get('translated_benefits', result.get('benefits', []))
                    url = result.get('url', 'https://www.ivybears.de/')
                    
                    recommendations.append(f"\n**{name}**")
                    recommendations.append(f"{description}")
                    recommendations.append("**Benefits:**")
                    for benefit in benefits:
                        recommendations.append(f"- {benefit}")
                    recommendations.append(f'[Discover now]({url})')
            
            # Add footer information from product service
            footer_texts = product_service.get_footer_texts(language)
            
            if footer_texts:
                # Use the footer texts from the product service
                recommendations.append(f"\n**{footer_texts['all_products_header']}**")
                recommendations.append(f"- {footer_texts['vegan_gummies']}")
                recommendations.append(f"- {footer_texts['no_additives']}")
                recommendations.append(f"- {footer_texts['lab_tested']}")
                recommendations.append(f"- {footer_texts['made_in_germany']}")
                recommendations.append(f'\n**{footer_texts["visit_store"]}**')
            else:
                # Fallback to hardcoded footer texts if not found in product service
                logger.warning(f"Footer texts not found in product service for language '{language}', using fallback")
                fallback_footer = {
                    "all_products_header": "All our products are:",
                    "vegan_gummies": "100% vegan gummy bears",
                    "no_additives": "No artificial additives", 
                    "lab_tested": "Laboratory tested quality",
                    "made_in_germany": "Made in Germany",
                    "visit_store": "Visit us at [our online store](https://www.ivybears.de/) for more information and order today!"
                }
                
                # Translate footer texts if language is not English
                if language != "en":
                    try:
                        translated_footer = {}
                        for key, text in fallback_footer.items():
                            if key == "visit_store":
                                # Handle the markdown link separately
                                link_text = "Visit us at our online store for more information and order today!"
                                translated_link = translation_service.translate_text(link_text, language)
                                translated_footer[key] = f"**{translated_link.replace('our online store', '[our online store](https://www.ivybears.de/)')}**"
                            else:
                                translated_footer[key] = translation_service.translate_text(text, language)
                        fallback_footer = translated_footer
                    except Exception as e:
                        logger.error(f"Error translating footer text: {e}")
                        # Fall back to English if translation fails
                
                recommendations.append(f"\n**{fallback_footer['all_products_header']}**")
                recommendations.append(f"- {fallback_footer['vegan_gummies']}")
                recommendations.append(f"- {fallback_footer['no_additives']}")
                recommendations.append(f"- {fallback_footer['lab_tested']}")
                recommendations.append(f"- {fallback_footer['made_in_germany']}")
                recommendations.append(f'\n**{fallback_footer["visit_store"]}**')
            
            logger.info(f"Successfully generated {len(search_results)} product recommendations")
            return "\n".join(recommendations)
            
        except Exception as e:
            logger.error(f"Error getting product recommendations: {str(e)}")
            return ""