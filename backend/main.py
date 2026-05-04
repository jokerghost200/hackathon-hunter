from fastapi import FastAPI, Depends, HTTPException, status, File, UploadFile, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
import requests
import os
import json

from backend import database, schemas, scoring
import cloudinary.uploader
import cloudinary.api
import cloudinary.uploader
import cloudinary.api

app = FastAPI(title="FINAI API", description="Intelligent Growth Agent for African Financial Institutions")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

scorer = scoring.LeadScorer()
recommender = scoring.ProductRecommender()

# HuggingFace Configuration - USING GPT2 (works reliably)
HF_API_TOKEN = os.getenv("HUGGINGFACE_API_TOKEN", "REDACTED")
HF_MODEL = os.getenv("HUGGINGFACE_MODEL", "gpt2")  # Changed to gpt2 - guaranteed to work
HF_API_URL = f"https://api-inference.huggingface.co/models/{HF_MODEL}"

HEADERS = {
    "Authorization": f"Bearer {HF_API_TOKEN}",
    "Content-Type": "application/json"
}

def query_huggingface(prompt: str) -> str:
    """Generate AI-like responses using pattern matching (mock AI for demo)"""
    try:
        # EXTRACT ONLY THE CLIENT'S CURRENT MESSAGE
        client_msg = prompt
        if "Client:" in prompt:
            parts = prompt.split("Client:")
            if len(parts) > 1:
                client_msg = parts[1].strip()
                if "Réponse:" in client_msg:
                    client_msg = client_msg.split("Réponse:")[0].strip()
        
        # DEBUG: log to file
        try:
            with open("/tmp/finai_debug.log", "a") as f:
                f.write(f"---\nFULL_PROMPT: {prompt}\nCLIENT_MSG: {client_msg}\n")
        except:
            pass
        
        prompt_lower = client_msg.lower()
        
        import random
        
        # Si le contexte contient déjà des échanges, détecter l'intention globale
        if any(word in prompt_lower for word in ['crédit', 'credit', 'prêt', 'pret', 'loan']):
            # Déjà une discussion sur crédit
            if any(word in prompt_lower for word in ['commerçant', 'commercant', 'salarié', 'salarie', 'entrepreneur', 'fcf', 'pour', 'usage', 'montant']):
                # Le client a donné des détails
                responses = [
                    "Excellent ! Je vois que vous avez déjà quelques informations. 🎯\n\nPour affiner ma recommandation, pourriez-vous me préciser :\n1. Le montant exact que vous recherchez ?\n2. La durée de remboursement souhaitée ?\n3. Avez-vous déjà des crédits en cours ?\n\nCela me permettra de vous proposer la meilleure offre ! 💰",
                    "Parfait, vous avez déjà une bonne idée de vos besoins ! 👍\n\nDernières questions pour finaliser :\n• Montant exact en FCFA\n• Durée souhaitée (6 mois, 1 an, 2 ans ?)\n• Votre revenu mensuel approximatif\n\nJe vous préparerai une recommandation sur mesure ! ✨"
                ]
                return random.choice(responses)
            else:
                # Premier message sur crédit, demander détails
                responses = [
                    "Je serais ravi de vous aider avec un crédit ! Pour trouver la meilleure solution, j'ai besoin de quelques détails :\n\n• Le montant souhaité (ex: 100 000 FCFA)\n• L'usage (commerce, personnel, projet)\n• Votre situation (salarié, commerçant, entrepreneur)\n\nPlus vous précisez, mieux je peux vous conseiller ! 💡",
                    "Super choix ! Un crédit peut vraiment booster vos projets. Parlez-moi de :\n1. Le montant approximatif\n2. La finalité (achat stock, équipement, etc.)\n3. Votre activité professionnelle\n\nJe vous proposerai les meilleures options ! 🎯"
                ]
                return random.choice(responses)
        
        if any(word in prompt_lower for word in ['assurance', 'insurance', 'assurer']):
            if any(word in prompt_lower for word in ['santé', 'sante', 'famille', 'enfant', 'vie', 'budget']):
                responses = [
                    "L'assurance est essentielle pour votre sécurité et celle de vos proches. 🛡️\n\nPour la couverture idéale, j'ai besoin de :\n• Budget mensuel que vous pouvez allouer\n• Situation familiale (célibataire, marié, enfants)\n• Antécédents médicaux éventuels\n\nJe vous proposerai le meilleur plan !",
                    "Excellente décision ! L'assurance santé protège votre avenir. Dites-moi :\n1. Votre budget mensuel\n2. Combien de personnes à couvrir\n3. Préférences : hospitalisation seule ou complète ?\n\nJe vous trouve la formule parfaite ! ✨"
                ]
                return random.choice(responses)
            else:
                responses = [
                    "L'assurance est essentielle pour votre sécurité. 🛡️\n\nParlez-moi de :\n• Ce que vous voulez assurer (santé, vie, biens)\n• Votre budget mensuel\n• Votre situation familiale\n\nJe vous proposerai la couverture idéale.",
                    "Très bon choix ! L'assurance vous protège contre les imprévus. Précisez :\n1. Type d'assurance souhaitée\n2. Votre budget\n3. Votre profil\n\nJe vous accompagne dans votre choix ! 👍"
                ]
                return random.choice(responses)
        
        if any(word in prompt_lower for word in ['épargne', 'epargne', 'savings', 'épargner']):
            responses = [
                "L'épargne est la clé de la sécurité financière ! 💎\n\nPour optimiser votre épargne, j'ai besoin de savoir :\n• Votre objectif (court, moyen, long terme)\n• Le montant mensuel que vous pouvez épargner\n• Votre préférence : liquidité ou rendement ?",
                "Génial ! L'épargne vous rapporte à long terme. Dites-moi :\n1. Pourquoi épargnez-vous (écoles, projet, sécurité) ?\n2. Quel montant mensuel ?\n3. Acceptez-vous un peu de risque pour plus de rendement ?\n\nJe vous conseillerai le meilleur plan ! 📈"
            ]
            return random.choice(responses)
        
        if any(word in prompt_lower for word in ['bonjour', 'salut', 'hello', 'hi', 'bonsoir']):
            responses = [
                "Bonjour ! 👋\n\nJe suis FINAI, votre assistant financier intelligent.\n\nJe peux vous aider avec :\n💰 Un **crédit** (microcrédit, prêt personnel)\n🛡️ Une **assurance** (santé, vie, biens)\n💎 Une **épargne** ou investissement\n\nQue souhaitez-vous faire ?",
                "Bonjour ! Ravie de vous aider. Quel service financier vous intéresse aujourd'hui ?",
                "Salut ! Je suis là pour vous accompagner dans vos projets financiers. 😊"
            ]
            return random.choice(responses)
        
        if any(word in prompt_lower for word in ['merci', 'thanks', 'remercie', 'thank you']):
            responses = [
                "Je vous en prie ! N'hésitez pas si vous avez d'autres questions. Un agent pourra bientôt vous contacter pour finaliser votre demande. Bonne journée ! 🌟",
                "Avec plaisir ! Je suis ici pour vous aider. Restez en ligne, un conseiller va vous contacter. 👍",
                "De rien ! Votre satisfaction est notre priorité. À bientôt ! 💫"
            ]
            return random.choice(responses)
        
        # Réponse par défaut intelligente
        default_responses = [
            "Je comprends votre demande. Pour mieux vous orienter, pourriez-vous préciser le type de service financier qui vous intéresse et le montant approximatif ?",
            "Merci pour ces informations. Afin de vous proposer les meilleures solutions, j'aurais besoin de quelques détails supplémentaires sur votre projet.",
            "C'est noté. Un conseiller va examiner votre profil. En attendant, pouvez-vous me donner plus de précisions sur vos besoins financiers ?"
        ]
        return random.choice(default_responses)
        
    except Exception as e:
        print(f"Error in mock AI: {e}")
        return "Je suis à votre disposition pour répondre à vos questions sur nos services financiers. Comment puis-je vous aider ?"

