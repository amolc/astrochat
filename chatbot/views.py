from django.shortcuts import render
import uuid
import time
from decimal import Decimal
from django.utils import timezone
import json
import requests
import os
import traceback
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.core.cache import cache
from .transcription_service import TranscriptionService
from .ada_services import ask_ada_chatbot

from .tts_service import google_tts_service, ElevenLabsTTSService
from .vector_cache_service import vector_qa_cache
from .vector_service import vector_db # Import the global instance of VectorDatabaseService
from .question_bank_service import QuestionBankService
from .text_formatting_service import TextFormatter
from .ada_product_recommendations import AdaProductRecommendationService
from .translation_service import translation_service
import logging
from typing import Optional, List, Dict, Any
from datetime import datetime

logger = logging.getLogger(__name__)

# Initialize the question bank service
question_bank = QuestionBankService()

# Initialize text formatter and product recommender
text_formatter = TextFormatter()
ada_product_recommender = AdaProductRecommendationService()

def chat_interface(request):
    """Render the chat interface template"""
    return render(request, 'chatbot/chat.html')

class ProductRecommendationView(APIView):
    """API endpoint for getting product recommendations based on selected tags"""
    
    def post(self, request):
        try:
            # Get the selected feelings and goals from the request
            feelings = request.data.get("feelings", [])
            goals = request.data.get("goals", [])
            
            if not feelings and not goals:
                return Response({"error": "No tags provided"}, status=400)
            
            # Combine feelings and goals into a single query string
            tags = feelings + goals
            query = " ".join(tags)
            
            # Use the AdaProductRecommendationService to get recommendations
            recommendations = ada_product_recommender.analyze_query(query)
            formatted_recommendations = []
            
            # Format the top 3 recommendations
            for category in recommendations[:3]:
                if category in ada_product_recommender.product_mapping:
                    product = ada_product_recommender.product_mapping[category]
                    formatted_recommendations.append({
                        'name': product['name'],
                        'description': product['description'],
                        'benefits': product['benefits'],
                        'url': product['url']
                    })
            
            return Response({
                "recommendations": formatted_recommendations,
                "general_info": {
                    "features": [
                        "100% vegan gummy bears",
                        "No artificial additives",
                        "Laboratory tested quality",
                        "Made in Germany"
                    ],
                    "store_url": "https://www.ivybears.de/"
                }
            })
            
        except Exception as e:
            logger.error(f"Error getting product recommendations: {str(e)}")
            return Response({"error": "Failed to get product recommendations"}, status=500)

