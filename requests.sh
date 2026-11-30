#!/bin/bash


BASE_URL="http://localhost:8000"

# ------------------------------------------------------------
# IDENTIFIANTS DU COMPTE TESTEUR
# ------------------------------------------------------------

USER_LOGIN="testeur"
USER_PASSWORD="Testeur123456"
USER_EMAIL="testeur@example.com"
USER_NOM="Utilisateur Test"

# ------------------------------------------------------------
# IDENTIFIANTS DU COMPTE GERANTE
# Ils doivent correspondre aux valeurs de ton fichier .env
# ------------------------------------------------------------

MANAGER_LOGIN="${MANAGER_LOGIN:-gerante}"
MANAGER_PASSWORD="${MANAGER_PASSWORD:-UnMotDePasseFort123}"

# ------------------------------------------------------------
# FONCTIONS
# ------------------------------------------------------------

echo ""
echo "============================================================"
echo "                 TESTS API VOYAGES"
echo "============================================================"

request() {
    METHOD="$1"
    ENDPOINT="$2"
    TOKEN="$3"
    DATA="$4"

    echo ""
    echo "------------------------------------------------------------"
    echo "$METHOD $ENDPOINT"
    echo "------------------------------------------------------------"

    if [ -n "$TOKEN" ] && [ -n "$DATA" ]; then
        curl -sS -X "$METHOD" "$BASE_URL$ENDPOINT" \
            -H "Authorization: Bearer $TOKEN" \
            -H "Content-Type: application/json" \
            -d "$DATA"
    elif [ -n "$TOKEN" ]; then
        curl -sS -X "$METHOD" "$BASE_URL$ENDPOINT" \
            -H "Authorization: Bearer $TOKEN"
    elif [ -n "$DATA" ]; then
        curl -sS -X "$METHOD" "$BASE_URL$ENDPOINT" \
            -H "Content-Type: application/json" \
            -d "$DATA"
    else
        curl -sS -X "$METHOD" "$BASE_URL$ENDPOINT"
    fi

    echo ""
}

get_json_value() {
    python -c "
import sys, json
data = json.load(sys.stdin)
value = data
for key in '$1'.split('.'):
    value = value[key]
print(value)
"
}

# Vérifie qu'une réponse JSON contient un champ
get_id() {
    echo "$1" | get_json_value "id"
}

# ------------------------------------------------------------
# 1. TEST DE L'API
# ------------------------------------------------------------

echo ""
echo "=== 1. TEST DE L'API ==="

request GET "/" "" ""

# ------------------------------------------------------------
# 2. CREATION DU COMPTE TESTEUR
# ------------------------------------------------------------

echo ""
echo "=== 2. CREATION DU COMPTE TESTEUR ==="

REGISTER_RESPONSE=$(curl -sS -X POST "$BASE_URL/users" \
    -H "Content-Type: application/json" \
    -d "{
        \"nom\": \"$USER_NOM\",
        \"email\": \"$USER_EMAIL\",
        \"login\": \"$USER_LOGIN\",
        \"password\": \"$USER_PASSWORD\"
    }")

echo "$REGISTER_RESPONSE"

# Si le compte existe déjà, l'API renverra une erreur.
# Le script essaiera quand même de se connecter ensuite.

# ------------------------------------------------------------
# 3. CONNEXION DU TESTEUR
# ------------------------------------------------------------

echo ""
echo "=== 3. CONNEXION DU TESTEUR ==="

USER_RESPONSE=$(curl -sS -X POST "$BASE_URL/login" \
    -H "Content-Type: application/json" \
    -d "{
        \"login\": \"$USER_LOGIN\",
        \"password\": \"$USER_PASSWORD\"
    }")

echo "$USER_RESPONSE"

USER_TOKEN=$(echo "$USER_RESPONSE" | get_json_value "access_token")

