"""
OCR Module for CNI (Carte Nationale d'Identité) Text Extraction
Uses Tesseract or external API for text recognition
"""

import re
from typing import Dict, Optional, Tuple
from PIL import Image
import io

# Try to import pytesseract, fallback if not installed
try:
    import pytesseract
    TESSERACT_AVAILABLE = True
except ImportError:
    TESSERACT_AVAILABLE = False

class CNIReader:
    """Extract information from CNI images"""

    def __init__(self):
        self.patterns = {
            # French CNI patterns
            'french_cni': {
                'number': r'(?:[A-Z]{2}[0-9]{2}[A-Z]{2}[0-9]{6}|[A-Z][0-9]{9})',  # Format: 12AB34CD567890 ou A123456789
                'last_name': r'Nom\s*[:\-]?\s*([A-Z\s\-]+)',
                'first_name': r'Prénom\s*[:\-]?\s*([A-Z\s\-]+)',
                'birth_date': r'Né\(e\) le\s*[:\-]?\s*(\d{2}/\d{2}/\d{4})',
                'birth_place': r'Lieu de naissance\s*[:\-]?\s*([A-Z\s\-]+)',
                'expiry_date': r'Valable jusqu au\s*[:\-]?\s*(\d{2}/\d{2}/\d{4})',
            },
            # Generic patterns (fallback)
            'generic': {
                'number': r'(?:[A-Z]{2}[0-9]{6,}|[0-9]{9,})',  # Any alphanumeric ID
                'last_name': r'(?:Nom|NOM|Name)\s*[:\-]?\s*([A-Z\s\-]+)',
                'first_name': r'(?:Prénom|PRÉNOM|First)\s*[:\-]?\s*([A-Z\s\-]+)',
                'birth_date': r'(?:Né|Birthday|Date)\s*[:\-]?\s*(\d{1,2}[-/]\d{1,2}[-/]\d{4})',
            }
        }

    def extract_text_from_image(self, image_data: bytes) -> str:
        """Extract raw text from image using OCR"""
        if not TESSERACT_AVAILABLE:
            return "OCR_NOT_AVAILABLE"

        try:
            image = Image.open(io.BytesIO(image_data))
            # Preprocess image for better OCR
            image = image.convert('L')  # Grayscale
            text = pytesseract.image_to_string(image, lang='fra+eng')  # French + English
            return text
        except Exception as e:
            return f"OCR_ERROR: {str(e)}"

    def parse_cni_data(self, text: str) -> Dict[str, Optional[str]]:
        """Parse CNI data from extracted text"""
        result = {
            'id_number': None,
            'last_name': None,
            'first_name': None,
            'birth_date': None,
            'birth_place': None,
            'expiry_date': None,
            'raw_text': text[:500]  # Store first 500 chars for debugging
        }

        # Try French CNI patterns first
        for key, pattern in self.patterns['french_cni'].items():
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                result[key] = match.group(1).strip()

        # If still empty, try generic patterns
        if not any([result['id_number'], result['last_name'], result['first_name']]):
            for key, pattern in self.patterns['generic'].items():
                if key not in result or not result[key]:
                    match = re.search(pattern, text, re.IGNORECASE)
                    if match:
                        result[key] = match.group(1).strip()

        return result

    def verify_cni_quality(self, image_data: bytes) -> Dict[str, Any]:
        """
        Basic quality check for CNI image
        Returns: is_valid, message, extracted_text
        """
        try:
            # Check file size (should be reasonable)
            if len(image_data) < 1000:  # Too small
                return {"valid": False, "message": "Image trop petite", "text": ""}

            # Extract text
            text = self.extract_text_from_image(image_data)

            if text == "OCR_NOT_AVAILABLE":
                return {"valid": False, "message": "OCR non disponible", "text": ""}

            if "OCR_ERROR" in text:
                return {"valid": False, "message": "Erreur lecture image", "text": ""}

            # Check if we found some expected CNI keywords
            keywords = ['CARTE', 'CNI', 'CARTE NATIONALE', 'IDENTITÉ', 'PASSEPORT']
            found_keywords = any(kw.lower() in text.lower() for kw in keywords)

            if not found_keywords and len(text.strip()) < 20:
                return {
                    "valid": False,
                    "message": "Aucun texte détecté. Assurez-vous que la CNI est bien visible.",
                    "text": text
                }

            return {
                "valid": True,
                "message": "CNI lue avec succès",
                "text": text
            }

        except Exception as e:
            return {"valid": False, "message": str(e), "text": ""}

    def extract_loan_info(self, text: str) -> Dict[str, Optional[str]]:
        """Try to extract loan-related info from document text"""
        info = {}

        # Extract amounts
        amount_match = re.search(r'(\d{1,3}(?:[ ,]\d{3})+)\s*(?:FCFA|Francs?|XAF)', text, re.IGNORECASE)
        if amount_match:
            info['amount_mentioned'] = amount_match.group(0)

        # Extract dates
        date_match = re.search(r'\d{1,2}/\d{1,2}/\d{4}', text)
        if date_match:
            info['date_mentioned'] = date_match.group(0)

        return info

# Simple mock version (no Tesseract dependency)
class SimpleCNIReader:
    """Mock CNI reader for demo - returns structured data based on image name"""

    def extract_text_from_image(self, image_data: bytes, filename: str = "") -> str:
        """Return mock extracted text"""
        return f"""
        CARTE NATIONALE D'IDENTITÉ
        Nom: DOUNIA
        Prénom: Jean
        Sexe: M
        Date de naissance: 15/03/1985
        Lieu de naissance: PARIS
        Date de délivrance: 20/01/2020
        Date d'expiration: 20/01/2030
        Numéro: 1234567890123
        """

    def parse_cni_data(self, text: str) -> Dict[str, Optional[str]]:
        """Parse mock data"""
        return {
            'id_number': '1234567890123',
            'last_name': 'DOUNIA',
            'first_name': 'Jean',
            'birth_date': '15/03/1985',
            'birth_place': 'PARIS',
            'expiry_date': '20/01/2030',
            'raw_text': text[:500]
        }

    def verify_cni_quality(self, image_data: bytes, filename: str = "") -> Dict[str, Any]:
        """Mock verification - always passes"""
        return {
            "valid": True,
            "message": "CNI valide (simulation)",
            "text": self.extract_text_from_image(image_data, filename)
        }