class ChatView(APIView):
    def post(self, request):
        # Accept 'query' field (matching frontend) but also support 'question' for backward compatibility
        start_time = time.time()
        logger.info(f"Received request with data: {request.data}")
        query = request.data.get("query") or request.data.get("question", "")
        if not query:
            return Response({"error": "No query provided"}, status=400)
        
        # Parse rich session_id for enhanced user context
        session_id = request.data.get("session_id") or str(uuid.uuid4())
        # Decrypt session_id early; use decrypted value for logging where available
        try:
            from .encryption_service import decrypt_session_data
            _decrypted = decrypt_session_data(session_id)
            effective_session_id = _decrypted if _decrypted else session_id
        except Exception:
            effective_session_id = session_id
      
      
        lang = request.data.get("lang", "en-US") # Default to en-US if not provided
        assist_name = request.data.get("assist_name", "ada") # Default to 'ada' if not provided
        # Optional question bank similarity threshold (0.50–0.99)
        qb_threshold_raw = request.data.get("qb_threshold")
        qb_threshold = None
        try:
            if qb_threshold_raw is not None:
                qb_threshold = float(qb_threshold_raw)
                # Clamp to safe range
                qb_threshold = max(0.50, min(0.99, qb_threshold))
        except Exception:
            qb_threshold = None
        session_info = self.parse_session_id(session_id)
        # If we successfully parsed rich session info (e.g., JSON), normalize session_id for storage
        try:
            if session_info.get('timestamp') and session_info.get('ip_address') and session_info.get('platform'):
                normalized_sid_parts = [
                    session_info.get('timestamp'),
                    session_info.get('ip_address'),
                    session_info.get('country') or '',
                    session_info.get('timezone') or '',
                    session_info.get('platform'),
                    session_info.get('browser_lang') or '',
                    session_info.get('screen_resolution') or ''
                ]
                effective_session_id = '_'.join([str(p) for p in normalized_sid_parts if p is not None])
        except Exception:
            # Keep existing effective_session_id if normalization fails
            pass
        user_message_id = str(uuid.uuid4())
        # Prefer IP from decrypted session_id; fallback to detected client IP
        ip_address = session_info.get('ip_address') or self.get_client_ip(request)
        # Use actual request User-Agent; fallback to any session info (usually absent)
        user_agent = request.META.get('HTTP_USER_AGENT', session_info.get('user_agent', 'unknown'))
        detected_language = lang

        # Intentionally DO NOT log the raw user query as a separate message.
        # Per product decision, only the final bot/question-bank response is logged,
        # with the original query attached to that response for searchability.

       
    
        # CACHE LOOKUP: Check for cached response first
        # cached_response = vector_qa_cache.get_cached_response(query, assist_name, lang)
        # if cached_response:
        #     # Return cached response immediately without database overhead
        #     answer = cached_response["answer"]
        #     end_time = time.time()
        #     response_time = Decimal(str(round(end_time - start_time, 3)))

        #     # Update comprehensive cache access statistics (replaces database entry)
        #     # Only update cache stats if this is a vector cache hit (has cache_id)
        #     if "cache_id" in cached_response:
        #         vector_qa_cache.update_access_stats(
        #             cached_response["cache_id"],
        #             response_time=float(response_time),
        #             session_id=session_id,
        #             ip_address=ip_address
        #         )
        #     # For question bank results, we could add separate tracking here if needed

        #     # Log bot response to vector DB
        #     message_id = str(uuid.uuid4())
        #     vector_db.add_chat_message_log(
        #         message_id=message_id,
        #         session_id=session_id,
        #         message_type='cache',  # Mark as a cached response
        #         content=answer,
        #         query=query,  # Pass the original query
        #         ip_address=ip_address,
        #         user_agent=user_agent,
        #         lang=lang,
        #         assist_name=assist_name,
        #         country=session_info.get('country'),
        #         timezone=session_info.get('timezone'),
        #         platform=session_info.get('platform'),
        #         device_type=session_info.get('device_type'),
        #         os_info=session_info.get('os_info'),
        #         browser_lang=session_info.get('browser_lang'),
        #         screen_resolution=session_info.get('screen_resolution'),
        #         timestamp=time.time(),
        #         start_time=start_time,
        #         end_time=end_time,
        #         response_time=float(response_time)
        #     )

        #     logger.info(f"🚀 CACHE HIT! Response time: {response_time}s (similarity: {cached_response.get('similarity_score', 1.0):.3f}) - Original source may have been question bank or Ada knowledgebase")

        #     # Translate the answer if needed

        #     return Response({
        #         "answer": answer,
        #         "session_id": session_id,
        #         "message_id": message_id,  # Use the message_id from vector DB logging
        #         "cached": True,
        #         "cache_similarity": cached_response.get('similarity_score', 1.0),
        #         "cache_type": "vector_semantic",
        #         "response_time": float(response_time),
        #         "assist_name": assist_name,  # Include assist_name parameter
        #         "query": query,  # Include original query
        #         "lang": lang,  # Include language parameter
        #         "detected_language": lang,  # Include detected language parameter
        #     })

        # # No cache hit - check question bank first
        # logger.info(f"🔍 NO CACHE HIT - Checking question bank for answer")
        
        # Try to find answer in question bank
        # Allow overriding similarity threshold for experimentation
        # Prefer semantic search without a strict threshold so we always get the best match
        question_bank_result = (
            question_bank.find_answer(query, threshold=qb_threshold if qb_threshold is not None else None)
        )

        # Fallback: if strict threshold was provided and no result, try top match without threshold
        if not question_bank_result:
            question_bank_result = question_bank.find_answer(query, threshold=None)

        # Fallback to list-style semantic search if still no result
        if not question_bank_result:
            try:
                top_matches = question_bank.search_questions(query=query, limit=1, threshold=None)
                if top_matches:
                    question_bank_result = top_matches[0]
            except Exception:
                question_bank_result = None

        # Enforce minimum similarity threshold for any question bank match
        effective_threshold = (
            float(qb_threshold) if qb_threshold is not None else float(getattr(question_bank, 'similarity_threshold', 0.90))
        )
        if question_bank_result and float(question_bank_result.get('similarity_score', 0.0)) < effective_threshold:
            logger.info(
                f"Skipping question bank match: score {float(question_bank_result.get('similarity_score', 0.0)):.3f} < threshold {effective_threshold:.2f}"
            )
            question_bank_result = None
        
        if question_bank_result:
            # Use answer from question bank
            raw_qb_answer = question_bank_result["answer"]
            question_bank_id = question_bank_result["id"]
            question_bank_score = question_bank_result["similarity_score"]
            logger.info(f"🔍 QB hit inside polish branch: score={question_bank_score}, id={question_bank_id}")

            # Policy-polish the QB answer through the same prompt
            from .ada_services import get_nuno_prompt, get_ada_prompt, get_reg_prompt, llm
            policy_prompt = {"nuno": get_nuno_prompt, "ada": get_ada_prompt, "reg": get_reg_prompt}[assist_name.lower()]
            chain = policy_prompt() | llm
            logger.info(f"🔄 Polishing QB answer for ID {question_bank_id} via {assist_name} prompt")
            polished = chain.invoke({"context": raw_qb_answer, "question": query}).content
            logger.info(f"✅ Polished answer: {polished[:200]}…")
            
            # Optionally update Qdrant with the polished answer for future hits
            try:
                from qdrant_client import QdrantClient
                QdrantClient(host="13.211.110.17", port=6333).set_payload(
                    collection_name="question_bank",
                    payload={"answer": polished},
                    points=[question_bank_id]
                )
                logger.info(f"♻️  Updated QB record {question_bank_id} with policy-aligned answer")
            except Exception as e:
                logger.warning(f"Could not write polished answer back to QB: {e}")
            
            answer = polished
            end_time = time.time()
            response_time = Decimal(str(round(end_time - start_time, 3)))
            
            logger.info(f"🎯 QUESTION BANK MATCH FOUND! Similarity score: {question_bank_score:.3f}, ID: {question_bank_id}")
            
            # Add product recommendations to question bank answer if not already present
            product_recommendations = ada_product_recommender.get_recommendations_for_query(answer, lang)
            if product_recommendations and product_recommendations not in answer:
                answer = answer + product_recommendations
                logger.info("Added product recommendations to question bank answer")
            
            is_from_question_bank = True
            is_from_ada_knowledgebase = False
            ada_knowledge_id = None
            ada_knowledge_score = None

            # Translate the answer if needed
            translated_answer = self.translate_answer(answer, lang)
              # Log bot response to vector DB
            message_id = str(uuid.uuid4())
            vector_db.add_chat_message_log(
                message_id=message_id,
                session_id=effective_session_id,
                message_type='questionbank',  # Mark as a question bank response
                content=answer,
                query=query,  # Pass the original query
                ip_address=ip_address,
                user_agent=user_agent,
                lang=lang,
                detected_language=detected_language, 
                assist_name=assist_name,
                country=session_info.get('country'),
                timezone=session_info.get('timezone'),
                platform=session_info.get('platform'),
                device_type=session_info.get('device_type'),
                os_info=session_info.get('os_info'),
                browser_lang=session_info.get('browser_lang'),
                screen_resolution=session_info.get('screen_resolution'),
                timestamp=session_info.get('timestamp'),
                start_time=start_time,
                end_time=end_time,
                response_time=float(response_time)

            )

            # Add to vector cache for question bank responses to improve speed
            try:
                vector_qa_cache.cache_response(
                    question=query,
                    answer=translated_answer,  # Cache the translated answer
                    assist_name=assist_name,
                    lang=lang
                )
                logger.info(f"Inserted question bank response into cache: {query[:50]}...")
            except Exception as e:
                logger.error(f"Failed to cache question bank response: {str(e)}")

            return Response({
                "answer": translated_answer,  # Return the translated answer
                "session_id": session_id,
                "message_id": message_id,  # Use the message_id from vector DB logging
                "cached": False,
                "from_question_bank": is_from_question_bank,
                "question_bank_id": question_bank_id if is_from_question_bank else None,
                "similarity_score": question_bank_score if is_from_question_bank else None,
                "from_ada_knowledgebase": is_from_ada_knowledgebase if 'is_from_ada_knowledgebase' in locals() else False,
                "ada_knowledge_id": ada_knowledge_id if 'ada_knowledge_id' in locals() and ada_knowledge_id else None,
                "ada_knowledge_score": ada_knowledge_score if 'ada_knowledge_score' in locals() and ada_knowledge_score else None,
                "detected_language": detected_language,  # ISO 639-1 format (2-letter code)
                "assist_name": assist_name,  # Include assist_name parameter
                "query": query,  # Include original query
                "lang": lang  # Include language parameter
            })

        else:
            # No question bank hit, proceed to Ada knowledgebase
            logger.info("No question bank hit, asking Ada knowledgebase")
            is_from_question_bank = False
            question_bank_id = None
            question_bank_score = None

            # Get answer from Ada knowledgebase (correct argument order)
            # Signature: ask_ada_chatbot(question, chatbot_type, lang, session_id)
            answer, detected_language = ask_ada_chatbot(query, assist_name, lang, session_id)
            logger.info(f"\033[92mDetected answer language: {detected_language}\033[0m")
            is_from_ada_knowledgebase = True
            ada_knowledge_id = None  # ada_response.get("id") - not available from string response
            ada_knowledge_score = None  # ada_response.get("similarity_score") - not available from string response

            # # Translate the answer if needed
            # translated_answer = self.translate_answer(answer, lang)

            # Log bot response to vector DB
            message_id = str(uuid.uuid4())
            end_time = time.time()
            response_time = Decimal(str(round(end_time - start_time, 3)))

            vector_db.add_chat_message_log(
                message_id=message_id,
                session_id=effective_session_id,
                message_type='bot',
                content=answer,
                query=query,  # Pass the original query
                response_time=float(response_time),
                ip_address=ip_address,
                user_agent=user_agent,
                lang=lang,
                detected_language=detected_language,
                assist_name=assist_name,
                country=session_info.get('country'),
                timezone=session_info.get('timezone'),
                platform=session_info.get('platform'),
                device_type=session_info.get('device_type'),
                os_info=session_info.get('os_info'),
                browser_lang=session_info.get('browser_lang'),
                screen_resolution=session_info.get('screen_resolution'),
                timestamp=session_info.get('timestamp'),
                start_time=start_time,
                end_time=end_time
            )

            # Add to vector cache for all responses to improve speed
            try:
                vector_qa_cache.cache_response(
                    question=query,
                    answer=answer,  # Cache the translated answer
                    assist_name=assist_name,
                    lang=lang
                )
                logger.info(f"Inserted  response into cache: {query[:50]}...")
            except Exception as e:
                logger.error(f"Failed to cache response line 299: {str(e)}")

            # Detect the language of the user's query
         

            return Response({
                "answer": answer,  # Return the translated answer
                "session_id": session_id,
                "message_id": message_id,  # Use the message_id from vector DB logging
                "cached": False,
                "from_question_bank": is_from_question_bank,
                "question_bank_id": question_bank_id if is_from_question_bank else None,
                "similarity_score": question_bank_score if is_from_question_bank else None,
                "from_ada_knowledgebase": is_from_ada_knowledgebase if 'is_from_ada_knowledgebase' in locals() else False,
                "ada_knowledge_id": ada_knowledge_id if 'ada_knowledge_id' in locals() and ada_knowledge_id else None,
                "ada_knowledge_score": ada_knowledge_score if 'ada_knowledge_score' in locals() and ada_knowledge_score else None,
                "detected_language": detected_language,  # ISO 639-1 format (2-letter code)
                "assist_name": assist_name,  # Include assist_name parameter
                "query": query,  # Include original query
                "lang": lang  # Include language parameter
            })
    
    def translate_answer(self, answer: str, lang: str) -> str:
        """
        Translate the answer to the target language if not English
        
        Args:
            answer (str): The answer to translate
            lang (str): Target language code
            
        Returns:
            str: Translated answer or original if translation fails/not needed
        """
        if lang and lang.lower() != "en" and lang.lower() != "null":
            # Detect the language of the answer
            detected_lang = translation_service.detect_language(answer)
            if detected_lang and detected_lang.lower() == lang.lower():
                logger.info(f"Answer already in target language '{lang}', skipping translation.")
                return answer
            return translation_service.translate_text(answer, lang)
        return answer

    def _is_identity_query(self, text: str) -> bool:
        """Detect if the user is asking about the assistant's identity."""
        if not text:
            return False
        q = text.strip().lower()
        identity_phrases = [
            "who are you",
            "what is your name",
            "what's your name",
            "who am i talking to",
            "who am i chatting with",
            "introduce yourself",
            "tell me about yourself",
            "who is ada",
            "who is nuno",
            "who is reg"
        ]
        return any(p in q for p in identity_phrases)

    def _build_identity_response(self, assist_name: str) -> str:
        """Return a personality‑aligned identity introduction for the assistant."""
        name = (assist_name or "Ada").strip()
        name_lower = name.lower()

        if name_lower == "nuno":
            header = "Hi! I’m Nuno, your sweets and health advisor from IvyBears."
            body = (
                "I keep things friendly and practical, with complete, well‑structured answers. "
                "Ask me anything about our vegan gummies, daily wellness routines, and how to feel your best."
            )
            bullets = [
                "Style: clear 3–4 sentence answers with concise bullet points",
                "Focus: nutrition, wellness habits, and our gummy vitamins",
                "Tone: warm, helpful, and easy to act on"
            ]
        elif name_lower == "reg":
            header = "Hi! I’m Reg, your fitness and health companion from IvyBears."
            body = (
                "I give structured, goal‑oriented guidance on energy, performance, and recovery. "
                "Expect concise, complete responses that help you move forward confidently."
            )
            bullets = [
                "Style: complete answers plus 2–3 actionable bullets",
                "Focus: energy, performance, sleep, and recovery support",
                "Tone: motivating, clear, and practical"
            ]
        else:
            # Default to Ada
            header = "Hi! I’m Ada, your friendly wellness companion from IvyBears."
            body = (
                "I provide complete, well‑structured answers about health, beauty, and our vegan gummies. "
                "I’m here to help with positive, clear guidance tailored to you."
            )
            bullets = [
                "Style: 3–4 complete sentences with helpful bullet points",
                "Focus: hair, skin, immunity, sleep, and daily wellness",
                "Tone: warm, professional, and confidence‑building"
            ]

        lines = [header, body, "**How I’ll help:**"]
        lines.extend([f"- {b}" for b in bullets])
        return "\n".join(lines)
    
    def get_client_ip(self, request):
        """Get the client's IP address with enhanced proxy detection"""
        # List of headers to check for real client IP (in order of preference)
        ip_headers = [
            'HTTP_CF_CONNECTING_IP',      # Cloudflare
            'HTTP_X_REAL_IP',             # Nginx proxy_pass
            'HTTP_X_FORWARDED_FOR',       # Standard proxy header
            'HTTP_X_FORWARDED',           # Alternative proxy header
            'HTTP_X_CLUSTER_CLIENT_IP',   # Cluster environments
            'HTTP_FORWARDED_FOR',         # RFC 7239
            'HTTP_FORWARDED',             # RFC 7239
            'REMOTE_ADDR'                 # Direct connection
        ]
        
        for header in ip_headers:
            ip = request.META.get(header)
            if ip:
                # Handle comma-separated IPs (take the first one)
                if ',' in ip:
                    ip = ip.split(',')[0].strip()
                
                # Clean up the IP
                ip = ip.strip()
                
                # Skip localhost/private IPs if we have other options
                if ip and not self._is_private_ip(ip):
                    logger.debug(f"Found client IP {ip} from header {header}")
                    return ip
                elif ip and ip != '127.0.0.1':
                    # Store private IP as fallback
                    fallback_ip = ip
        
        # If we only found private/localhost IPs, use the fallback
        if 'fallback_ip' in locals():
            logger.debug(f"Using fallback private IP: {fallback_ip}")
            return fallback_ip
            
        # Final fallback
        logger.warning("Could not determine client IP, using 127.0.0.1")
        return '127.0.0.1'
    
    def _is_private_ip(self, ip):
        """Check if IP is private/localhost"""
        if not ip:
            return True
        
        # Remove any port numbers
        ip = ip.split(':')[0]
        
        try:
            import ipaddress
            ip_obj = ipaddress.ip_address(ip)
            return ip_obj.is_private or ip_obj.is_loopback
        except ValueError:
            # If IP parsing fails, consider it private for safety
            return True

    def parse_session_id(self, session_id):
        """
        Parse the rich session_id format to extract detailed user information.
        Handles both encrypted and unencrypted session IDs.
        Format: timestamp_ip_country_timezone_platform_lang_resolution
        Example: 2025-11-15T16:15:42.706Z_58.84.62.52_India_Asia/Calcutta_MacIntel_en-US_1470x956
        """
        parsed_data = {
            'timestamp': None,
            'ip_address': None,
            'country': None,
            'timezone': None,
            'platform': None,
            'browser_lang': None,
            'screen_resolution': None,
            'device_type': None,
            'os_info': None
        }
        
        if not session_id:
            return parsed_data
            
        try:
            # First, try to decrypt the session ID
            from .encryption_service import decrypt_session_data
            decrypted_session_id = decrypt_session_data(session_id)
            
            if decrypted_session_id:
                # Successfully decrypted, use the decrypted data
                session_id_to_parse = decrypted_session_id
                logger.debug(f"Successfully decrypted session ID")
            else:
                # Decryption failed, assume it's unencrypted (backward compatibility)
                session_id_to_parse = session_id
                logger.debug(f"Using unencrypted session ID (backward compatibility)")
                
        except Exception as e:
            logger.warning(f"Decryption failed, falling back to unencrypted parsing: {str(e)}")
            session_id_to_parse = session_id
        
        try:
            # First, attempt to parse JSON-formatted session information
            import json
            json_candidate = session_id_to_parse
            # Handle possible double-encoded JSON strings (e.g., "{...}")
            if isinstance(json_candidate, str) and json_candidate.strip().startswith('"') and '{' in json_candidate:
                try:
                    json_candidate = json.loads(json_candidate)
                except Exception:
                    pass
            if isinstance(json_candidate, str) and json_candidate.strip().startswith('{'):
                try:
                    obj = json.loads(json_candidate)
                    # Map fields from JSON keys to our parsed_data structure
                    parsed_data['timestamp'] = obj.get('timestamp') or obj.get('time')
                    parsed_data['ip_address'] = obj.get('ipAddress') or obj.get('ip')
                    # Country might be full name or code; store what we have
                    parsed_data['country'] = obj.get('country') or obj.get('countryCode')
                    parsed_data['timezone'] = obj.get('timezone')
                    platform = obj.get('platform') or obj.get('device') or obj.get('uaPlatform')
                    parsed_data['platform'] = platform
                    parsed_data['browser_lang'] = obj.get('browserLang') or obj.get('lang') or obj.get('language')
                    parsed_data['screen_resolution'] = obj.get('screenResolution') or obj.get('screen')

                    # Infer device type and OS from platform
                    if platform:
                        if 'iPhone' in platform or 'iPad' in platform:
                            parsed_data['device_type'] = 'mobile'
                            parsed_data['os_info'] = 'iOS'
                        elif 'Android' in platform:
                            parsed_data['device_type'] = 'mobile'
                            parsed_data['os_info'] = 'Android'
                        elif 'MacIntel' in platform or 'Macintosh' in platform:
                            parsed_data['device_type'] = 'desktop'
                            parsed_data['os_info'] = 'macOS'
                        elif 'Win' in platform:
                            parsed_data['device_type'] = 'desktop'
                            parsed_data['os_info'] = 'Windows'
                        elif 'Linux' in platform:
                            parsed_data['device_type'] = 'desktop'
                            parsed_data['os_info'] = 'Linux'
                        else:
                            parsed_data['device_type'] = parsed_data['device_type'] or 'unknown'
                            parsed_data['os_info'] = parsed_data['os_info'] or 'unknown'

                    # JSON parse succeeded; return early
                    return parsed_data
                except Exception as je:
                    logger.warning(f"Failed to parse JSON session_id: {je}")

            # Fallback to underscore-delimited format
            # Split by underscore, but handle the timezone which might contain underscores
            parts = session_id_to_parse.split('_')
            
            if len(parts) >= 7:
                # Parse timestamp (first part)
                parsed_data['timestamp'] = parts[0]
                
                # Parse IP address (second part)
                parsed_data['ip_address'] = parts[1]
                
                # Parse country (third part)
                parsed_data['country'] = parts[2]
                
                # Parse timezone (fourth part - might contain slashes)
                parsed_data['timezone'] = parts[3]
                
                # Parse platform (fifth part)
                platform = parts[4]
                parsed_data['platform'] = platform
                
                # Infer device type and OS from platform
                if 'iPhone' in platform or 'iPad' in platform:
                    parsed_data['device_type'] = 'mobile'
                    parsed_data['os_info'] = 'iOS'
                elif 'Android' in platform:
                    parsed_data['device_type'] = 'mobile'
                    parsed_data['os_info'] = 'Android'
                elif 'MacIntel' in platform or 'Macintosh' in platform:
                    parsed_data['device_type'] = 'desktop'
                    parsed_data['os_info'] = 'macOS'
                elif 'Win' in platform:
                    parsed_data['device_type'] = 'desktop'
                    parsed_data['os_info'] = 'Windows'
                elif 'Linux' in platform:
                    parsed_data['device_type'] = 'desktop'
                    parsed_data['os_info'] = 'Linux'
                else:
                    parsed_data['device_type'] = 'unknown'
                    parsed_data['os_info'] = 'unknown'
                
                # Parse browser language (sixth part)
                parsed_data['browser_lang'] = parts[5]
                
                # Parse screen resolution (seventh part)
                parsed_data['screen_resolution'] = parts[6]
                
        except Exception as e:
            logger.warning(f"Failed to parse session_id {session_id}: {str(e)}")
            
        return parsed_data