if [ -z "$USER_TOKEN" ]; then
    echo "ERREUR : impossible de connecter le compte testeur."
    exit 1
fi

echo "Connexion testeur réussie."

# ------------------------------------------------------------
# 4. TEST DU PROFIL
# ------------------------------------------------------------

echo ""
echo "=== 4. PROFIL TESTEUR ==="

PROFILE_RESPONSE=$(curl -sS -X GET "$BASE_URL/profile" \
    -H "Authorization: Bearer $USER_TOKEN")

echo "$PROFILE_RESPONSE"

USER_ID=$(echo "$PROFILE_RESPONSE" | get_json_value "id")

# Modification du profil
request PUT "/profile" "$USER_TOKEN" '{
    "nom": "Utilisateur Test Modifie"
}'

# ------------------------------------------------------------
# 5. CONNEXION DE LA GERANTE
# ------------------------------------------------------------

echo ""
echo "=== 5. CONNEXION DE LA GERANTE ==="

MANAGER_RESPONSE=$(curl -sS -X POST "$BASE_URL/login" \
    -H "Content-Type: application/json" \
    -d "{
        \"login\": \"$MANAGER_LOGIN\",
        \"password\": \"$MANAGER_PASSWORD\"
    }")

echo "$MANAGER_RESPONSE"

MANAGER_TOKEN=$(echo "$MANAGER_RESPONSE" | get_json_value "access_token")

if [ -z "$MANAGER_TOKEN" ]; then
    echo "ERREUR : impossible de connecter le compte gerante."
    echo "Vérifie MANAGER_LOGIN et MANAGER_PASSWORD dans le script."
    exit 1
fi

echo "Connexion gerante réussie."

# ------------------------------------------------------------
# 6. CONSULTATION DES RESSOURCES
# ------------------------------------------------------------

echo ""
echo "=== 6. CONSULTATION DES RESSOURCES ==="

request GET "/destinations" "" ""
request GET "/themes" "" ""
request GET "/activities" "" ""
request GET "/logements" "" ""
request GET "/transports" "" ""
request GET "/types-sejour" "" ""
request GET "/voyageurs" "" ""

# ------------------------------------------------------------
# 7. CREATION DES RESSOURCES
# ------------------------------------------------------------

echo ""
echo "=== 7. CREATION DES RESSOURCES ==="

# Destination
DEST_RESPONSE=$(curl -sS -X POST "$BASE_URL/destinations" \
    -H "Authorization: Bearer $MANAGER_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{
        "ville": "Paris",
        "region": "Ile-de-France"
    }')

echo "$DEST_RESPONSE"
DEST_ID=$(echo "$DEST_RESPONSE" | get_json_value "id")

# Thème
THEME_RESPONSE=$(curl -sS -X POST "$BASE_URL/themes" \
    -H "Authorization: Bearer $MANAGER_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{
        "theme": "Culture"
    }')

echo "$THEME_RESPONSE"
THEME_ID=$(echo "$THEME_RESPONSE" | get_json_value "id")

# Activité
ACTIVITY_RESPONSE=$(curl -sS -X POST "$BASE_URL/activities" \
    -H "Authorization: Bearer $MANAGER_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{
        "type": "Visite de musée"
    }')

echo "$ACTIVITY_RESPONSE"
ACTIVITY_ID=$(echo "$ACTIVITY_RESPONSE" | get_json_value "id")

# Logement
LOGEMENT_RESPONSE=$(curl -sS -X POST "$BASE_URL/logements" \
    -H "Authorization: Bearer $MANAGER_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{
        "type_logement": "Hôtel"
    }')

echo "$LOGEMENT_RESPONSE"
LOGEMENT_ID=$(echo "$LOGEMENT_RESPONSE" | get_json_value "id")

# Transport
TRANSPORT_RESPONSE=$(curl -sS -X POST "$BASE_URL/transports" \
    -H "Authorization: Bearer $MANAGER_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{
        "type_transport": "Train"
    }')

