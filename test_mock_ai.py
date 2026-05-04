#!/usr/bin/env python3
"""Test the mock AI function directly"""

import sys
sys.path.insert(0, '/home/joker/Bureau/hackathon')

from backend.main import query_huggingface, generate_ai_response_v2

print("=== Test mock AI ===\n")

tests = [
    ("Bonjour", "Greeting"),
    ("Je veux un crédit", "Credit intent"),
    ("Je suis commerçant, 400 000 FCFA pour acheter du stock", "Detailed credit"),
    ("Je cherche une assurance", "Insurance intent"),
]

for msg, desc in tests:
    print(f"Test: {desc}")
    print(f"Message: {msg}")
    response = query_huggingface(msg)
    print(f"Response: {response[:120] if response else 'None'}\n")
    print("-" * 60)