class ChatHistoryView(APIView):
    def get(self, request, session_id):
        """Get chat history for a specific session from the vector database"""
        chat_messages = vector_db.get_chat_history(session_id)
        
        history = []
        for message in chat_messages:
            message_data = {
                'id': message.get('message_id'),
                'message_type': message.get('message_type'),
                'content': message.get('content'),
                'timestamp': message.get('timestamp'),
            }
            # Include response time for bot messages
            if message.get('message_type') == 'bot' and message.get('response_time'):
                message_data['response_time'] = float(message['response_time'])
            history.append(message_data)
        
        return Response({
            'session_id': session_id,
            'message_count': len(history),
            'messages': history
        })


class TTSView(APIView):
    """
    Text-to-Speech endpoint for converting text to audio using Google TTS API.
    This endpoint handles TTS requests securely from the backend.
    Supports both chunked and full message processing.
    """
    
    def post(self, request):
        # Handle cases where request.data might not be properly parsed
        if isinstance(request.data, str):
            try:
                import json
                request_data = json.loads(request.data)
            except json.JSONDecodeError:
                return Response({"error": "Invalid JSON format"}, status=400)
        else:
            request_data = request.data
        
        # Get text, language, and optional voice from request

        # logger.info(f"Received TTS request: {request_data}")
        text = request_data.get("text", "")
        language_code = request_data.get("lang", "en-US")
        # Normalize language codes to expected format and apply safe fallback
        # Examples: en -> en-US, en_us -> en-US, en-gb -> en-GB
        if not language_code:
            language_code = "en-US"
        else:
            lang_norm = str(language_code).strip().replace("_", "-")
            if lang_norm.lower() == "en":
                language_code = "en-US"
            elif "-" in lang_norm:
                parts = lang_norm.split("-")
                if len(parts) == 2:
                    language_code = parts[0].lower() + "-" + parts[1].upper()
                else:
                    language_code = lang_norm
            else:
                language_code = lang_norm
        voice_name = request_data.get("voice", None)  # Optional voice parameter
        assist_name = request_data.get("assist_name", None) # Optional assist_name parameter
        
        logger.info(f"Received TTS request ->language_code: {language_code} , voice_name: {voice_name}, assist_name: {assist_name}")

        # Check if this is a full message request (new approach)
        is_full_message = request_data.get("full_message", False)
        
        # Check if this is a streaming request
        is_streaming = request_data.get("streaming", False)
        
        if not text:
            return Response({"error": "No text provided"}, status=400)
        
        # Validate text length (Google TTS has limits)
        if len(text) > 5000:
            return Response({"error": "Text too long. Maximum 5000 characters allowed."}, status=400)
        
        # Auto-enable streaming for long texts to avoid Google TTS API errors
        # This ensures that texts with long sentences get properly chunked
        if len(text) > 200 and not is_streaming:
            logger.info(f"Auto-enabling streaming for text length: {len(text)} characters")
            is_streaming = True
        
        try:
            # Check cache first for TTS requests
            cache_key = f"tts_{hash(text + language_code + (voice_name or ''))}"
            cached_result = cache.get(cache_key)
            
            if cached_result:
                logger.info(f"TTS cache hit for text length: {len(text)}")
                result = cached_result
            else:
                logger.info(f"TTS cache miss, generating audio for text length: {len(text)}")
                
                if is_streaming:
                    # For streaming, use chunked processing
                    result = self._generate_streaming_audio(text, language_code, voice_name, assist_name)
                else:
                    # Regular full message processing - clean HTML first
                    cleaned_text = google_tts_service._clean_html_from_text(text)
                    result = google_tts_service.synthesize_speech(cleaned_text, language_code, voice_name, assist_name)
                
                # Cache the result for 24 hours
                if result and result.get("audioContent"):
                    cache.set(cache_key, result, timeout=86400)  # 24 hours
            
            # For full message requests, ensure we return base64 audio content
            if is_full_message:
                if result and result.get("audioContent"):
                    response_data = {
                        "audioContent": result["audioContent"],
                        "text": text,
                        "language_code": language_code,
                        "streaming": is_streaming,
                        "chunks": result.get("chunks", 1)
                    }
                    
                    # Add performance metrics if available
                    if "processing_time" in result:
                        response_data["processing_time"] = result["processing_time"]
                    if "chunk_times" in result:
                        response_data["chunk_times"] = result["chunk_times"]
                    if "combine_time" in result:
                        response_data["combine_time"] = result["combine_time"]
                    if "export_time" in result:
                        response_data["export_time"] = result["export_time"]
                    
                    return Response(response_data)
                else:
                    return Response({
                        "error": "Failed to generate audio",
                        "message": "No audio content received from TTS service"
                    }, status=500)
            
            # Return the raw Google TTS response directly (backward compatibility)
            return Response(result)
                
        except Exception as e:
            return Response({
                "error": "Internal server error",
                "message": str(e)
            }, status=500)
    
    def _generate_streaming_audio(self, text, language_code, voice_name=None, assist_name=None):
        """Generates streaming audio from text using Google TTS, handling SSML and caching."""
        import base64
        import io
        import time
        from pydub import AudioSegment
        
        start_time = time.time()
        
        # Split text into natural chunks (sentences)
        sentences = self._split_text_into_sentences(text)
        logger.info(f"Lang: {language_code}")
        logger.info(f"Streaming TTS: Split text into {len(sentences)} sentences")
        
        audio_chunks = []
        chunk_times = []
        
        # Process sentences in parallel for better performance
        import concurrent.futures
        
        def process_sentence(sentence_data):
            try:
                sentence, index = sentence_data
                # Clean HTML from sentence before TTS processing
                cleaned_sentence = google_tts_service._clean_html_from_text(sentence)
                chunk_start = time.time()
                # logger.info(f"Processing sentence {index + 1}: {cleaned_sentence[:50]}...")
                result = google_tts_service.synthesize_speech(cleaned_sentence, language_code, voice_name, assist_name)
                chunk_time = (time.time() - chunk_start) * 1000  # Convert to milliseconds
                
                if result and result.get("audioContent"):
                    return {
                        "audio": result["audioContent"],
                        "index": index,
                        "sentence": sentence,
                        "chunk_time": chunk_time
                    }
                return None
            except Exception as e:
                logger.error(f"Error processing sentence {index + 1}: {str(e)}")
                return None
        
        # Process sentences in parallel (max 3 concurrent requests)
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
            sentence_data = [(sentence, i) for i, sentence in enumerate(sentences)]
            futures = [executor.submit(process_sentence, data) for data in sentence_data]
            
            for future in concurrent.futures.as_completed(futures):
                result = future.result()
                if result:
                    audio_chunks.append(result)
                    chunk_times.append(result["chunk_time"])
        
        # Sort chunks by original order
        audio_chunks.sort(key=lambda x: x["index"])
        
        # Combine all audio chunks
        combine_start = time.time()
        combined_audio = None
        for chunk in audio_chunks:
            try:
                # Decode base64 audio
                audio_data = base64.b64decode(chunk["audio"])
                audio_segment = AudioSegment.from_wav(io.BytesIO(audio_data))
                
                if combined_audio is None:
                    combined_audio = audio_segment
                else:
                    combined_audio += audio_segment
            except Exception as e:
                logger.error(f"Error combining audio chunk: {str(e)}")
                continue
        
        combine_time = (time.time() - combine_start) * 1000
        total_time = (time.time() - start_time) * 1000
        
        if combined_audio:
            # Export combined audio to base64
            export_start = time.time()
            buffer = io.BytesIO()
            combined_audio.export(buffer, format="wav")
            combined_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
            export_time = (time.time() - export_start) * 1000
            
            logger.info(f"Successfully combined {len(audio_chunks)} audio chunks")
            logger.info(f"Total processing time: {total_time:.2f}ms")
            logger.info(f"Average chunk time: {sum(chunk_times)/len(chunk_times) if chunk_times else 0:.2f}ms")
            logger.info(f"Combine time: {combine_time:.2f}ms")
            logger.info(f"Export time: {export_time:.2f}ms")
            
            return {
                "audioContent": combined_base64,
                "chunks": len(audio_chunks),
                "processing_time": round(total_time, 2),
                "chunk_times": chunk_times,
                "combine_time": round(combine_time, 2),
                "export_time": round(export_time, 2)
            }
        else:
            # Fallback to single request if chunking fails
            logger.warning("Streaming audio generation failed, falling back to single request")
            fallback_result = google_tts_service.synthesize_speech(text, language_code, voice_name, assist_name)
            fallback_time = (time.time() - start_time) * 1000
            
            if isinstance(fallback_result, dict):
                fallback_result["processing_time"] = round(fallback_time, 2)
                fallback_result["chunks"] = 1
            
            return fallback_result
    
    def _split_text_into_sentences(self, text):
        """Split text into sentences for chunking with improved long sentence handling."""
        import re
        
        # Split on sentence-ending punctuation followed by whitespace
        sentences = re.split(r'[.!?]+\s+', text)
        
        # Clean up and filter empty sentences
        sentences = [s.strip() for s in sentences if s.strip()]
        
        # If no sentence-ending punctuation found or text is too long, apply aggressive splitting
        if len(sentences) <= 1 or len(text) > 500:
            # Apply progressive splitting strategies for the entire text
            return self._split_long_sentence(text)
        
        # Ensure sentences aren't too short or too long
        result = []
        for sentence in sentences:
            if len(sentence) < 10:
                # Too short, merge with previous if possible
                if result:
                    result[-1] += " " + sentence
                else:
                    result.append(sentence)
            elif len(sentence) > 200:
                # Too long, apply progressive splitting strategies
                sub_sentences = self._split_long_sentence(sentence)
                result.extend(sub_sentences)
            else:
                result.append(sentence)
        
        return result
    
    def _split_long_sentence(self, sentence):
        """Aggressively split long sentences that exceed API limits."""
        import re
        
        # First try: split on commas, semicolons, colons
        sub_sentences = re.split(r'[,;:]+\s*', sentence)
        sub_sentences = [s.strip() for s in sub_sentences if s.strip()]
        
        result = []
        for sub_sentence in sub_sentences:
            if len(sub_sentence) <= 150:  # Keep reasonable chunk size
                result.append(sub_sentence)
            else:
                # Second try: split on conjunctions and transitional phrases
                conjunction_split = re.split(r'\s+(and|but|or|however|therefore|moreover|furthermore|nevertheless|consequently)\s+', sub_sentence, flags=re.IGNORECASE)
                if len(conjunction_split) > 1:
                    # Reconstruct pairs of text + conjunction + text
                    for i in range(0, len(conjunction_split), 2):
                        if i + 1 < len(conjunction_split):
                            chunk = conjunction_split[i] + " " + conjunction_split[i + 1]
                        else:
                            chunk = conjunction_split[i]
                        chunk = chunk.strip()
                        if chunk:
                            result.extend(self._ensure_chunk_size(chunk))
                else:
                    # Final resort: split by word count
                    result.extend(self._split_by_word_count(sub_sentence))
        
        return result
    
    def _split_by_word_count(self, text, max_words=20):
        """Split text into chunks with maximum word count."""
        words = text.split()
        chunks = []
        
        for i in range(0, len(words), max_words):
            chunk_words = words[i:i + max_words]
            chunk = ' '.join(chunk_words)
            chunks.append(chunk)
        
        return chunks
    
    def _ensure_chunk_size(self, text, max_chars=150):
        """Ensure text chunks don't exceed character limits."""
        if len(text) <= max_chars:
            return [text]
        
        # If still too long, split by word count
        return self._split_by_word_count(text, max_words=15)


