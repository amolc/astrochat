#!/usr/bin/env python
import os, sys
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ivybears.settings')
import django
django.setup()

from qdrant_client import QdrantClient
client = QdrantClient(host='13.211.110.17', port=6333)

new_answer = """IvySweets currently offers <strong>six delicious flavours</strong> in their classic gummy range: strawberry, orange, lemon, apple, blackberry and raspberry! 🍓🍊🍋🍏🫐❤️
All flavours are 100 % vegan, sugar-free and made with natural colours and flavours – perfect for guilt-free snacking.
Discover the full colourful lineup at <a href="https://www.ivybears.de/">ivybears.de</a> and pick your favourite!"""

client.set_payload(
    collection_name='question_bank',
    payload={
        'answer': new_answer
    },
    points=['cc0f16cc-1097-4496-a5ff-8ce07dd4792e']
)
print('QB answer updated ✅')