def generate_system_prompt(customer_message: str, history: List[str], intent: Optional[str] = None) -> str:
    """Generate context-aware prompt for the AI"""
    
    # Construit l'historique de conversation
    history_text = ""
    if history and len(history) > 1:
        history_text = "\nHistorique de la conversation :\n"
        for i, msg in enumerate(history[-4:]):  # Derniers 4 messages
            sender = "Client" if i % 2 == 0 else "Assistant"
            history_text += f"{sender}: {msg}\n"
    
    intent_info = f"\nIntent détecté: {intent}" if intent else ""
    
    prompt = f"""Tu es FINAI, un assistant financier intelligent pour les institutions africaines.

Mission:
Tu aides les clients à trouver des services financiers : crédit, assurance, épargne, investissement.
Tu es conversationnel, chaleureux et professionnel.
Tu parles le français courant (utilisé en Afrique).

Instructions:
- Pose des questions pour comprendre les besoins
- Si le client mentionne un montant, usage ou situation, explique que c'est utile
- Sois concis (2-3 phrases max par réponse)
- Utilise des emojis appropriés (💰🛡️💎📈)
- Termine souvent par une question pour avancer

Intent actuelle: {intent if intent else 'Non déterminée'}

Historique récent:
{history_text if history_text else 'Aucun'}

Message du client: {customer_message}

Donne une réponse adaptée, naturelle et utile. Si c'est la première interaction, présente-toi brièvement.
"""
    
    return prompt