@method_decorator(csrf_exempt, name='dispatch')
class FeedbackView(APIView):
    """
    API endpoint for handling user feedback on chatbot messages
    """
    
    def post(self, request):
        """
        Store user feedback for a chatbot message
        """
        try:
            # Extract data from request
            message_id = request.data.get("message_id", "")
            feedback = request.data.get("feedback", "")
            question_bank_id = request.data.get("question_bank_id", None)
            
            # Validate required fields
            if not message_id:
                return Response({
                    "success": False,
                    "error": "Message ID is required"
                }, status=400)
            
            if feedback not in ['thumbs_up', 'thumbs_down']:
                return Response({
                    "success": False,
                    "error": "Feedback must be 'thumbs_up' or 'thumbs_down'"
                }, status=400)
            
            # Convert feedback to numeric value
            feedback_value = 1 if feedback == 'thumbs_up' else -1
            
            # Update feedback in the vector database
            try:
                # If this is from question bank, update feedback there
                if question_bank_id:
                    is_positive = feedback == 'thumbs_up'
                    question_bank_updated = question_bank.update_feedback(question_bank_id, positive=is_positive)
                    if not question_bank_updated:
                        logger.error(f"Failed to update feedback for question bank ID: {question_bank_id}")
                
                # Retrieve the message from the vector database
                # Assuming vector_db has a method to get a message by its ID
                # and a method to update its payload
                message_payload = vector_db.get_chat_message_log(message_id)
                
                if not message_payload:
                    return Response({
                        "success": False,
                        "error": "Message not found in vector database"
                    }, status=404)
                
                # Update the feedback field in the payload
                message_payload['feedback'] = feedback_value
                
                # Update the message in the vector database
                vector_db.update_chat_message_log(message_id, message_payload)
                
                # CACHE MANAGEMENT: Only remove from cache on negative feedback
                if message_payload.get('message_type') == 'bot' and message_payload.get('user_question'):
                    if feedback_value == -1:  # Negative feedback - remove from cache
                        # Invalidate cache for this question using semantic similarity
                        vector_qa_cache.invalidate_cache(
                            message_payload['user_question'],
                            message_payload.get('assist_name', "Nuno"),
                            message_payload.get('lang', "en")
                        )
                        logger.info(f"Invalidated vector cache due to negative feedback for message {message_id}")
                
                return Response({
                    "success": True,
                    "message": "Feedback recorded successfully",
                    "message_id": message_id,
                    "feedback_value": feedback_value,
                    "question_bank_updated": bool(question_bank_id)
                })
                
            except Exception as e:
                logger.error(f"Error updating feedback in vector database: {e}")
                return Response({
                    "success": False,
                    "error": "Error updating feedback",
                    "message": str(e)
                }, status=500)
            
        except Exception as e:
            return Response({
                "success": False,
                "error": "Internal server error",
                "message": str(e)
            }, status=500)
    
    def get_client_ip(self, request):
        """Get the client's IP address with enhanced proxy detection"""
        # List of headers to check for real client IP (in order of preference)
        ip_headers = [
            'HTTP_CF_CONNECTING_IP',      # Cloudflare
            'HTTP_X_REAL_IP',             # Nginx proxy_pass
            'HTTP_X_FORWARDED_FOR',       # Standard proxy header
            'HTTP_X_FORWARDED',           # Alternative proxy header
            'HTTP_X_CLUSTER_CLIENT_IP',   # Cluster environments
            'HTTP_FORWARDED_FOR',         # RFC 7239
            'HTTP_FORWARDED',             # RFC 7239
            'REMOTE_ADDR'                 # Direct connection
        ]
        
        for header in ip_headers:
            ip = request.META.get(header)
            if ip:
                # Handle comma-separated IPs (take the first one)
                if ',' in ip:
                    ip = ip.split(',')[0].strip()
                
                # Clean up the IP
                ip = ip.strip()
                
                # Skip localhost/private IPs if we have other options
                if ip and not self._is_private_ip(ip):
                    logger.debug(f"Found client IP {ip} from header {header}")
                    return ip
                elif ip and ip != '127.0.0.1':
                    # Store private IP as fallback
                    fallback_ip = ip
        
        # If we only found private/localhost IPs, use the fallback
        if 'fallback_ip' in locals():
            logger.debug(f"Using fallback private IP: {fallback_ip}")
            return fallback_ip
            
        # Final fallback
        logger.warning("Could not determine client IP, using 127.0.0.1")
        return '127.0.0.1'
    
    def _is_private_ip(self, ip):
        """Check if IP is private/localhost"""
        if not ip:
            return True
        
        # Remove any port numbers
        ip = ip.split(':')[0]
        
        try:
            import ipaddress
            ip_obj = ipaddress.ip_address(ip)
            return ip_obj.is_private or ip_obj.is_loopback
        except ValueError:
            # If IP parsing fails, consider it private for safety
            return True


