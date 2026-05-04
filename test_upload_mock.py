#!/usr/bin/env python3
"""
Simple test script for document upload endpoint
Sends a simple personal_info JSON + mock files
"""

import requests
import json
import os

BASE = "http://localhost:8000"

# Create a tiny PNG image (1x1)
import struct
import zlib

def create_png():
    """Create minimal valid PNG (1x1 transparent)"""
    png_header = b'\x89PNG\r\n\x1a\n'
    ihdr_data = struct.pack('>IIBBBBB', 1, 1, 8, 6, 0, 0, 0)  # width, height, bitdepth, color type, etc.
    ihdr_crc = zlib.crc32(b'IHDR' + ihdr_data)
    ihdr = struct.pack('>I', 13) + b'IHDR' + ihdr_data + struct.pack('>I', ihdr_crc & 0xffffffff)
    idat_data = zlib.compress(b'\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00')
    idat_crc = zlib.crc32(b'IDAT' + idat_data)
    idat = struct.pack('>I', len(idat_data)) + b'IDAT' + idat_data + struct.pack('>I', idat_crc & 0xffffffff)
    iend_crc = zlib.crc32(b'IEND')
    iend = struct.pack('>I', 0) + b'IEND' + struct.pack('>I', iend_crc & 0xffffffff)
    return png_header + ihdr + idat + iend

png_bytes = create_png()

# Save to file for multipart
with open('/tmp/test_cni.png', 'wb') as f:
    f.write(png_bytes)

print("Test PNG created:", len(png_bytes), "bytes")

# Test personal info JSON
personal_info = {
    "nom": "DOUNIA",
    "prenom": "Jean",
    "date_naissance": "1985-03-15",
    "cni_number": "1234567890123",
    "telephone": "0712345678",
    "email": "jean.dounia@example.com",
    "adresse": "123 Rue de la République, Dakar",
    "profession": "commerçant",
    "revenu": 300000
}

print("\nSending registration with documents...")

files = {
    'personal_info': (None, json.dumps(personal_info), 'application/json'),
    'cni_recto': ('recto.png', open('/tmp/test_cni.png', 'rb'), 'image/png'),
    'cni_verso': ('verso.png', open('/tmp/test_cni.png', 'rb'), 'image/png'),
    'selfie': ('selfie.png', open('/tmp/test_cni.png', 'rb'), 'image/png'),
    'income_proof': ('income.pdf', b'%PDF-1.4 fake pdf content', 'application/pdf')
}

try:
    response = requests.post(
        f"{BASE}/api/upload/documents",
        files=files,
        timeout=30
    )
    print(f"\nStatus Code: {response.status_code}")
    print("Response:")
    print(json.dumps(response.json(), indent=2))
except Exception as e:
    print(f"Error: {e}")

# Cleanup
os.remove('/tmp/test_cni.png')