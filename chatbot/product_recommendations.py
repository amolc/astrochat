from typing import Dict, List, Set
import re

class ProductRecommendationService:
    """
    Service for recommending IvyBears products based on user queries and health concerns.
    """
    
    def __init__(self):
        self.product_mapping = {
            'stress_relief': {
                'product': 'Stress Relief',
                'url': 'https://www.ivybears.de/products/ivybears-stress-relief',
                'keywords': ['stress', 'anxiety', 'worried', 'tension', 'overwhelmed', 'pressure', 'calm', 'relax', 'nervous']
            },
            'restful_sleep': {
                'product': 'Restful Sleep',
                'url': 'https://www.ivybears.de/products/women-s-hair-vitamins-boost-immune-restful-sleep',
                'keywords': ['sleep', 'insomnia', 'tired', 'fatigue', 'rest', 'bedtime', 'sleepy', 'drowsy', 'wake up', 'night', 'melatonin', 'lemon balm', 'zitronenmelisse']
            },
            'boost_energy': {
                'product': 'Boost Energy',
                'url': 'https://www.ivybears.de/products/women-s-hair-vitamins-vibrant-skin-boost-immune',
                'keywords': ['energy', 'tired', 'fatigue', 'exhausted', 'boost', 'vitality', 'stamina', 'alertness', 'active']
            },
            'boost_immune': {
                'product': 'Boost Immune',
                'url': 'https://www.ivybears.de/products/women-s-hair-vitamins-vibrant-skin-boost-immune',
                'keywords': ['immune', 'immunity', 'cold', 'flu', 'sick', 'infection', 'health', 'defense', 'protection', 'vitamin c']
            },
            'vibrant_skin': {
                'product': 'Vibrant Skin',
                'url': 'https://www.ivybears.de/products/ivybears-vibrant-skin',
                'keywords': ['skin', 'acne', 'complexion', 'glow', 'beauty', 'collagen', 'wrinkles', 'aging', 'radiant', 'hyaluronic acid', 'hyaluron', 'riboflavin']
            },
            'womens_hair': {
                'product': 'Women\'s Hair Vitamins',
                'url': 'https://www.ivybears.de/products/women-s-hair-vitamins-vibrant-skin-boost-immune',
                'keywords': ['hair', 'hair loss', 'thinning hair', 'hair growth', 'biotin', 'women hair', 'female hair']
            },
            'womens_hair_professional': {
                'product': 'Women\'s Hair Professional',
                'url': 'https://www.ivybears.de/products/women-s-hair-vitamins-vibrant-skin-boost-immune',
                'keywords': ['professional hair', 'advanced hair', 'hair treatment', 'hair therapy', 'severe hair loss']
            },
            'mens_hair': {
                'product': 'Men\'s Hair',
                'url': 'https://www.ivybears.de/products/women-s-hair-vitamins-vibrant-skin-boost-immune',
                'keywords': ['men hair', 'male hair', 'mens hair', 'baldness', 'receding hairline', 'hair loss men']
            },
            'protein_boost': {
                'product': 'Protein Boost',
                'url': 'https://www.ivybears.de/products/ivybears-protein-boost',
                'keywords': ['protein', 'muscle', 'workout', 'fitness', 'gym', 'strength', 'building', 'recovery', 'bcaa', 'amino acids', 'bodybuilding']
            },
            'boost_tan': {
                'product': 'Boost Tan',
                'url': 'https://www.ivybears.de/products/women-s-hair-vitamins-vibrant-skin-boost-immune',
                'keywords': ['tan', 'tanning', 'sun', 'bronze', 'golden', 'skin color', 'melanin']
            },
            'superpower_kids': {
                'product': 'Superpower Kids',
                'url': 'https://www.ivybears.de/products/ivybears-superpower-kids',
                'keywords': ['kids', 'children', 'child', 'pediatric', 'young', 'growth', 'development', 'multivitamin', 'immune system kids']
            }
        }
    
    def analyze_query(self, query: str) -> List[Dict[str, str]]:
        """
        Analyze user query and return relevant product recommendations.
        
        Args:
            query (str): User's question or concern
            
        Returns:
            List[Dict[str, str]]: List of recommended products with details
        """
        query_lower = query.lower()
        recommendations = []
        
        # Score each product based on keyword matches
        product_scores = {}
        
        for product_key, product_info in self.product_mapping.items():
            score = 0
            matched_keywords = []
            
            for keyword in product_info['keywords']:
                # Check if keyword is contained in the query (allows for variations like sleep/sleeping, stress/stressed)
                if keyword.lower() in query_lower:
                    score += 1
                    matched_keywords.append(keyword)
            
            if score > 0:
                product_scores[product_key] = {
                    'score': score,
                    'product': product_info['product'],
                    'url': product_info['url'],
                    'matched_keywords': matched_keywords
                }
        
        # Sort by score (highest first) and return top recommendations
        sorted_products = sorted(product_scores.items(), key=lambda x: x[1]['score'], reverse=True)
        
        for product_key, product_data in sorted_products[:3]:  # Top 3 recommendations
            recommendations.append({
                'product_name': product_data['product'],
                'product_url': product_data['url'],
                'relevance_score': product_data['score'],
                'matched_keywords': product_data['matched_keywords']
            })
        
        return recommendations
    
    def format_recommendations(self, recommendations: List[Dict[str, str]]) -> str:
        """
        Format product recommendations into a user-friendly string.
        
        Args:
            recommendations (List[Dict[str, str]]): List of product recommendations
            
        Returns:
            str: Formatted recommendation text
        """
        if not recommendations:
            return ""
        
        recommendation_text = "\n\n**🐻 IvyBears Product Recommendations:**\n\n"
        
        for i, rec in enumerate(recommendations, 1):
            recommendation_text += f"{i}. **{rec['product_name']}** - Perfect for your needs!\n"
            recommendation_text += f"   🛒 [Shop Now]({rec['product_url']})\n\n"
        
        recommendation_text += "*I've handpicked these IvyBears products just for you! 🌟 They're specially chosen to support your wellness journey and help you achieve your health goals. Happy shopping! 💚*"
        
        return recommendation_text
    
    def get_recommendations_for_query(self, query: str) -> str:
        """
        Get formatted product recommendations for a user query.
        
        Args:
            query (str): User's question or concern
            
        Returns:
            str: Formatted recommendation text or empty string if no matches
        """
        recommendations = self.analyze_query(query)
        return self.format_recommendations(recommendations)