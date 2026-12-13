1. Déclaration de la classe ConteneurACreer

2. docker compose up -d --build api

./verifier.py 
== lecture : 7/7 ==
  [ok] GET /health répond 200 et {"status": "ok"}
  [ok] GET /containers répond 200 avec une liste JSON
  [ok] la liste contient le conteneur étiqueté, avec id, name, image et state
  [ok] la liste ne montre pas les conteneurs sans label
  [ok] GET /containers/{id} répond 200 avec le bon conteneur
  [ok] GET /containers/{id} répond 404 pour un identifiant inconnu
  [ok] GET /containers/{id} répond 404 pour un conteneur sans label

== ecriture : 7/13 ==
  [ok] POST /containers répond 201 avec le conteneur créé
  [ok] le conteneur existe réellement dans Docker, démarré et étiqueté
  [ok] POST /containers répond 409 si le nom est déjà pris
  [ok] POST /containers répond 422 si le champ image manque
  [ok] POST /containers répond 422 pour une image hors allowlist
  [ok] POST /containers répond 422 pour un nom invalide (majuscules, espace)

3. docker compose up -d --build api

./verifier.py 
== lecture : 7/7 ==
  [ok] GET /health répond 200 et {"status": "ok"}
  [ok] GET /containers répond 200 avec une liste JSON
  [ok] la liste contient le conteneur étiqueté, avec id, name, image et state
  [ok] la liste ne montre pas les conteneurs sans label
  [ok] GET /containers/{id} répond 200 avec le bon conteneur
  [ok] GET /containers/{id} répond 404 pour un identifiant inconnu
  [ok] GET /containers/{id} répond 404 pour un conteneur sans label

== ecriture : 11/13 ==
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

4. docker compose up -d --build api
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

5. On part sans VM portant le label adminapi.managed=true
Pour plus de facilité, je charge les variables du .env dans mon shell :
set -a; source .env; set +a

Pour plus de lisibilité, je défini des raccourcis :
API=http://localhost:8000
ADMIN="Authorization: Bearer $API_TOKEN_ADMIN"
READER="Authorization: Bearer $API_TOKEN_READER"

# On test la création :
curl -s -w "HTTP %{http_code}" -X POST $API/containers \
  -H "$ADMIN" -H "Content-Type: application/json" \
  -d '{"name":"web1","image":"nginx:alpine"}'
{"id":"81797d278ad0cbe19ec79ab889c4a3a95ba6a4e0193342868fd48ee1018a3cf2","name":"web1","image":"nginx:alpine","state":"running"}
HTTP 201

Cela donne sur docker :
docker ps -a --filter label=adminapi.managed=true
CONTAINER ID   IMAGE          COMMAND                  CREATED         STATUS         PORTS     NAMES
81797d278ad0   nginx:alpine   "/docker-entrypoint.…"   8 seconds ago   Up 7 seconds   80/tcp    web1

# En cas de doublon :
curl -s -w "HTTP %{http_code}" -X POST $API/containers \
  -H "$ADMIN" -H "Content-Type: application/json" \
  -d '{"name":"web1","image":"nginx:alpine"}'
{"detail":"Conflit avec l'état actuel"}
HTTP 409

# Arrêter un conteneur :
curl -s -w "HTTP %{http_code}" -X POST $API/containers/web1/stop -H "$ADMIN"
docker ps -a --filter name=web1
{"id":"81797d278ad0cbe19ec79ab889c4a3a95ba6a4e0193342868fd48ee1018a3cf2","name":"web1","image":"nginx:alpine","state":"exited"}
HTTP 200

docker ps -a --filter name=web1
CONTAINER ID   IMAGE          COMMAND                  CREATED         STATUS                              PORTS     NAMES
81797d278ad0   nginx:alpine   "/docker-entrypoint.…"   2 minutes ago   Exited (0) Less than a second ago             web1

# Conteneur déjà arrêté :
curl -s -w "HTTP %{http_code}" -X POST $API/containers/web1/stop -H "$ADMIN"
{"detail":"Conflit avec l'état actuel"}
HTTP 409

# Démarrer un conteneur :
curl -s -w "HTTP %{http_code}" -X POST $API/containers/web1/start -H "$ADMIN"
{"id":"81797d278ad0cbe19ec79ab889c4a3a95ba6a4e0193342868fd48ee1018a3cf2","name":"web1","image":"nginx:alpine","state":"running"}
HTTP 200

docker ps -a --filter name=web1
CONTAINER ID   IMAGE          COMMAND                  CREATED         STATUS          PORTS     NAMES
81797d278ad0   nginx:alpine   "/docker-entrypoint.…"   6 minutes ago   Up 42 seconds   80/tcp    web1

# Conteneur déjà démarré :
curl -s -w "HTTP %{http_code}" -X POST $API/containers/web1/start -H "$ADMIN"
{"detail":"Conflit avec l'état actuel"}
HTTP 409

# Conteneur non géré par l'api (pas de label adminapi-managed=true
docker run -d --name intrus nginx:alpine
8227475cfe47296683911590001602f200a5125933673fbe0d9b43241e3f62f3

curl -s -w "HTTP %{http_code}" $API/containers/intrus -H "$READER"
{"detail":"Conteneur inconnu ou non géré par l'API"}
HTTP 404

# Supprimer un conteneur :
curl -s -o /dev/null -w "HTTP %{http_code}" -X DELETE $API/containers/web1 -H "$ADMIN"
HTTP 204

docker ps -a --filter label=adminapi.managed=true
CONTAINER ID   IMAGE     COMMAND   CREATED   STATUS    PORTS     NAMES
