#!/usr/bin/env python3
"""Test script for HuggingFace API integration"""

import requests
import json
import os

# Configuration
HF_API_TOKEN = "REDACTED"
HF_MODEL = "gpt2"  # Changé en gpt2 pour test
HF_API_URL = f"https://api-inference.huggingface.co/models/{HF_MODEL}"

HEADERS = {
    "Authorization": f"Bearer {HF_API_TOKEN}",
    "Content-Type": "application/json"
}

def test_huggingface(prompt: str):
    """Test HuggingFace API with a simple prompt"""
    print(f"Testing: {prompt[:60]}...")
    
    # Format simple pour GPT2
    formatted_prompt = f"Réponds en tant qu'assistant FINAI : {prompt}"
    
    payload = {
        "inputs": formatted_prompt,
        "parameters": {
            "max_new_tokens": 100,
            "temperature": 0.7,
            "top_p": 0.9,
            "do_sample": True,
            "return_full_text": False
        }
    }
    
    try:
        response = requests.post(
            HF_API_URL,
            headers=HEADERS,
            json=payload,
            timeout=30
        )
        
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            if result and isinstance(result, list):
                generated = result[0].get("generated_text", "").strip()
                print(f"✅ Response: {generated[:150]}\n")
                return generated
            else:
                print(f"❌ Unexpected format: {result}\n")
        else:
            print(f"❌ Error {response.status_code}: {response.text[:200]}\n")
            
    except Exception as e:
        print(f"❌ Exception: {e}\n")
    
    return None

if __name__ == "__main__":
    print("=" * 60)
    print("HuggingFace API Test - Using gpt2")
    print("=" * 60)
    print()
    
    tests = [
        "Bonjour, je cherche un crédit",
        "Je veux un prêt de 100 000 FCFA",
        "Comment obtenir un microcrédit ?"
    ]
    
    for test in tests:
        test_huggingface(test)
        print("-" * 60)