# 📖 GUIDE D'UTILISATION FINAI

## 🎯 Objectif
Ce guide explique comment **utiliser FINAI** en tant que client et obtenir un **score élevé** pour votre demande de crédit/assurance/épargne.

---

## 🚀 DÉMARRER LE CHAT

1. **Ouvrez votre navigateur** : http://localhost:8000
2. **La fenêtre de chat WhatsApp-style** s'affiche
3. **Commencez à taper** votre message

---

## 💬 SCÉNARIO IDÉAL POUR OBTENIR UN SCORE ÉLEVÉ

FINAI analyse vos messages et calcule un **score de 0 à 100**. Plus vous donnez de détails, plus le score est élevé.

### **Formule magique :**
```
[Salutation] + [Service] + [Montant] + [Usage] + [Situation] + [Téléphone] = Score > 80/100
```

---

## 📋 ÉTAPES DU CHAT (EXEMPLE CRÉDIT)

### **ÉTAPE 1 : Salutation**
**À envoyer :**
```
Bonjour
```
**Réponse attendue :**
> Bonjour ! Je suis FINAI, votre assistant financier...

---

### **ÉTAPE 2 : Mention du service**
**À envoyer :**
```
Je veux un crédit
```
**Réponse attendue :**
> Excellent choix ! Pour vous proposer le meilleur crédit, j'ai besoin de quelques informations :
> 1. Quel montant recherchez-vous ?
> 2. Pour quel usage ?
> 3. Quelle est votre situation ?

---

### **ÉTAPE 3 : DONNER TOUTES LES INFORMATIONS (TRÈS IMPORTANT)**

**❌ MAUVAIS EXAMPLE (score faible) :**
```
400 000 FCFA
```
→ Trop court, pas de contexte

**✅ BON EXAMPLE (score élevé) :**
```
Bonjour, je suis commerçant et je souhaite un crédit de 400 000 FCFA pour acheter du stock. Mon numéro est 07 12 34 56 78. Je peux rembourser 50 000 FCFA par mois.
```

**Pourquoi c'est bon :**
- ✅ Mention du **service** : "crédit"
- ✅ **Montant** : "400 000 FCFA"
- ✅ **Usage** : "acheter du stock"
- ✅ **Situation** : "commerçant"
- ✅ **Téléphone** : "07 12 34 56 78"
- ✅ **Capacité de remboursement** : "50 000 par mois"

**Résultat :** Score 80-100/100 + Recommandation produit

---

## 🎯 TABLEAU DES SCORES

| Élément inclus | Points | Exemple |
|----------------|--------|---------|
| Mention "crédit"/"assurance"/"épargne" | +20 | "Je veux un crédit" |
| Montant précis (chiffres) | +20 | "400 000 FCFA" |
| Usage défini | +15 | "pour acheter du stock" |
| Situation professionnelle | +15 | "je suis commerçant" |
| Numéro de téléphone | +15 | "07 12 34 56 78" |
| Budget/remboursement | +10 | "50 000 par mois" |
| 3+ messages échangés | +30 | Minimum requis |

**Score maximum theorique : 105 (plafonné à 100)**

---

## 📊 APRES LE SCORE

Une fois le lead créé (après 3 messages minimum) :

1. Une **fenêtre pop-up** apparaît avec :
   - 🎯 **Score** (ex: 85/100)
   - 💡 **Recommandation** (ex: "Microcrédit Express")

2. Le lead est enregistré dans la base de données

3. Vous pouvez consulter le **Dashboard Agent** :
   - http://localhost:8000/dashboard.html
   - Voir tous les leads, triés par score
   - Modifier le statut (contacté, converti)

---

## 🔄 AUTRES INTENTS (ASSURANCE, ÉPARGNE)

### **Pour une ASSURANCE :**
```
Bonjour, je cherche une assurance santé pour ma famille. Mon budget est de 15 000 FCFA par mois. Je suis marié avec 2 enfants.
```
→ Score ~60-80, Recommandation: Assurance Santé

### **Pour l'ÉPARGNE :**
```
Bonjour, je veux épargner 200 000 FCFA par mois pour les études de mes enfants. Je suis salarié.
```
→ Score ~50-70, Recommandation: Compte Épargne

---

## 🚨 ERREURS À ÉVITER

