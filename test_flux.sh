#!/bin/bash
# Test complet du flux FINAI avec mock IA

PHONE="0766666666"
BASE_URL="http://localhost:8000"

echo "=== TEST FLUX FINAI - Mock IA ==="
echo "Numéro client: $PHONE"
echo ""

# Message 1: Salutation
echo "1. Envoi: 'Bonjour'"
resp1=$(curl -s -X POST "$BASE_URL/api/chat" \
  -H "Content-Type: application/json" \
  -d "{\"message\":\"Bonjour\",\"phone_number\":\"$PHONE\"}")
echo "Réponse: $(echo $resp1 | python3 -c "import sys,json; print(json.load(sys.stdin)['response'][:80])")"
echo ""

# Message 2: Intent crédit
echo "2. Envoi: 'Je veux un crédit'"
resp2=$(curl -s -X POST "$BASE_URL/api/chat" \
  -H "Content-Type: application/json" \
  -d "{\"message\":\"Je veux un crédit\",\"phone_number\":\"$PHONE\"}")
echo "Réponse: $(echo $resp2 | python3 -c "import sys,json; print(json.load(sys.stdin)['response'][:80])")"
echo ""

# Message 3: Détails
echo "3. Envoi: 'Je suis commerçant, 400000 FCFA pour acheter du stock'"
resp3=$(curl -s -X POST "$BASE_URL/api/chat" \
  -H "Content-Type: application/json" \
  -d "{\"message\":\"Je suis commerçant, 400000 FCFA pour acheter du stock\",\"phone_number\":\"$PHONE\"}")
lead_created=$(echo $resp3 | python3 -c "import sys,json; print(json.load(sys.stdin)['lead_created'])")
lead_score=$(echo $resp3 | python3 -c "import sys,json; print(json.load(sys.stdin)['lead_score'])")
recommendation=$(echo $resp3 | python3 -c "import sys,json; print(json.load(sys.stdin)['recommendation'])")
echo "Réponse: $(echo $resp3 | python3 -c "import sys,json; print(json.load(sys.stdin)['response'][:80])")"
echo ""
echo "Lead créé: $lead_created"
echo "Score: $lead_score"
echo "Recommandation: $recommendation"
echo ""

# Vérification dans la base
echo "4. Vérification leads"
curl -s "$BASE_URL/api/leads" | python3 -m json.tool | grep -A3 "\"id\":"
echo ""

echo "✅ Test terminé"