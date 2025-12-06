#!/usr/bin/env python
import os, sys
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ivybears.settings')
import django
django.setup()

from qdrant_client import QdrantClient
client = QdrantClient(host='13.211.110.17', port=6333)

rec = client.retrieve(
    collection_name='question_bank',
    ids=['1643a9a3-ad11-42bb-bee7-c1bd5fd6a871'],
    with_payload=True,
    with_vectors=False
)[0]

print('---QUESTION---')
print(rec.payload['question'])
print('---ANSWER---')
print(rec.payload['answer'])