| Erreur | Pourquoi c'est mauvais | Correction |
|--------|------------------------|-----------|
| "Je veux un crédit" seulement | Trop vague, score 30 max | Ajouter montant + usage + situation |
| "400 000" seul | Pas de contexte | "Je veux un crédit de 400 000 pour..." |
| S'arrêter à 2 messages | Lead non créé | Échanger au moins 3 messages |
| Pas de téléphone | Perd 15 points | Inclure "mon numéro est 07..." |

---

## 🎬 EXEMPLE DE CONVERSATION PARFAITE

```
Client : Bonjour
FINAI   : Bonjour ! Je suis FINAI... Que souhaitez-vous ?

Client : Je veux un crédit
FINAI   : Excellent choix ! J'ai besoin de détails...

Client : Je suis commerçant, je cherche un prêt de 500 000 FCFA pour acheter du stock. Mon numéro est 07 12 34 56 78. Je rembourse 60 000/mois.
FINAI   : Parfait ! [Score apparaît] Recommandation: Microcrédit Express
```

**Résultat :**
- ✅ Score : 90/100
- ✅ Lead créé
- ✅ Dashboard mis à jour

---

## 📞 APRÈS LE CHAT

1. **Consulter le dashboard** : http://localhost:8000/dashboard.html
2. **Voir votre lead** dans la liste (classé par score)
3. **Cliquer "Détails"** pour voir l'historique
4. L'agent peut changer le statut : "contacté" → "converti"

---

## 🤖 TECHNICAL (pour les développeurs)

### **Architecture**
- **Backend** : FastAPI (Python)
- **Base de données** : SQLite (`finai.db`)
- **IA** : Scoring rule-based + Mock conversationnel (fallback si HuggingFace down)
- **Frontend** : HTML/CSS/JS (style WhatsApp)

### **Endpoints clés**
- `POST /api/chat` – Envoyer un message
- `GET /api/leads` – Lister les leads
- `GET /api/stats` – Statistiques
- `GET /health` – Health check

### **Démarrer le serveur**
```bash
cd /home/joker/Bureau/hackathon
source venv/bin/activate
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

### **Arrêter le serveur**
```bash
# Ctrl+C dans le terminal où tourne uvicorn
```

---

## ❓ FAQ

**Q : Pourquoi mon score est-il bas ?**
→ Vous n'avez pas fourni assez d'informations. Ajoutez montant, usage, situation, téléphone.

**Q : Le lead n'est pas créé ?**
→ Il faut au moins 3 messages total (client + IA). Continuez à discuter.

**Q : L'IA répond toujours la même chose ?**
→ Le mock IA a des réponses limitées. En production avec HuggingFace Mistral, les réponses seront variées.

**Q : Puis-je tester plusieurs fois avec le même numéro ?**
→ Oui, le système garde l'historique. Pour un test propre, utilisez un nouveau numéro à chaque fois.

**Q : Où sont les données ?**
→ Base SQLite : `finai.db` (fichier dans le dossier du projet).

---

## 📂 FICHIERS UTILES

| Fichier | Description |
|---------|-------------|
| `TUTORIEL.md` | Guide détaillé (celui-ci) |
| `response.md` | Modèle de réponse à copier-coller |
| `README.md` | Documentation technique complète |
| `HUGGINGFACE_TUTORIAL.md` | Intégration IA HuggingFace |
| `start.sh` | Script de démarrage automatique |

---

## 🎓 EXERCICE PRATIQUE

1. Ouvrez http://localhost:8000
2. Utilisez le numéro : `0111222333`
3. Suivez ces étapes :
   - "Bonjour"
   - "Je veux un crédit"
   - "Je suis commerçant, 400000 FCFA pour stock, tel 0712345678"
4. Vérifiez le dashboard : http://localhost:8000/dashboard.html
5. Vous devriez voir un lead avec score > 70

---

## 🏆 CRITÈRES DE SUCCÈS

Pour considérer la démo comme réussie :
- ✅ Score ≥ 70/100
- ✅ Lead créé dans la DB
- ✅ Lead visible dans le dashboard
- ✅ Statut modifiable

---

**FINAI - Votre assistant financier intelligent**  
*L'IA au service de la croissance africaine* 🚀