echo "$TRANSPORT_RESPONSE"
TRANSPORT_ID=$(echo "$TRANSPORT_RESPONSE" | get_json_value "id")

# Type de séjour
SEJOUR_RESPONSE=$(curl -sS -X POST "$BASE_URL/types-sejour" \
    -H "Authorization: Bearer $MANAGER_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{
        "type_sejour": "Week-end"
    }')

echo "$SEJOUR_RESPONSE"
SEJOUR_ID=$(echo "$SEJOUR_RESPONSE" | get_json_value "id")

# Type de voyageur
VOYAGEUR_RESPONSE=$(curl -sS -X POST "$BASE_URL/voyageurs" \
    -H "Authorization: Bearer $MANAGER_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{
        "type_voyageur": "Adulte"
    }')

echo "$VOYAGEUR_RESPONSE"
VOYAGEUR_ID=$(echo "$VOYAGEUR_RESPONSE" | get_json_value "id")

# Vérification des identifiants
if [ -z "$DEST_ID" ] || [ -z "$THEME_ID" ] || \
   [ -z "$ACTIVITY_ID" ] || [ -z "$LOGEMENT_ID" ] || \
   [ -z "$TRANSPORT_ID" ] || [ -z "$SEJOUR_ID" ] || \
   [ -z "$VOYAGEUR_ID" ]; then
    echo "ERREUR : une ou plusieurs ressources n'ont pas été créées."
    exit 1
fi

echo ""
echo "Identifiants des ressources :"
echo "Destination : $DEST_ID"
echo "Thème       : $THEME_ID"
echo "Activité    : $ACTIVITY_ID"
echo "Logement    : $LOGEMENT_ID"
echo "Transport   : $TRANSPORT_ID"
echo "Séjour      : $SEJOUR_ID"
echo "Voyageur    : $VOYAGEUR_ID"

# ------------------------------------------------------------
# 8. SIMULATION RAPIDE
# ------------------------------------------------------------

echo ""
echo "=== 8. CREATION D'UNE SIMULATION RAPIDE ==="

QUICK_RESPONSE=$(curl -sS -X POST "$BASE_URL/simulations-rapides" \
    -H "Content-Type: application/json" \
    -d "{
        \"id_destination\": $DEST_ID,
        \"budget\": 800,
        \"duree_jours\": 4,
        \"consentement\": false
    }")

echo "$QUICK_RESPONSE"

# ------------------------------------------------------------
# 9. CREATION D'UNE SIMULATION DETAILLEE
# ------------------------------------------------------------

echo ""
echo "=== 9. CREATION D'UNE SIMULATION DETAILLEE ==="

DATES=$(python -c "
from datetime import date, timedelta
print((date.today() + timedelta(days=30)).isoformat())
print((date.today() + timedelta(days=37)).isoformat())
")

DATE_DEPART=$(echo "$DATES" | sed -n '1p')
DATE_RETOUR=$(echo "$DATES" | sed -n '2p')

SIM_RESPONSE=$(curl -sS -X POST "$BASE_URL/simulations" \
    -H "Authorization: Bearer $USER_TOKEN" \
    -H "Content-Type: application/json" \
    -d "{
        \"budget\": 1200,
        \"date_depart\": \"$DATE_DEPART\",
        \"date_retour\": \"$DATE_RETOUR\",
        \"flexibilite_dates\": 3,
        \"ville_depart\": \"Agen\",
        \"ville_retour\": \"Agen\",
        \"id_destination\": $DEST_ID,
        \"id_theme\": $THEME_ID,
        \"id_logement\": $LOGEMENT_ID,
        \"id_transport\": $TRANSPORT_ID,
        \"id_type_sejour\": $SEJOUR_ID,
        \"besoin_specifique\": \"Aucun\",
        \"attentes\": \"Découverte et visites\",
        \"animaux\": false,
        \"destinations\": [
            {
                \"id_destination\": $DEST_ID,
                \"priorite\": 1
            }
        ],
        \"themes\": [$THEME_ID],
        \"activities\": [$ACTIVITY_ID],
        \"participants\": [
            {
                \"id_voyageur\": $VOYAGEUR_ID,
                \"nbre_voyageur\": 2
            }
        ]
    }")

