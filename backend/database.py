from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean, Text, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from sqlalchemy import Enum as SQLEnum
from datetime import datetime
import enum

SQLALCHEMY_DATABASE_URL = "sqlite:///./finai.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class Customer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    phone_number = Column(String, unique=True, index=True)
    name = Column(String, nullable=True)
    date_of_birth = Column(DateTime, nullable=True)
    cni_number = Column(String, nullable=True)
    address = Column(Text, nullable=True)
    profession = Column(String, nullable=True)
    monthly_income = Column(Float, nullable=True)
    email = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    conversations = relationship("Conversation", back_populates="customer")
    lead = relationship("Lead", back_populates="customer", uselist=False)
    documents = relationship("CustomerDocument", back_populates="customer", cascade="all, delete-orphan")

class Conversation(Base):
    __tablename__ = "conversations"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"))
    message = Column(Text)
    is_from_customer = Column(Boolean, default=True)
    intent = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    customer = relationship("Customer", back_populates="conversations")

class Lead(Base):
    __tablename__ = "leads"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"))
    score = Column(Float, default=0.0)
    intent = Column(String)  # credit, insurance, savings, etc.
    amount = Column(Float, nullable=True)
    risk_level = Column(String, default="medium")
    status = Column(String, default="new")  # new, contacted, converted, lost
    recommended_product = Column(String, nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)
    customer = relationship("Customer", back_populates="lead")

class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    category = Column(String)  # credit, insurance, savings
    description = Column(Text)
    min_amount = Column(Float)
    max_amount = Column(Float)
    interest_rate = Column(Float)
    requirements = Column(Text)

# ==========================================
# DOCUMENT MODELS (added)
# ==========================================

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

class CustomerDocument(Base):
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
    verified_by = Column(Integer, nullable=True)

    # Relationship
    customer = relationship("Customer", back_populates="documents")

class DocumentVerificationLog(Base):
    __tablename__ = "document_verification_logs"

    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("customer_documents.id"))
    action = Column(String)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    created_by = Column(Integer)

# Add relationship to Customer
Customer.documents = relationship("CustomerDocument", back_populates="customer", cascade="all, delete-orphan")

Base.metadata.create_all(bind=engine)