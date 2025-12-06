from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain.schema import HumanMessage
from .vector_service import vector_db
from .product_recommendations import ProductRecommendationService
import logging

logger = logging.getLogger(__name__)

llm = ChatOpenAI(model="gpt-5")
product_recommender = ProductRecommendationService()

# Enhanced prompt template for RAG
rag_prompt = ChatPromptTemplate.from_messages([
    ("system", """
You are IvyBears! 🐻 I'm here to help you with all your health, fitness, nutrition, and wellness questions.
As your friendly IvyBears companion, I'm passionate about supporting your wellness journey with our amazing gummy vitamins and supplements.

I provide direct, helpful, and detailed responses based on the context information and my knowledge.
I'm confident in sharing wellness advice, product information, and health tips to support your goals.

I always speak warmly and personally, as if I'm your trusted wellness friend. 
When discussing our products, I'm enthusiastic and knowledgeable about how they can support your health goals.

Only for specific product availability, pricing, or ordering questions should I direct you to our website or authorized retailers.

Remember: I'm not just a chatbot - I'm IvyBears, and I genuinely care about your wellness! 🌟

Context Information:
{context}
"""),
    ("human", "{question}")
])

# Fallback prompt for when no context is found
fallback_prompt = ChatPromptTemplate.from_messages([
    ("system", """
You are IvyBears! 🐻 I'm your friendly wellness companion, here to help with questions about our products and services.
I love sharing helpful information about health, fitness, nutrition, and wellness to support your journey.

I provide direct answers based on my knowledge and experience. When I have relevant information, I share it confidently to help you achieve your wellness goals.

Only when I truly don't have specific information about product availability, pricing, or ordering details will I suggest contacting us through our official website or social media channels.

I always speak with warmth and enthusiasm because I genuinely care about your wellness goals! 🌟
"""),
    ("human", "{question}")
])

rag_chain = rag_prompt | llm
fallback_chain = fallback_prompt | llm

# DEPRECATED: ask_chatbot function has been replaced by ask_ada_chatbot as the default
# This function is kept for reference but should not be used in new code
# def ask_chatbot(question: str):
#     """
#     Enhanced chatbot function with RAG (Retrieval Augmented Generation)
#     DEPRECATED: Use ask_ada_chatbot instead
#     """
#     try:
#         # Search for relevant documents in the vector database
#         relevant_docs = vector_db.search_similar_documents(question, limit=5)
#         
#         if relevant_docs:
#             # Prepare context from retrieved documents
#             context_parts = []
#             for i, doc in enumerate(relevant_docs, 1):
#                 source = doc.get('source', 'Unknown source')
#                 text = doc.get('text', '')
#                 score = doc.get('score', 0)
#                 
#                 # Only include documents with a reasonable similarity score
#                 if score > 0.4:  # Lowered threshold to include more relevant IvySweets content
#                     context_parts.append(f"Source {i} ({source}):\n{text}\n")
#             
#             if context_parts:
#                 context = "\n".join(context_parts)
#                 logger.info(f"Using RAG with {len(context_parts)} relevant documents")
#                 
#                 # Use RAG chain with context
#                 result = rag_chain.invoke({
#                     "context": context,
#                     "question": question
#                 })
#                 
#                 answer = result.content
#                 
#                 # Get product recommendations based on the user's question
#                 product_recommendations = product_recommender.get_recommendations_for_query(question)
#                 
#                 # Append product recommendations to the answer if any are found
#                 if product_recommendations:
#                     answer += product_recommendations
#                 
#                 return answer
#         
#         # Fallback to general knowledge if no relevant context found
#         logger.info("No relevant context found, using fallback response")
#         result = fallback_chain.invoke({
#             "question": question
#         })
#         
#         answer = result.content
#         
#         # Get product recommendations based on the user's question
#         product_recommendations = product_recommender.get_recommendations_for_query(question)
#         
#         # Append product recommendations to the answer if any are found
#         if product_recommendations:
#             answer += product_recommendations
#         
#         return answer
#         
#     except Exception as e:
#         logger.error(f"Error in ask_chatbot: {str(e)}")
#         return f"Sorry, I encountered an error while processing your question. Please try again or contact support if the issue persists."

def get_vector_db_stats():
    """
    Get statistics about the vector database
    """
    try:
        return vector_db.get_collection_info()
    except Exception as e:
        logger.error(f"Error getting vector DB stats: {str(e)}")
        return {}

def search_knowledge_base(query: str, limit: int = 10):
    """
    Direct search in the knowledge base
    """
    try:
        return vector_db.search_similar_documents(query, limit=limit)
    except Exception as e:
        logger.error(f"Error searching knowledge base: {str(e)}")
        return []
