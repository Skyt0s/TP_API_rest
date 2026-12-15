5. ./verifier.py

== webhook : 7/7 ==
  [ok] préparation : un conteneur géré est créé puis tombe en panne
  [ok] POST /webhooks/alerts répond 401 sans header X-Webhook-Secret
  [ok] POST /webhooks/alerts répond 401 avec un secret faux, sans rien redémarrer
  [ok] POST /webhooks/alerts répond 422 pour un type d'alerte inconnu
  [ok] une alerte valide répond 202 et le conteneur redémarre
  [ok] POST /webhooks/alerts répond 404 pour un conteneur inconnu
  [ok] la même alerte rejouée répond encore 202 (le conteneur tourne déjà)
