#!/usr/bin/env python3
"""Test generate_ai_response_v2 directly"""

import sys
sys.path.insert(0, '/home/joker/Bureau/hackathon')

from backend.main import generate_ai_response_v2

print("=== Test generate_ai_response_v2 ===\n")

# Simulate prompts as built by the function
test_cases = [
    ("Bonjour", []),
    ("Je veux un crédit", []),
    ("Je suis commerçant, 400 000 FCFA pour acheter du stock", []),
]

for msg, history in test_cases:
    print(f"Customer: {msg}")
    print(f"History: {history}")
    response = generate_ai_response_v2(msg, history, None)
    print(f"AI: {response[:100]}\n")
    print("-" * 60)