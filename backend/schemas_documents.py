"""
Pydantic Schemas for Document Upload & Documents
"""

from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from enum import Enum as PyEnum

# Reuse DocumentType and VerificationStatus from database
# Or define here as strings

class DocumentType(str, PyEnum):
    CNI_RECTO = "cni_recto"
    CNI_VERSO = "cni_verso"
    SELFIE = "selfie"
    PROOF_OF_INCOME = "proof_of_income"
    OTHER = "other"

class VerificationStatus(str, PyEnum):
    PENDING = "pending"
    VERIFIED = "verified"
    REJECTED = "rejected"

# ==========================================
# UPLOAD SCHEMAS
# ==========================================

class PersonalInfo(BaseModel):
    nom: str
    prenom: str
    date_naissance: str
    cni_number: str
    telephone: str
    email: Optional[str] = None
    adresse: str
    profession: str
    revenu: float

class DocumentUploadResponse(BaseModel):
    success: bool
    message: str
    document_id: Optional[int] = None
    url: Optional[str] = None
    error: Optional[str] = None

class BatchUploadResponse(BaseModel):
    success: bool
    message: str
    customer_id: Optional[int] = None
    documents: List[DocumentUploadResponse] = []
    verification_token: Optional[str] = None

class DocumentResponse(BaseModel):
    id: int
    document_type: str
    filename: str
    cloudinary_url: Optional[str]
    file_size: int
    verification_status: str
    uploaded_at: datetime
    verification_notes: Optional[str] = None

    class Config:
        from_attributes = True

class CustomerProfileResponse(BaseModel):
    id: int
    nom: str
    prenom: str
    date_naissance: datetime
    cni_number: str
    telephone: str
    email: Optional[str]
    adresse: str
    profession: str
    revenu: float
    documents: List[DocumentResponse] = []

    class Config:
        from_attributes = True

# Verification Actions
class DocumentVerifyRequest(BaseModel):
    document_id: int
    action: str  # "verify" or "reject"
    notes: Optional[str] = None