class ElevenLabsTTSView(APIView):
    """
    Text-to-Speech endpoint for converting text to audio using ElevenLabs API.
    This endpoint handles TTS requests securely from the backend.
    """
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.elevenlabs_service = ElevenLabsTTSService()
    
    def post(self, request):
        # Handle cases where request.data might not be properly parsed
        if isinstance(request.data, str):
            try:
                import json
                request_data = json.loads(request.data)
            except json.JSONDecodeError:
                return Response({"error": "Invalid JSON format"}, status=400)
        else:
            request_data = request.data
        
        # Get text and voice_id from request
        text = request_data.get("text", "")
        voice_id = request_data.get("voice_id", "21m00Tcm4TlvDq8ikWAM")  # Default to Rachel
        
        if not text:
            return Response({"error": "No text provided"}, status=400)
        
        # Validate text length (ElevenLabs has limits)
        if len(text) > 5000:
            return Response({"error": "Text too long. Maximum 5000 characters allowed."}, status=400)
        
        try:
            # Call the ElevenLabs TTS service
            result = self.elevenlabs_service.synthesize_speech(text, voice_id)
            
            if result["success"]:
                return Response({
                    "success": True,
                    "audioContent": result["audioContent"],
                    "message": result["message"]
                })
            else:
                return Response({
                    "success": False,
                    "error": result["error"],
                    "message": result["message"]
                }, status=400)
                
        except Exception as e:
            return Response({
                "success": False,
                "error": "Internal server error",
                "message": str(e)
            }, status=500)
    
    def get(self, request):
        """
        Get available voices from ElevenLabs API
        """
        try:
            result = self.elevenlabs_service.get_voices()
            
            if result["success"]:
                return Response({
                    "success": True,
                    "voices": result["voices"],
                    "message": result["message"]
                })
            else:
                return Response({
                    "success": False,
                    "error": result["error"],
                    "message": result["message"]
                }, status=400)
                
        except Exception as e:
            return Response({
                "success": False,
                "error": "Internal server error",
                "message": str(e)
            }, status=500)


