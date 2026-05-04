#!/usr/bin/env python3
"""Test document upload endpoint"""

import requests
import json
import os

BASE_URL = "http://localhost:8000"
# Créer un fichier test image (1x1 pixel PNG)
test_image = b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc\xf8\xcf\xc0\x00\x00\x00\x02\x00\x01\xe2!\xbc\x87\x00\x00\x00\x00IEND\xaeB`\x82'

def test_upload_cni():
    """Test CNI upload endpoint"""
    print("=== Test Upload CNI ===")

    customer_id = 123  # Demo
    files = {
        'cni_recto': ('recto.png', test_image, 'image/png'),
        'cni_verso': ('verso.png', test_image, 'image/png')
    }
    data = {'customer_id': customer_id}

    try:
        response = requests.post(
            f"{BASE_URL}/api/upload/cni",
            files=files,
            data=data
        )
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_cloudinary_config():
    """Test Cloudinary configuration directly"""
    print("\n=== Test Cloudinary Config ===")
    try:
        from backend import cloudinary_config
        result = cloudinary_config.test_connection()
        print(result)
        return result.get('success', False)
    except Exception as e:
        print(f"Error: {e}")
        return False

if __name__ == "__main__":
    print("Testing Document Upload Module\n")

    # Test Cloudinary connection
    REDACTED = test_cloudinary_config()

    if REDACTED:
        # Test upload
        test_upload_cni()
    else:
        print("❌ Cloudinary not configured correctly. Check API keys.")