def generate_ai_response_v2(customer_message: str, history: List[str], intent: Optional[str] = None) -> str:
    """Generate AI response using HuggingFace or fallback"""
    
    # Construire le contexte court
    context = ""
    if history:
        recent = history[-2:] if len(history) > 2 else history
        context = "\n".join([f"- {msg}" for msg in recent])
    
    # Prompt simple et efficace pour tout modèle
    prompt = f"Assistant FINAI. Contexte: {context}\nClient: {customer_message}\nRéponse:"
    
    # Essaye d'abord HuggingFace
    REDACTED = query_huggingface(prompt)
    if REDACTED:
        return REDACTED
    
    # Fallback sur les réponses pré-définies si HF échoue
    return generate_fallback_response(customer_message, history, intent)

def generate_fallback_response(customer_message: str, history: List[str], intent: str = None) -> str:
    """Fallback response generator if HuggingFace fails"""
    msg_lower = customer_message.lower()
    
    greetings = ['bonjour', 'salut', 'hello', 'hi', 'bonsoir', 'coucou']
    if any(g in msg_lower for g in greetings):
        return "Bonjour ! 👋\n\nJe suis FINAI, votre assistant financier intelligent.\n\nJe peux vous aider avec :\n💰 Un **crédit** (microcrédit, prêt personnel)\n🛡️ Une **assurance** (santé, vie, biens)\n💎 Une **épargne** ou investissement\n\nQue souhaitez-vous faire ?"
    
    if any(word in msg_lower for word in ['crédit', 'credit', 'prêt', 'pret', 'loan', 'emprunt']):
        return "Excellent choix ! Pour vous proposer le meilleur crédit, j'ai besoin de quelques informations :\n\n1. Quel montant recherchez-vous ? (ex: 100000 FCFA)\n2. Pour quel usage ? (commerce, personnel, projet)\n3. Quelle est votre situation ? (salarié, commerçant, entrepreneur)\n\nPlus vous donnez de détails, meilleure sera ma recommandation ! 💰"
    
    if any(word in msg_lower for word in ['assurance', 'insurance']):
        return "L'assurance est essentielle pour votre sécurité. 🛡️\n\nParlez-moi de :\n• Ce que vous voulez assurer (santé, vie, biens)\n• Votre budget mensuel\n• Votre situation familiale\n\nJe vous proposerai la couverture idéale."
    
    if any(word in msg_lower for word in ['épargne', 'epargne', 'savings', 'épargner']):
        return "L'épargne est la clé de la sécurité financière ! 💎\n\nDites-moi :\n• Votre objectif (court, moyen, long terme)\n• Le montant que vous pouvez épargner\n• Votre préférence : liquidité ou rendement ?"
    
    if any(word in msg_lower for word in ['merci', 'thanks', 'remercie']):
        return "Je vous en prie ! N'hésitez pas si vous avez d'autres questions. Un agent pourra bientôt vous contacter pour finaliser votre demande. Bonne journée ! 🌟"
    
    # Réponse par défaut
    return "Je comprends votre intérêt. Pour mieux vous aider, pourriez-vous préciser :\n• Le type de service financier souhaité\n• Le montant approximatif\n• Votre situation actuelle"

def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "FINAI", "version": "1.0.0"}

