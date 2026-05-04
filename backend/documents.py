"""
Document Upload & Management Module for FINAI
Handles CNI, proof of income, and other document uploads with Cloudinary integration
"""

import os
from datetime import datetime
from typing import Optional, List
from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, ForeignKey, Enum
from sqlalchemy.orm import relationship
import enum

from . import database

class DocumentType(enum.Enum):
    CNI_RECTO = "cni_recto"
    CNI_VERSO = "cni_verso"
    SELFIE = "selfie"
    PROOF_OF_INCOME = "proof_of_income"
    OTHER = "other"

class VerificationStatus(enum.Enum):
    PENDING = "pending"
    VERIFIED = "verified"
    REJECTED = "rejected"

class CustomerDocument(database.Base):
    __tablename__ = "customer_documents"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"))
    document_type = Column(Enum(DocumentType))
    filename = Column(String)  # Original filename
    cloudinary_public_id = Column(String)  # Cloudinary public ID
    cloudinary_url = Column(String)  # Cloudinary URL
    file_size = Column(Integer)  # File size in bytes
    mime_type = Column(String)
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    verification_status = Column(Enum(VerificationStatus), default=VerificationStatus.PENDING)
    verification_notes = Column(Text, nullable=True)
    verified_at = Column(DateTime, nullable=True)
    verified_by = Column(Integer, nullable=True)  # Admin user ID

    # Relationships
    customer = relationship("Customer", back_populates="documents")

class DocumentVerificationLog(database.Base):
    __tablename__ = "document_verification_logs"

    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("customer_documents.id"))
    action = Column(String)  # "upload", "verify", "reject"
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    created_by = Column(Integer)  # User ID who performed action

# Add relationship to Customer model
from . import database as db
if not hasattr(db.Customer, 'documents'):
    db.Customer.documents = relationship("CustomerDocument", back_populates="customer", cascade="all, delete-orphan")
