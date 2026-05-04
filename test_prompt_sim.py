#!/usr/bin/env python3
"""Simulate exact prompt sent to mock AI"""

import sys
sys.path.insert(0, '/home/joker/Bureau/hackathon')

from backend.main import query_huggingface

# Simuler le prompt exact pour "Je veux un crédit" avec contexte
prompt1 = "Assistant FINAI. Contexte: \nClient: Bonjour\nRéponse:"

print("Prompt 1 (first message):")
print(prompt1)
print("Response:", query_huggingface(prompt1)[:100])
print()

# Second message: contexte contient la réponse à "Bonjour"
prompt2 = "Assistant FINAI. Contexte: - Bonjour ! ...\nClient: Je veux un crédit\nRéponse:"
print("Prompt 2 (credit intent):")
print(prompt2)
print("Response:", query_huggingface(prompt2)[:100])
print()

# Third message: contexte contient la réponse précédente, client message détaillé
prompt3 = "Assistant FINAI. Contexte: - Je veux un crédit...\nClient: Je suis commerçant, 400000 FCFA pour acheter du stock\nRéponse:"
print("Prompt 3 (detailed):")
print(prompt3)
print("Response:", query_huggingface(prompt3)[:100])