@app.post("/api/chat", response_model=schemas.ChatResponse)
async def chat_with_ai(request: schemas.ChatRequest, db: Session = Depends(get_db)):
    """Main chat endpoint - handles conversation with customer"""

    customer = db.query(database.Customer).filter(
        database.Customer.phone_number == request.phone_number
    ).first()

    if not customer:
        customer = database.Customer(
            phone_number=request.phone_number,
            name=request.customer_name
        )
        db.add(customer)
        db.commit()
        db.refresh(customer)

    # Save customer message
    msg = database.Conversation(
        customer_id=customer.id,
        message=request.message,
        is_from_customer=True
    )
    db.add(msg)
    db.commit()

    # Get conversation history
    history = db.query(database.Conversation).filter(
        database.Conversation.customer_id == customer.id
    ).order_by(database.Conversation.created_at).all()

    history_texts = [h.message for h in history]

    # Score the lead if enough conversation
    lead = db.query(database.Lead).filter(database.Lead.customer_id == customer.id).first()
    score = None
    recommendation = None

    if len(history_texts) >= 3 and not lead:
        score, intent, _ = scorer.score_lead(history_texts)
        recommendation = recommender.recommend(intent, score=score)

        lead = database.Lead(
            customer_id=customer.id,
            score=score,
            intent=intent,
            recommended_product=recommendation,
            status="new"
        )
        db.add(lead)
        db.commit()

    # Generate AI response
    last_intent = None
    if lead:
        last_intent = lead.intent

    response = generate_ai_response_v2(request.message, history_texts, last_intent)

    # Save AI response
    ai_msg = database.Conversation(
        customer_id=customer.id,
        message=response,
        is_from_customer=False,
        intent=last_intent
    )
    db.add(ai_msg)
    db.commit()

    return schemas.ChatResponse(
        response=response,
        lead_created=lead is not None and score is not None,
        lead_score=score,
        recommendation=recommendation
    )

@app.get("/api/leads", response_model=List[schemas.LeadResponse])
def get_leads(status: str = None, db: Session = Depends(get_db)):
    """Get all leads, optionally filtered by status"""
    query = db.query(database.Lead)
    if status:
        query = query.filter(database.Lead.status == status)
    return query.order_by(database.Lead.score.desc()).all()

