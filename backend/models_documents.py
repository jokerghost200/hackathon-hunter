"""
Database Models - Extended
Add to existing database.py after Product model
"""

import enum
from sqlalchemy import Enum as SQLEnum

# Document Type Enum
class DocumentType(enum.Enum):
    CNI_RECTO = "cni_recto"
    CNI_VERSO = "cni_verso"
    SELFIE = "selfie"
    PROOF_OF_INCOME = "proof_of_income"
    OTHER = "other"

# Verification Status Enum
class VerificationStatus(enum.Enum):
    PENDING = "pending"
    VERIFIED = "verified"
    REJECTED = "rejected"

# CustomerDocument Model
class CustomerDocument:
    __tablename__ = "customer_documents"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"))
    document_type = Column(SQLEnum(DocumentType))
    filename = Column(String)
    cloudinary_public_id = Column(String)
    cloudinary_url = Column(String)
    file_size = Column(Integer)
    mime_type = Column(String)
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    verification_status = Column(SQLEnum(VerificationStatus), default=VerificationStatus.PENDING)
    verification_notes = Column(Text, nullable=True)
    verified_at = Column(DateTime, nullable=True)
    verified_by = Column(Integer, nullable=True)  # Admin user ID

    # Relationship
    customer = relationship("Customer", back_populates="documents")

# Add relationship to Customer model (append to database.py)
# After Customer model definition, add:
# Customer.documents = relationship("CustomerDocument", back_populates="customer", cascade="all, delete-orphan")

# DocumentVerificationLog Model
class DocumentVerificationLog:
    __tablename__ = "document_verification_logs"

    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("customer_documents.id"))
    action = Column(String)  # "upload", "verify", "reject"
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    created_by = Column(Integer)  # User ID who performed action
