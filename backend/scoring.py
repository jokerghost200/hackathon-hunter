import re
from typing import Dict, List, Tuple
import re
from typing import Dict, List, Tuple

class LeadScorer:
    def __init__(self):
        # Pipeline disabled for lightweight demo; uses rule-based scoring
        # self.pipeline = Pipeline([
        #     ('tfidf', TfidfVectorizer(max_features=100, stop_words='english')),
        #     ('classifier', LogisticRegression())
        # ])
        pass
        # French and English keywords for African context
        self.intent_keywords = {
            'credit': ['crédit', 'credit', 'prêt', 'pret', 'loan', 'emprunt', 'emprunter', 'borrow', 'money', 'need money', 'cash', 'financement', 'montant', 'emprunt'],
            'insurance': ['assurance', 'insurance', 'assurer', 'protect', 'risk', 'coverage', 'policy', 'santé', 'sante', 'vie', 'health'],
            'savings': ['épargne', 'epargne', 'savings', 'save', 'deposit', 'account', 'interest', 'épargner', 'mettre de côté'],
            'investment': ['investir', 'invest', 'investment', 'profit', 'return', 'boursier', 'action', 'actionnaire', 'rendement']
        }

    def extract_features(self, conversation_history: List[str]) -> Dict:
        """Extract features from conversation history"""
        full_text = ' '.join(conversation_history).lower()

        features = {
            'message_count': len(conversation_history),
            'has_phone': 1 if re.search(r'(\+\d{10,})|(\d{3}[-.\s]?\d{3}[-.\s]?\d{4})', full_text) else 0,
            'has_email': 1 if re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', full_text) else 0,
            'has_amount': 1 if re.search(r'\d+[\s,]*[fcf\$€]|\d+\s*000|\d+k', full_text) else 0,
            'has_urgency': 1 if any(word in full_text for word in ['urgence', 'quick', 'fast', 'need', 'urgent']) else 0,
        }

        for intent, keywords in self.intent_keywords.items():
            features[f'intent_{intent}'] = sum(1 for kw in keywords if kw in full_text)

        return features

    def calculate_score(self, features: Dict) -> float:
        """Calculate lead score based on features"""
        score = 0.0

        # Base score from intent match
        intent_scores = {k: v for k, v in features.items() if k.startswith('intent_')}
        max_intent = max(intent_scores.values()) if intent_scores else 0
        score += max_intent * 30

        # Engagement score (number of messages)
        score += min(features['message_count'] * 10, 30)

        # Information sharing
        score += features['has_phone'] * 15
        score += features['has_email'] * 10
        score += features['has_amount'] * 20
        score += features['has_urgency'] * 15

        # Normalize to 0-100
        return min(score, 100.0)

    def predict_intent(self, conversation_history: List[str]) -> str:
        """Predict the main intent from conversation"""
        full_text = ' '.join(conversation_history).lower()
        intent_scores = {}

        for intent, keywords in self.intent_keywords.items():
            intent_scores[intent] = sum(1 for kw in keywords if kw in full_text)

        if max(intent_scores.values()) == 0:
            return 'general'
        return max(intent_scores, key=intent_scores.get)

    def score_lead(self, conversation_history: List[str]) -> Tuple[float, str, Dict]:
        """Main method to score a lead"""
        features = self.extract_features(conversation_history)
        score = self.calculate_score(features)
        intent = self.predict_intent(conversation_history)

        return score, intent, features

class ProductRecommender:
    def __init__(self):
        self.products = {
            'credit': [
                {'name': 'Microcrédit Express', 'min': 10000, 'max': 500000, 'rate': 15},
                {'name': 'Prêt Personnel', 'min': 100000, 'max': 2000000, 'rate': 12},
                {'name': 'Crédit Commerce', 'min': 500000, 'max': 5000000, 'rate': 10}
            ],
            'savings': [
                {'name': 'Compte Épargne', 'min': 0, 'max': float('inf'), 'rate': 5},
                {'name': 'Dépôt à Terme', 'min': 50000, 'max': float('inf'), 'rate': 7}
            ],
            'insurance': [
                {'name': 'Assurance Santé', 'min': 5000, 'max': 100000, 'rate': 8},
                {'name': 'Assurance Vie', 'min': 10000, 'max': float('inf'), 'rate': 6}
            ],
            'investment': [
                {'name': 'Compte d\'Investissement', 'min': 100000, 'max': float('inf'), 'rate': 12}
            ]
        }

    def recommend(self, intent: str, amount: float = None, score: float = 0) -> str:
        """Recommend product based on intent and amount"""
        if intent not in self.products:
            return "Contactez un agent pour discuter de vos besoins"

        available = self.products[intent]

        if amount:
            for product in available:
                if product['min'] <= amount <= product['max']:
                    return f"{product['name']} - Taux: {product['rate']}%"

        return f"{available[0]['name']} - À partir de {available[0]['min']:,.0f} FCFA"