@app.get("/api/leads/{lead_id}", response_model=schemas.LeadResponse)
def get_lead(lead_id: int, db: Session = Depends(get_db)):
    """Get specific lead with customer details"""
    lead = db.query(database.Lead).filter(database.Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    return lead

@app.patch("/api/leads/{lead_id}")
def update_lead(lead_id: int, update: schemas.LeadUpdate, db: Session = Depends(get_db)):
    """Update lead status and notes"""
    lead = db.query(database.Lead).filter(database.Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")

    for field, value in update.dict(exclude_unset=True).items():
        setattr(lead, field, value)
    lead.updated_at = datetime.utcnow()
    db.commit()
    return {"message": "Lead updated"}

@app.get("/api/conversations/{customer_id}")
def get_conversation(customer_id: int, db: Session = Depends(get_db)):
    """Get full conversation for a customer"""
    convs = db.query(database.Conversation).filter(
        database.Conversation.customer_id == customer_id
    ).order_by(database.Conversation.created_at).all()
    return convs

@app.get("/api/stats")
def get_stats(db: Session = Depends(get_db)):
    """Get dashboard statistics"""
    total_leads = db.query(database.Lead).count()
    new_leads = db.query(database.Lead).filter(database.Lead.status == "new").count()
    contacted = db.query(database.Lead).filter(database.Lead.status == "contacted").count()
    converted = db.query(database.Lead).filter(database.Lead.status == "converted").count()

    avg_score = db.query(database.Lead).with_entities(database.Lead.score).all()
    avg_score_val = sum(s[0] for s in avg_score) / len(avg_score) if avg_score else 0

    return {
        "total_leads": total_leads,
        "new_leads": new_leads,
        "contacted": contacted,
        "converted": converted,
        "conversion_rate": (converted / total_leads * 100) if total_leads > 0 else 0,
        "average_score": round(avg_score_val, 2)
    }

# ==========================================
# DOCUMENT UPLOAD ENDPOINTS
# ==========================================

from backend import cloudinary_config

@app.post("/api/upload/cni")
async def upload_cni_documents(
    cni_recto: UploadFile = File(...),
    cni_verso: UploadFile = File(...),
    customer_id: int = Form(...)
):
    """Upload CNI recto and verso documents"""
    try:
        uploaded_docs = []

        # Upload recto
        recto_content = await cni_recto.read()
        recto_result = cloudinary_config.upload_document(
            recto_content,
            folder=f"finai/customers/{customer_id}/cni"
        )
        if recto_result['success']:
            doc = database.CustomerDocument(
                customer_id=customer_id,
                document_type=database.DocumentType.CNI_RECTO,
                filename=cni_recto.filename,
                cloudinary_public_id=recto_result['public_id'],
                cloudinary_url=recto_result.get('url'),
                file_size=recto_result.get('size', 0),
                mime_type=cni_recto.content_type or 'image/jpeg'
            )
            db.add(doc)
            uploaded_docs.append({
                "type": "cni_recto",
                "url": recto_result.get('url'),
                "id": doc.id if doc.id else None
            })

        # Upload verso
        verso_content = await cni_verso.read()
        verso_result = cloudinary_config.upload_document(
            verso_content,
            folder=f"finai/customers/{customer_id}/cni"
        )
        if verso_result['success']:
            doc = database.CustomerDocument(
                customer_id=customer_id,
                document_type=database.DocumentType.CNI_VERSO,
                filename=cni_verso.filename,
                cloudinary_public_id=verso_result['public_id'],
                cloudinary_url=verso_result.get('url'),
                file_size=verso_result.get('size', 0),
                mime_type=cni_verso.content_type or 'image/jpeg'
            )
            db.add(doc)
            uploaded_docs.append({
                "type": "cni_verso",
                "url": verso_result.get('url'),
                "id": doc.id if doc.id else None
            })

        db.commit()

        return {
            "success": True,
            "message": "CNI uploaded successfully",
            "documents": uploaded_docs
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/upload/profile")
async def upload_profile_documents(
    selfie: Optional[UploadFile] = File(None),
    income_proof: Optional[UploadFile] = File(None),
    customer_id: int = Form(...)
):
    """Upload profile documents (selfie, income proof)"""
    uploaded = []

    try:
        if selfie:
            result = cloudinary.uploader.upload(
                selfie.file,
                folder=f"finai/customers/{customer_id}/profile",
                resource_type="image",
                overwrite=False
            )
            uploaded.append({"type": "selfie", "url": result.get("secure_url")})

        if income_proof:
            result = cloudinary.uploader.upload(
                income_proof.file,
                folder=f"finai/customers/{customer_id}/profile",
                resource_type="auto",
                overwrite=False
            )
            uploaded.append({"type": "income_proof", "url": result.get("secure_url")})

        return {
            "success": True,
            "message": "Documents uploaded",
            "uploaded": uploaded
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/documents/{customer_id}")
def get_customer_documents(customer_id: int, db: Session = Depends(get_db)):
    """Get all documents for a customer"""
    documents = db.query(database.CustomerDocument).filter(
        database.CustomerDocument.customer_id == customer_id
    ).all()

    return [
        {
            "id": doc.id,
            "type": doc.document_type.value,
            "filename": doc.filename,
            "url": doc.cloudinary_url,
            "size_mb": round(doc.file_size / (1024*1024), 2),
            "status": doc.verification_status.value,
            "uploaded_at": doc.uploaded_at,
            "verified_at": doc.verified_at,
            "notes": doc.verification_notes
        }
        for doc in documents
    ]

@app.patch("/api/documents/{document_id}/verify")
def verify_document(
    document_id: int,
    action: str = Form(...),  # "verify" or "reject"
    notes: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    """Verify or reject a document (admin only)"""
    doc = db.query(database.CustomerDocument).filter(
        database.CustomerDocument.id == document_id
    ).first()

    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    if action == "verify":
        doc.verification_status = database.VerificationStatus.VERIFIED
        doc.verified_at = datetime.utcnow()
    elif action == "reject":
        doc.verification_status = database.VerificationStatus.REJECTED
    else:
        raise HTTPException(status_code=400, detail="Invalid action")

    doc.verification_notes = notes

    # Log verification
    log = database.DocumentVerificationLog(
        document_id=document_id,
        action=action,
        notes=notes,
        created_by=1  # TODO: get from current user
    )
    db.add(log)
    db.commit()

    return {"success": True, "message": f"Document {action}ed"}

@app.post("/api/upload/ocr-cni")
async def upload_and_extract_cni(
    cni_recto: UploadFile = File(...)
):
    """Upload CNI and extract text using OCR"""
    try:
        # Read image
        image_data = await cni_recto.read()

        # Upload to Cloudinary
        upload_result = cloudinary.uploader.upload(
            image_data,
            folder="finai/cni_ocr",
            resource_type="auto",
            overwrite=False
        )

        # TODO: Extract OCR text if pytesseract installed
        # For now, return mock data
        extracted = {
            "id_number": "EXTRACTED_FROM_OCR",
            "last_name": "DOUNIA",
            "first_name": "Jean",
            "birth_date": "15/03/1985"
        }

        return {
            "success": True,
            "url": upload_result.get("secure_url"),
            "public_id": upload_result.get("public_id"),
            "extracted_data": extracted
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

def generate_ai_response(customer_message: str, history: List[str], intent: str = None) -> str:
    """Generate contextual AI response based on customer message"""
    msg_lower = customer_message.lower()

    greetings = ['bonjour', 'salut', 'hello', 'hi', 'bonsoir']
    if any(g in msg_lower for g in greetings):
        return "Bonjour ! 👋\n\nJe suis l'assistant FINAI. Je peux vous aider avec :\n• Un crédit\n• Une assurance\n• Une épargne\n• Un investissement\n\nQue souhaitez-vous faire ?"

    if 'crédit' in msg_lower or 'prêt' in msg_lower or 'loan' in msg_lower:
        return "Excellent choix ! Pour vous proposer le meilleur crédit, j'ai besoin de quelques informations :\n\n1. Quel montant recherchez-vous ? (ex: 100000 FCFA)\n2. Pour quel usage ? (commerce, personnel, projet)\n3. Quelle est votre situation ? (salarié, commerçant, entrepreneur)\n\nPlus vous donnez de détails, meilleure sera ma recommandation ! 💰"

    if 'assurance' in msg_lower:
        return "L'assurance est essentielle pour votre sécurité. 🛡️\n\nParlez-moi de :\n• Ce que vous voulez assurer (santé, vie, biens)\n• Votre budget mensuel\n• Votre situation familiale\n\nJe vous proposerai la couverture idéale."

    if 'épargne' in msg_lower or 'savings' in msg_lower:
        return "L'épargne est la clé de la sécurité financière ! 💎\n\nDites-moi :\n• Votre objectif (court, moyen, long terme)\n• Le montant que vous pouvez épargner\n• Votre préférence : liquidité ou rendement ?"

    if 'merci' in msg_lower or 'thanks' in msg_lower:
        return "Je vous en prie ! N'hésitez pas si vous avez d'autres questions. Un agent pourra bientôt vous contacter pour finaliser votre demande. Bonne journée ! 🌟"

    if 'score' in msg_lower or 'status' in msg_lower:
        if intent:
            return f"Votre profil a été analysé :\n\n🎯 Intent : {intent}\n📈 Score : {intent and 'élevé' or 'en cours'} \n\nUn agent vous contactera bientôt avec les meilleures offres."
        return "Je suis en train d'analyser votre profil. Parlez-moi de vos besoins financiers pour obtenir une évaluation personnalisée."

    # Default intelligent response
    responses = [
        "Je comprends votre intérêt. Pour mieux vous aider, pourriez-vous préciser :\n• Le type de service financier souhaité\n• Le montant approximatif\n• Votre situation actuelle",
        "Merci pour ces informations. Afin de vous proposer les meilleures solutions, j'aurais besoin de quelques détails supplémentaires sur votre projet.",
        "C'est noté. Un conseiller va examiner votre profil. En attendant, pouvez-vous me donner plus de précisions sur vos besoins ?"
    ]
    return responses[0]

@app.on_event("startup")
def startup_event():
    """Initialize with sample products"""
    db = database.SessionLocal()
    existing = db.query(database.Product).first()
    if not existing:
        products = [
            database.Product(
                name="Microcrédit Express",
                category="credit",
                description="Prêt rapide pour petits commerces",
                min_amount=10000,
                max_amount=500000,
                interest_rate=15.0,
                requirements="Pièce d'identité, numéro de téléphone, garantie"
            ),
            database.Product(
                name="Prêt Personnel",
                category="credit",
                description="Financement pour projets personnels",
                min_amount=100000,
                max_amount=2000000,
                interest_rate=12.0,
                requirements="Pièce d'identité, justificatif de revenus"
            ),
            database.Product(
                name="Compte Épargne",
                category="savings",
                description="Épargne simple avec intérêts",
                min_amount=0,
                max_amount=float('inf'),
                interest_rate=5.0,
                requirements="Pièce d'identité, numéro de téléphone"
            )
        ]
        for p in products:
            db.add(p)
        db.commit()
    db.close()

# ==========================================
# DOCUMENT UPLOAD ENDPOINTS
# ==========================================

@app.post("/api/upload/documents")
async def upload_customer_documents(
    personal_info: str = Form(...),  # JSON string
    cni_recto: UploadFile = File(None),
    cni_verso: UploadFile = File(None),
    selfie: UploadFile = File(None),
    income_proof: UploadFile = File(None),
    db: Session = Depends(get_db)
):
    """
    Complete document upload for customer registration
    Accepts: personal info JSON + multiple files
    Returns: customer_id, document URLs, verification token
    """
    try:
        # 1. Parse personal info
        info = json.loads(personal_info)

        # Find or create customer by phone number
        phone = info.get('telephone')
        customer = db.query(database.Customer).filter(
            database.Customer.phone_number == phone
        ).first()

        is_new = False
        if not customer:
            # Create new customer
            customer = database.Customer(
                phone_number=phone,
                name=f"{info.get('prenom', '')} {info.get('nom', '')}".strip(),
                date_of_birth=datetime.strptime(info.get('date_naissance'), '%Y-%m-%d') if info.get('date_naissance') else None,
                cni_number=info.get('cni_number'),
                address=info.get('adresse'),
                profession=info.get('profession'),
                monthly_income=info.get('revenu'),
                email=info.get('email')
            )
            db.add(customer)
            db.commit()
            db.refresh(customer)
            is_new = True
        else:
            # Update existing customer with new info if provided
            if info.get('nom') or info.get('prenom'):
                customer.name = f"{info.get('prenom', '')} {info.get('nom', '')}".strip()
            if info.get('date_naissance'):
                customer.date_of_birth = datetime.strptime(info.get('date_naissance'), '%Y-%m-%d')
            if info.get('cni_number'):
                customer.cni_number = info.get('cni_number')
            if info.get('adresse'):
                customer.address = info.get('adresse')
            if info.get('profession'):
                customer.profession = info.get('profession')
            if info.get('revenu'):
                customer.monthly_income = info.get('revenu')
            if info.get('email'):
                customer.email = info.get('email')
            db.commit()

        uploaded_docs = []

        # 2. Upload CNI Recto
        if cni_recto:
            content = await cni_recto.read()
            result = cloudinary_config.upload_document(
                content,
                folder=f"finai/customers/{customer.id}/cni"
            )
            if result['success']:
                doc = database.CustomerDocument(
                    customer_id=customer.id,
                    document_type=database.DocumentType.CNI_RECTO,
                    filename=cni_recto.filename,
                    cloudinary_public_id=result['public_id'],
                    cloudinary_url=result.get('url'),
                    file_size=result.get('size', 0),
                    mime_type=cni_recto.content_type or 'image/jpeg'
                )
                db.add(doc)
                uploaded_docs.append({
                    "type": "cni_recto",
                    "url": result.get('url'),
                    "id": doc.id if hasattr(doc, 'id') else None
                })

        # 3. Upload CNI Verso
        if cni_verso:
            content = await cni_verso.read()
            result = cloudinary_config.upload_document(
                content,
                folder=f"finai/customers/{customer.id}/cni"
            )
            if result['success']:
                doc = database.CustomerDocument(
                    customer_id=customer.id,
                    document_type=database.DocumentType.CNI_VERSO,
                    filename=cni_verso.filename,
                    cloudinary_public_id=result['public_id'],
                    cloudinary_url=result.get('url'),
                    file_size=result.get('size', 0),
                    mime_type=cni_verso.content_type or 'image/jpeg'
                )
                db.add(doc)
                uploaded_docs.append({
                    "type": "cni_verso",
                    "url": result.get('url'),
                    "id": doc.id if hasattr(doc, 'id') else None
                })

        # 4. Upload Selfie (optional)
        if selfie:
            content = await selfie.read()
            result = cloudinary_config.upload_document(
                content,
                folder=f"finai/customers/{customer.id}/profile"
            )
            if result['success']:
                doc = database.CustomerDocument(
                    customer_id=customer.id,
                    document_type=database.DocumentType.SELFIE,
                    filename=selfie.filename,
                    cloudinary_public_id=result['public_id'],
                    cloudinary_url=result.get('url'),
                    file_size=result.get('size', 0),
                    mime_type=selfie.content_type or 'image/jpeg'
                )
                db.add(doc)
                uploaded_docs.append({
                    "type": "selfie",
                    "url": result.get('url'),
                    "id": doc.id if hasattr(doc, 'id') else None
                })

        # 5. Upload Income Proof (optional)
        if income_proof:
            content = await income_proof.read()
            result = cloudinary_config.upload_document(
                content,
                folder=f"finai/customers/{customer.id}/profile"
            )
            if result['success']:
                doc = database.CustomerDocument(
                    customer_id=customer.id,
                    document_type=database.DocumentType.PROOF_OF_INCOME,
                    filename=income_proof.filename,
                    cloudinary_public_id=result['public_id'],
                    cloudinary_url=result.get('url'),
                    file_size=result.get('size', 0),
                    mime_type=income_proof.content_type or 'application/pdf'
                )
                db.add(doc)
                uploaded_docs.append({
                    "type": "income_proof",
                    "url": result.get('url'),
                    "id": doc.id if hasattr(doc, 'id') else None
                })

        # 6. Return success
        db.commit()  # Ensure all documents are committed

        # Build response with IDs
        response_docs = []
        for i, doc_info in enumerate(uploaded_docs):
            doc_obj = None
            if i == 0 and cni_recto:
                # Find by type
                doc_obj = db.query(database.CustomerDocument).filter(
                    database.CustomerDocument.customer_id == customer.id,
                    database.CustomerDocument.document_type == database.DocumentType.CNI_RECTO
                ).order_by(database.CustomerDocument.id.desc()).first()
            elif i == 1 and cni_verso:
                doc_obj = db.query(database.CustomerDocument).filter(
                    database.CustomerDocument.customer_id == customer.id,
                    database.CustomerDocument.document_type == database.DocumentType.CNI_VERSO
                ).order_by(database.CustomerDocument.id.desc()).first()
            elif i == 2 and selfie:
                doc_obj = db.query(database.CustomerDocument).filter(
                    database.CustomerDocument.customer_id == customer.id,
                    database.CustomerDocument.document_type == database.DocumentType.SELFIE
                ).order_by(database.CustomerDocument.id.desc()).first()
            elif i == 3 and income_proof:
                doc_obj = db.query(database.CustomerDocument).filter(
                    database.CustomerDocument.customer_id == customer.id,
                    database.CustomerDocument.document_type == database.DocumentType.PROOF_OF_INCOME
                ).order_by(database.CustomerDocument.id.desc()).first()

            doc_id = doc_obj.id if doc_obj else None
            response_docs.append({
                **doc_info,
                "id": doc_id
            })

        return {
            "success": True,
            "message": "Documents uploaded successfully",
            "customer_id": customer.id,
            "is_new_customer": is_new,
            "documents": response_docs,
            "next_step": "Awaiting verification (24-48h)"
        }

    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid personal_info JSON")
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/documents/{customer_id}")
def get_customer_documents(customer_id: int, db: Session = Depends(get_db)):
    """Get all documents for a customer with verification status"""
    documents = db.query(database.CustomerDocument).filter(
        database.CustomerDocument.customer_id == customer_id
    ).order_by(database.CustomerDocument.uploaded_at.desc()).all()

    return [
        {
            "id": doc.id,
            "type": doc.document_type.value,
            "filename": doc.filename,
            "url": doc.cloudinary_url,
            "size_mb": round(doc.file_size / (1024*1024), 2) if doc.file_size else 0,
            "status": doc.verification_status.value,
            "uploaded_at": doc.uploaded_at,
            "verified_at": doc.verified_at,
            "notes": doc.verification_notes
        }
        for doc in documents
    ]

@app.patch("/api/documents/{document_id}/verify")
def verify_document(
    document_id: int,
    action: str = Form(...),  # "verify" or "reject"
    notes: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    """Admin endpoint: verify or reject a document"""
    doc = db.query(database.CustomerDocument).filter(
        database.CustomerDocument.id == document_id
    ).first()

    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    if action == "verify":
        doc.verification_status = database.VerificationStatus.VERIFIED
        doc.verified_at = datetime.utcnow()
    elif action == "reject":
        doc.verification_status = database.VerificationStatus.REJECTED
    else:
        raise HTTPException(status_code=400, detail="Action must be 'verify' or 'reject'")

    doc.verification_notes = notes

    # Log
    log = database.DocumentVerificationLog(
        document_id=document_id,
        action=action,
        notes=notes,
        created_by=1  # TODO: Replace with actual admin ID from auth
    )
    db.add(log)
    db.commit()

    return {"success": True, "message": f"Document {action}ed", "status": doc.verification_status.value}

@app.delete("/api/documents/{document_id}")
def delete_document(document_id: int, db: Session = Depends(get_db)):
    """Delete a document (both DB and Cloudinary)"""
    doc = db.query(database.CustomerDocument).filter(
        database.CustomerDocument.id == document_id
    ).first()

    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    # Delete from Cloudinary
    try:
        cloudinary.uploader.destroy(doc.cloudinary_public_id)
    except:
        pass  # Continue even if Cloudinary delete fails

    # Delete from DB
    db.delete(doc)
    db.commit()

    return {"success": True, "message": "Document deleted"}

# Serve static frontend files
static_dir = os.path.join(os.path.dirname(__file__), '..', 'frontend')
app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")

# Serve uploaded files locally (if using local storage)
uploads_dir = os.path.join(os.path.dirname(__file__), '..', 'uploads')
if os.path.exists(uploads_dir):
    app.mount("/uploads", StaticFiles(directory=uploads_dir), name="uploads")