class LanguageDetectionView(APIView):
    """
    Language detection endpoint for detecting the language of text.
    This endpoint handles language detection requests securely from the backend.
    """
    
    def post(self, request):
        try:
            # iOS Safari specific: Log request details for debugging
            logger.info(f"Language detection request received")
            logger.info(f"Request method: {request.method}")
            logger.info(f"Request content type: {request.content_type}")
            logger.info(f"Request headers: {dict(request.headers)}")
            logger.info(f"Request origin: {request.META.get('HTTP_ORIGIN', 'No origin')}")
            logger.info(f"Request user agent: {request.META.get('HTTP_USER_AGENT', 'No user agent')}")
            
            # Get text from request
            text = request.data.get("text", "")
            
            if not text:
                logger.warning("Language detection failed: No text provided")
                return Response({
                    "success": False,
                    "error": "Text is required"
                }, status=status.HTTP_400_BAD_REQUEST)
            
            logger.info(f"Text to detect (first 100 chars): '{text[:100]}...'")
            
            # Use the translation service to detect language
            detected_language = translation_service.detect_language(text)
            
            logger.info(f"Language detection successful - Detected: {detected_language}")
            
            return Response({
                "success": True,
                "language": detected_language
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            logger.error(f"Language detection error: {str(e)}")
            logger.error(f"Error traceback: {traceback.format_exc()}")
            return Response({
                "success": False,
                "error": "Language detection failed"
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class TranscriptionView(APIView):
    def post(self, request):
        if 'file' not in request.FILES:
            return Response({"error": "No audio file provided"}, status=status.HTTP_400_BAD_REQUEST)

        audio_file = request.FILES['file']
        transcription_service = TranscriptionService()
        
        # Get service preference from request (default to 'whisper')
        service = request.data.get('service', 'whisper').lower()
        
        try:
            if service == 'google':
                # Use Google Speech-to-Text
                result = transcription_service.transcribe_audio_google(audio_file, include_language=True)
            else:
                # Default to OpenAI Whisper
                result = transcription_service.transcribe_audio(audio_file, include_language=True)
            
            # Return both transcription and detected language
            return Response({
                "transcribed_text": result['text'],
                "detected_language": result['language'],
                "service_used": service
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            logger.error(f"Transcription failed with {service} service: {str(e)}")
            return Response({
                "error": f"Transcription failed with {service} service",
                "message": str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class GeolocationView(APIView):
    """API endpoint for getting country information from coordinates using Google Maps API"""
    
    def get_client_ip(self, request):
        """Get client IP address from request"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
    
    def get_location_from_ip(self, ip_address):
        """Get location information from IP address using reliable free services"""
        try:
            # Removed localhost IP short-circuit to allow geolocation attempts
            
            # Try ip-api.com first (free, no API key required, 45 requests per minute)
            url = f"http://ip-api.com/json/{ip_address}"
            response = requests.get(url, timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                if data.get('status') == 'success':
                    country_code = data.get('countryCode', 'IN')
                    country = data.get('country', 'India')
                    
                    # Log the detected location for debugging
                    logger.info(f"IP geolocation successful: {country} ({country_code}) for IP {ip_address}")
                    
                    return {
                        "success": True,
                        "ip_address": ip_address,
                        "country_code": country_code,
                        "country": country,
                        "region": data.get('regionName', ''),
                        "city": data.get('city', ''),
                        "method": "ip_geolocation"
                    }
            
            # If ip-api.com fails, try ipinfo.io (free tier, 50k requests per month)
            fallback_url = f"https://ipinfo.io/{ip_address}/json"
            fallback_response = requests.get(fallback_url, timeout=5)
            
            if fallback_response.status_code == 200:
                data = fallback_response.json()
                if 'country' in data:
                    country_code = data.get('country', 'IN')
                    country = data.get('country', 'India')
                    
                    logger.info(f"Fallback IP geolocation successful: {country} ({country_code}) for IP {ip_address}")
                    
                    return {
                        "success": True,
                        "country_code": country_code,
                        "country": country,
                        "region": data.get('region', ''),
                        "city": data.get('city', ''),
                        "method": "ip_geolocation_fallback"
                    }
            
            logger.warning(f"All IP geolocation services failed for IP {ip_address}")
            return None
        except Exception as e:
            logger.error(f"IP geolocation error: {str(e)} for IP {ip_address}")
            return None
    
    def post(self, request):
        try:
            # Check if we have coordinates from browser geolocation
            latitude = request.data.get('latitude')
            longitude = request.data.get('longitude')
            
            # If no coordinates provided, try IP-based geolocation
            if not latitude or not longitude:
                client_ip = self.get_client_ip(request)
                logger.info(f"No coordinates provided, using IP geolocation for IP: {client_ip}")
                
                # Get location from IP
                ip_location = self.get_location_from_ip(client_ip)
                if ip_location:
                    return Response(ip_location, status=status.HTTP_200_OK)
                else:
                    # Fallback to default country if IP geolocation fails
                    logger.info("IP geolocation failed, using default fallback")
                    return Response({
                        "success": True,
                        "country_code": "IN",
                        "country": "India",
                        "method": "default_fallback",
                        "message": "Using default location (India) due to geolocation failure"
                    }, status=status.HTTP_200_OK)
            
            # If we have coordinates, use Google Maps API
            # Get Google Maps API key from environment
            api_key = os.getenv('GOOGLE_MAPS_API_KEY')
            if not api_key:
                return Response({
                    "success": False,
                    "error": "Google Maps API key not configured"
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
            # Make request to Google Maps Geocoding API
            url = "https://maps.googleapis.com/maps/api/geocode/json"
            params = {
                'latlng': f"{latitude},{longitude}",
                'key': api_key
            }
            
            response = requests.get(url, params=params)
            
            if response.status_code != 200:
                return Response({
                    "success": False,
                    "error": "Failed to fetch location data"
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
            data = response.json()
            
            if data.get('status') != 'OK' or not data.get('results'):
                return Response({
                    "success": False,
                    "error": "No location data found for these coordinates"
                }, status=status.HTTP_404_NOT_FOUND)
            
            # Extract country information from the response
            result = data['results'][0]
            country = None
            country_code = None
            
            for component in result.get('address_components', []):
                if 'country' in component.get('types', []):
                    country = component.get('long_name')
                    country_code = component.get('short_name')
                    break
            
            if not country:
                return Response({
                    "success": False,
                    "error": "Could not determine country from coordinates"
                }, status=status.HTTP_404_NOT_FOUND)
            
            return Response({
                "success": True,
                "country": country,
                "country_code": country_code,
                "formatted_address": result.get('formatted_address', ''),
                "method": "browser_geolocation"
            }, status=status.HTTP_200_OK)
            
        except requests.RequestException as e:
            logger.error(f"Geolocation API request error: {str(e)}")
            return Response({
                "success": False,
                "error": "Failed to connect to geolocation service"
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
        except Exception as e:
            logger.error(f"Geolocation error: {str(e)}")
            return Response({
                "success": False,
                "error": "Geolocation service failed"
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class QuestionBankStatusView(APIView):
    """Health/status endpoint for Qdrant and question_bank collection."""

    def get(self, request):
        try:
            # Check collections existence
            collections = question_bank.client.get_collections()
            names = []
            try:
                # Newer client returns object with 'collections'
                names = [c.name for c in getattr(collections, 'collections', [])]
            except Exception:
                # Fallback if a dict-like
                names = [c.get('name') for c in collections.get('collections', [])] if isinstance(collections, dict) else []

            exists = question_bank.collection_name in names

            # Try to count points in the collection
            count = None
            try:
                count_res = question_bank.client.count(collection_name=question_bank.collection_name, exact=True)
                count = getattr(count_res, 'count', None) or getattr(count_res, 'points_count', None)
            except Exception:
                # Fallback: attempt a small scroll to confirm entries exist
                count = None

            # Sample a few entries (questions)
            samples = []
            try:
                scroll_res = question_bank.client.scroll(
                    collection_name=question_bank.collection_name,
                    limit=3,
                    with_payload=True
                )
                points = getattr(scroll_res, 'points', None)
                if points is None and isinstance(scroll_res, (list, tuple)):
                    points = scroll_res[0]
                for p in (points or []):
                    payload = getattr(p, 'payload', {}) or {}
                    samples.append({
                        'id': str(getattr(p, 'id', '')),
                        'question': payload.get('question', ''),
                        'category': payload.get('category', ''),
                        'tags': payload.get('tags', [])
                    })
            except Exception:
                pass

            return Response({
                'qdrant_host': question_bank.qdrant_host,
                'collection': question_bank.collection_name,
                'collection_exists': exists,
                'count': count,
                'samples': samples
            }, status=status.HTTP_200_OK)

        except Exception as e:
            logger.error(f"QuestionBank status error: {e}")
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class QuestionBankSeedView(APIView):
    """Dev-only endpoint to seed Q/A pairs into the question bank."""

    def post(self, request):
        # Guard: enable only in DEBUG by default
        try:
            from django.conf import settings
            if not getattr(settings, 'DEBUG', True):
                return Response({'error': 'Seeding disabled in non-DEBUG environments'}, status=status.HTTP_403_FORBIDDEN)
        except Exception:
            # If settings import fails, allow in dev context
            pass

        entries = request.data.get('entries', [])
        if not isinstance(entries, list):
            return Response({'error': 'entries must be a list'}, status=status.HTTP_400_BAD_REQUEST)

        inserted_ids = []
        errors = []
        for ent in entries:
            try:
                q = (ent.get('question') or '').strip()
                a = (ent.get('answer') or '').strip()
                category = ent.get('category') or ''
                tags = ent.get('tags') or []
                if not q or not a:
                    raise ValueError('missing question or answer')
                pid = question_bank.add_question(q, a, category, tags)
                inserted_ids.append(pid)
            except Exception as ex:
                errors.append({'entry': ent, 'error': str(ex)})

        return Response({
            'inserted_count': len(inserted_ids),
            'inserted_ids': inserted_ids,
            'errors': errors
        }, status=status.HTTP_200_OK)
