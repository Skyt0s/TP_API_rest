1. On génère le token netbox à l'aide de :
curl -s -X POST $N/users/tokens/provision/ \
     -H "Content-Type: application/json" -H "Accept: application/json" \
     -d '{"username": "admin", "password": "admin"}'

Et les clé pour notre API avec :
python -c "import secrets; print(secrets.token_urlsafe(32))"

2. Pour le token admin par exemple : API_TOKEN_ADMIN = os.getenv("API_TOKEN_ADMIN")

3. Séparation des fonctions verifier_token_lecture et verifier_token_ecriture dans app/securite.py

4. Séparation déjà implémentée , oups un peu trop préventif

5. Test sur route ouverte sans token :
curl -s -w "HTTP %{http_code}" $API/health
{"status":"ok"}
HTTP 200

Test sur route en lecture ou en écriture sans token :
curl -s -w "\nHTTP %{http_code}\n" $API/containers
{"detail":"Token absent ou invalide"}
HTTP 401

Test sur route en écriture avec un token de lecture :
curl -s -w "\nHTTP %{http_code}\n" -X POST $API/containers \
  -H "Authorization: Bearer $API_TOKEN_READER" \
  -H "Content-Type: application/json" \
  -d '{"name":"web1","image":"nginx:alpine"}'
{"detail":"Token valide mais rôle insuffisant"}
HTTP 403


Script verify.py :
./verifier.py 

== lecture : 7/7 ==
  [ok] GET /health répond 200 et {"status": "ok"}
  [ok] GET /containers répond 200 avec une liste JSON
  [ok] la liste contient le conteneur étiqueté, avec id, name, image et state
  [ok] la liste ne montre pas les conteneurs sans label
  [ok] GET /containers/{id} répond 200 avec le bon conteneur
  [ok] GET /containers/{id} répond 404 pour un identifiant inconnu
  [ok] GET /containers/{id} répond 404 pour un conteneur sans label

== ecriture : 13/13 ==
  [ok] POST /containers répond 201 avec le conteneur créé
  [ok] le conteneur existe réellement dans Docker, démarré et étiqueté
  [ok] POST /containers répond 409 si le nom est déjà pris
  [ok] POST /containers répond 422 si le champ image manque
  [ok] POST /containers répond 422 pour une image hors allowlist
  [ok] POST /containers répond 422 pour un nom invalide (majuscules, espace)
  [ok] POST /containers/{id}/stop répond 200 et le conteneur est arrêté
  [ok] POST /containers/{id}/stop répond 409 s'il est déjà arrêté
  [ok] POST /containers/{id}/start répond 200 et le conteneur redémarre
  [ok] POST /containers/{id}/start répond 409 s'il est déjà démarré
  [ok] POST /containers/{id}/stop répond 404 pour un identifiant inconnu
  [ok] DELETE /containers/{id} répond 204 et le conteneur disparaît de Docker
  [ok] DELETE /containers/{id} répond 404 la seconde fois

== authentification : 9/9 ==
  [ok] les trois secrets sont définis dans .env et tous différents
  [ok] GET /health reste accessible sans token
  [ok] GET /containers répond 401 sans token
  [ok] GET /containers répond 401 avec un token inconnu
  [ok] GET /containers répond 200 avec le token lecteur
  [ok] POST /containers répond 401 sans token
  [ok] POST /containers répond 403 avec le token lecteur
  [ok] DELETE /containers/{id} répond 403 avec le token lecteur
  [ok] POST /containers/{id}/stop répond 403 avec le token lecteur
