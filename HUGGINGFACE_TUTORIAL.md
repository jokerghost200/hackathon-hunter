# 🤖 TUTORIEL - Intégration HuggingFace avec FINAI

## 🔍 Problème identifié

L'API HuggingFace Inference pose problème :
- **Erreur 404** : Le modèle `mistralai/Mistral-7B-Instruct-v0.3` sur `api-inference.huggingface.co` requiert une configuration spéciale
- **Rate limits** : L'endpoint gratuit a des limites strictes
- **Prompt format** : Le format Mistral Instruct doit être exact

---

## ✅ SOLUTIONS POSSIBLES

### **OPTION 1 : Utiliser l'endpoint correct (Recommandé)**

L'URL correcte pour l'API Inference HuggingFace est :
```
https://api-inference.huggingface.co/models/mistralai/Mistral-7B-Instruct-v0.3
```

**Mais** : Ce modèle peut être **protégé** ou nécessiter un **token avec permissions spécifiques**.

**Test rapide** pour vérifier si ton token fonctionne :

```bash
curl -X POST "https://api-inference.huggingface.co/models/mistralai/Mistral-7B-Instruct-v0.3" \
  -H "Authorization: Bearer REDACTED" \
  -H "Content-Type: application/json" \
  -d '{"inputs": "Hello, how are you?"}'
```

**Réponse attendue** : Une génération de texte.
**Si 404/403** : Le modèle n'est pas accessible avec ton token.

---

### **OPTION 2 : Changer de modèle (Plus accessible)**

Ces modèles sont **gratuits** et fonctionnent bien :

