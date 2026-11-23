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