echo "$SIM_RESPONSE"

SIM_ID=$(echo "$SIM_RESPONSE" | get_json_value "id")

if [ -z "$SIM_ID" ]; then
    echo "ERREUR : impossible de créer la simulation détaillée."
    exit 1
fi

echo "Simulation créée : $SIM_ID"

# ------------------------------------------------------------
# 10. CONSULTATION DES SIMULATIONS
# ------------------------------------------------------------

echo ""
echo "=== 10. CONSULTATION DES SIMULATIONS ==="

request GET "/simulations" "$USER_TOKEN" ""

request GET "/simulations/$SIM_ID" "$USER_TOKEN" ""

# ------------------------------------------------------------
# 11. MODIFICATION DE LA SIMULATION
# ------------------------------------------------------------

echo ""
echo "=== 11. MODIFICATION DE LA SIMULATION ==="

request PUT "/simulations/$SIM_ID" "$USER_TOKEN" '{
    "budget": 1500,
    "ville_depart": "Bordeaux",
    "ville_retour": "Bordeaux",
    "besoin_specifique": "Aucun",
    "attentes": "Visites culturelles et détente",
    "animaux": false
}'

# ------------------------------------------------------------
# 12. ENVOI DE LA SIMULATION
# ------------------------------------------------------------

echo ""
echo "=== 12. ENVOI DE LA SIMULATION ==="

request POST "/simulations/$SIM_ID/envoyer" "$USER_TOKEN" ""

# ------------------------------------------------------------
# 13. CONSULTATION ADMINISTRATEUR
# ------------------------------------------------------------

echo ""
echo "=== 13. CONSULTATION ADMINISTRATEUR ==="

request GET "/admin/simulations" "$MANAGER_TOKEN" ""

request GET "/admin/visiteurs-a-rappeler" "$MANAGER_TOKEN" ""

# ------------------------------------------------------------
# 14. MODIFICATION DU STATUT
# ------------------------------------------------------------

echo ""
echo "=== 14. MODIFICATION DU STATUT ==="

request PUT "/admin/simulations/$SIM_ID/statut" "$MANAGER_TOKEN" '{
    "statut": "En discussion"
}'

request PUT "/admin/simulations/$SIM_ID/statut" "$MANAGER_TOKEN" '{
    "statut": "Devis envoyé"
}'

request PUT "/admin/simulations/$SIM_ID/statut" "$MANAGER_TOKEN" '{
    "statut": "Clôturée"
}'

# ------------------------------------------------------------
# 15. HISTORIQUE DE LA SIMULATION
# ------------------------------------------------------------

echo ""
echo "=== 15. HISTORIQUE DE LA SIMULATION ==="

request GET "/admin/simulations/$SIM_ID/historique" "$MANAGER_TOKEN" ""

# ------------------------------------------------------------
# 16. MODIFICATION DU ROLE DU MEMBRE
# ------------------------------------------------------------

echo ""
echo "=== 16. MODIFICATION DU ROLE DU MEMBRE ==="

request PATCH "/admin/membres/$USER_ID/role" "$MANAGER_TOKEN" '{
    "role": "membre"
}'

# ------------------------------------------------------------
# 17. VERIFICATION FINALE
# ------------------------------------------------------------

echo ""
echo "=== 17. VERIFICATION FINALE ==="

request GET "/profile" "$USER_TOKEN" ""

request GET "/simulations" "$USER_TOKEN" ""

echo ""
echo "============================================================"
echo "             FIN DES TESTS API VOYAGES"
echo "============================================================"