| Modèle | Description | Lien |
|--------|-------------|------|
| `gpt2` | Basique mais fiable | [gpt2](https://huggingface.co/gpt2) |
| `bigscience/bloom-560m` | Plus puissant | [bloom-560m](https://huggingface.co/bigscience/bloom-560m) |
| `facebook/opt-125m` | Version légère | [opt-125m](https://huggingface.co/facebook/opt-125m) |
| `microsoft/DialoGPT-medium` | Pour conversation | [DialoGPT](https://huggingface.co/microsoft/DialoGPT-medium) |

**Pour changer de modèle** :

Édite `backend/main.py` ligne 28 :
```python
HF_MODEL = os.getenv("HUGGINGFACE_MODEL", "gpt2")  # ← Change ici
```

---

### **OPTION 3 : Utiliser l'API OpenAI (Alternative)**

Si HuggingFace ne fonctionne pas, tu peux utiliser l'API OpenAI :

1. **Obtenir une clé OpenAI** : https://platform.openai.com/api-keys
2. **Installer openai** :
   ```bash
   pip install openai
   ```
3. **Modifier `backend/main.py`** (ajouter une fonction `query_openai`)

---

## 🛠️ DIAGNOSTIC RAPIDE

Exécute le script de test pour diagnostiquer :

```bash
cd /home/joker/Bureau/hackathon
source venv/bin/activate
python test_huggingface.py
```

**Résultats possibles** :

| Résultat | Problème | Solution |
|----------|---------|----------|
| **404** | Modèle introuvable | Changer de modèle (Option 2) |
| **403** | Token sans accès | Vérifier les permissions du token |
| **Timeout** | Modèle en chargement | Réessayer dans 1 minute |
| **200 + texte** | ✅ Tout fonctionne ! | Utiliser tel quel |

---

## 📝 ÉTAPES DE CORRECTION COMPLÈTES

### **Étape 1 : Tester l'API**

```bash
cd /home/joker/Bureau/hackathon
source venv/bin/activate
python test_huggingface.py
```

Si tu obtiens **404** ou **403**, passe à l'Étape 2.

---

### **Étape 2 : Changer le modèle dans `backend/main.py`**

Ouvre `backend/main.py` et modifie :

```python
# Ligne 27-28 (environ)
HF_API_TOKEN = os.getenv("HUGGINGFACE_API_TOKEN", "REDACTED")
HF_MODEL = os.getenv("HUGGINGFACE_MODEL", "gpt2")  # ← Change mistralai/... par "gpt2"
```

**Modèles recommandés** (copie-colle) :

```python
# Option A - Simple et rapide
HF_MODEL = "gpt2"

# Option B - Un peu plus intelligent
HF_MODEL = "bigscience/bloom-560m"

# Option C - Pour conversation
HF_MODEL = "microsoft/DialoGPT-medium"
```

---

### **Étape 3 : Redémarrer le backend**

```bash
# Arrêter le serveur (Ctrl+C si dans un terminal)
# Puis redémarrer :
./start.sh
```

**OU** manuellement :
```bash
source venv/bin/activate
cd backend
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

---

### **Étape 4 : Tester dans le chat**

1. Ouvre http://localhost:8000
2. Envoie : "Bonjour"
3. Si tu obtiens une réponse **variée et naturelle** → ✅ ça marche
4. Si c'est toujours la réponse identique → vérifie les logs

**Pour voir les logs** :
```bash
tail -f backend.log
```

Tu devrais voir des lignes comme :
```
[DEBUG] Sending to HuggingFace: <s>[INST] <<SYS>>...
[DEBUG] HuggingFace response status: 200
[DEBUG] Generated response: Bonjour ! Je suis FINAI...
```

---

## 🎯 FICHIER DE CONFIGURATION FINAL

Crée un fichier `.env` (à la racine du projet) :

```bash
cd /home/joker/Bureau/hackathon
cp .env.example .env
nano .env
```

Contenu de `.env` :

```env
# HuggingFace Configuration
HUGGINGFACE_API_TOKEN=REDACTED
HUGGINGFACE_MODEL=gpt2  # ← Change selon le modèle choisi

# Backend
API_BASE_URL=http://localhost:8000
```

---

## 📊 COMPARAISON DES MODÈLES

| Modèle | Taille | Qualité | Rapidité | Meilleur pour |
|--------|--------|---------|----------|---------------|
| `gpt2` | 500MB | Moyenne | Très rapide | Test, démo rapide |
| `bloom-560m` | 1.1GB | Bonne | Rapide | Usage général |
| `opt-125m` | 250MB | Moyenne | Très rapide | Conversation simple |
| `DialoGPT-medium` | 1.5GB | Bonne | Moyen | Chatbot conversationnel |

**Pour un hackathon** : `gpt2` ou `bloom-560m` sont parfaits (rapides, gratuits).

---

## 🚨 SI RIEN NE MARCHE (Solution de secours)

Si l'API HuggingFace reste bloquée, FINAI utilise automatiquement le **fallback** (réponses prédéfinies). Ce n'est pas de l'IA "vraie", mais la démo reste fonctionnelle :

- Le chat répond avec des messages pré-écrits
- Le scoring fonctionne toujours
- Le dashboard s'affiche
- La démo est sauvée !

**Pour forcer l'utilisation du fallback** (test) :

Dans `backend/main.py`, commente l'appel à HuggingFace :

```python
def generate_ai_response_v2(customer_message, history, intent=None):
    # REDACTED = query_huggingface(prompt)
    # if REDACTED:
    #     return REDACTED
    return generate_fallback_response(customer_message, history, intent)
```

---

## ✅ VÉRIFICATION FINALE

Une fois corrigé, teste cette séquence :

```
Client : Bonjour
FINAI : [Réponse générée par IA - doit varier]

Client : Je veux un crédit
FINAI : [Doit demander des détails]

Client : Je suis commerçant, 400 000 FCFA pour stock, tel 0712345678
FINAI : [Réponse adaptée + Score apparaît]
```

**Si le score apparaît** → le système complet fonctionne !

---

## 📞 Support

- Logs : `tail -f backend.log`
- API docs : http://localhost:8000/docs
- Test HF : `python test_huggingface.py`

**Code final** : Toutes les modifications sont dans `backend/main.py` (fonctions `query_huggingface` et `generate_ai_response_v2`).
