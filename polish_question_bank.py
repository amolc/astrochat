#!/usr/bin/env python3
"""
Batch-polish every question-bank entry with the Nuno policy prompt
and write the improved answer back to Qdrant.
"""

import os
import sys
import json
import time
from typing import Dict, List
from uuid import UUID

# Add project root to path so imports work
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from chatbot.ada_services import get_nuno_prompt, llm
from qdrant_client import QdrantClient
from qdrant_client.http import models
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough

# Configure Qdrant client (same as your existing setup)
QDRANT_HOST = os.getenv("QDRANT_HOST", "13.211.110.17")
QDRANT_PORT = int(os.getenv("QDRANT_PORT", "6333"))
COLLECTION_NAME = "question_bank"

client = QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT)

# Policy-polish chain (same as in views.py)
def create_polish_chain():
    prompt = get_nuno_prompt()
    chain = (
        {"context": RunnablePassthrough(), "question": RunnablePassthrough()}
        | prompt
        | llm
    )
    return chain

def validate_answer(answer: str) -> bool:
    """
    Quick sanity check that the polished answer is positive and policy-aligned.
    Returns True if the answer looks good.
    """
    if not answer or len(answer.strip()) < 20:
        return False
    
    # Reject answers that still contain hesitant phrases
    hesitant_phrases = [
        "i don't have real-time access",
        "i don't have access to real-time",
        "while i don't have",
        "i cannot provide",
        "i don't have the exact",
        "i don't have current",
    ]
    
    answer_lower = answer.lower()
    for phrase in hesitant_phrases:
        if phrase in answer_lower:
            print(f"⚠️  Rejecting answer containing hesitant phrase: '{phrase}'")
            return False
    
    # Must contain positive/confident language
    positive_indicators = ["delicious", "nutritious", "popular", "loved", "best", "great", "amazing", "healthy"]
    has_positive = any(word in answer_lower for word in positive_indicators)
    if not has_positive:
        print("⚠️  Answer lacks positive/product-confidence language")
        return False
    
    return True

def scroll_all_points() -> List[Dict]:
    """Iterate over every point in the collection."""
    offset = None
    points = []
    
    while True:
        response = client.scroll(
            collection_name=COLLECTION_NAME,
            limit=100,
            offset=offset,
            with_payload=True,
            with_vectors=False,
        )
        
        points.extend(response[0])
        offset = response[1]
        
        if offset is None:
            break
    
    return points

def polish_record(record_id: str, question: str, old_answer: str, chain) -> str:
    """Run one record through the policy-polish prompt."""
    try:
        response = chain.invoke({"context": old_answer, "question": question})
        return response.content.strip()
    except Exception as e:
        print(f"❌ LLM call failed for {record_id}: {e}")
        return old_answer  # fallback

def main():
    print("🚀 Starting batch polish of question-bank entries...")
    
    # Create polish chain
    chain = create_polish_chain()
    
    # Fetch all QB points
    print("📥 Fetching all question-bank records...")
    points = scroll_all_points()
    total = len(points)
    print(f"📊 Found {total} records to process")
    
    updated = 0
    skipped = 0
    failed = 0
    
    for idx, point in enumerate(points, 1):
        record_id = str(point.id)
        payload = point.payload or {}
        
        question = payload.get("question", "").strip()
        old_answer = payload.get("answer", "").strip()
        
        if not question or not old_answer:
            print(f"⚠️  Skipping {record_id}: missing question/answer")
            skipped += 1
            continue
        
        print(f"[{idx:4d}/{total}] Processing {record_id}")
        
        # Generate polished answer
        new_answer = polish_record(record_id, question, old_answer, chain)
        
        # Validate the new answer
        if not validate_answer(new_answer):
            print(f"❌ Validation failed for {record_id}, keeping original")
            failed += 1
            continue
        
        # Update Qdrant with polished answer
        try:
            client.set_payload(
                collection_name=COLLECTION_NAME,
                payload={"answer": new_answer},
                points=[record_id]
            )
            print(f"✅ Updated {record_id}")
            updated += 1
        except Exception as e:
            print(f"❌ Qdrant update failed for {record_id}: {e}")
            failed += 1
        
        # Small delay to avoid rate-limiting
        time.sleep(0.2)
    
    print(f"\n🎉 Finished!")
    print(f"   Updated: {updated}")
    print(f"   Skipped: {skipped}")
    print(f"   Failed:  {failed}")

if __name__ == "__main__":
    main()