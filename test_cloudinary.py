#!/usr/bin/env python3
"""Test Cloudinary connection and upload"""

import sys
sys.path.insert(0, '/home/joker/Bureau/hackathon')

from backend import cloudinary_config

# Test connection
result = cloudinary_config.test_connection()
print("Cloudinary test:", result)

# If OK, try a test upload (small image placeholder)
if result['success']:
    print("✅ Cloudinary configured correctly")
    print("Cloud name:", cloudinary_config.CLOUDINARY_CLOUD_NAME)
    print("API key:", cloudinary_config.CLOUDINARY_API_KEY[:10] + "...")
else:
    print("❌ Cloudinary connection failed:", result.get('error'))
