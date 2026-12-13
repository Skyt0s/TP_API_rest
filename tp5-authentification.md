1. On génère le token netbox à l'aide de :
curl -s -X POST $N/users/tokens/provision/ \
     -H "Content-Type: application/json" -H "Accept: application/json" \
     -d '{"username": "admin", "password": "admin"}'

Et les clé pour notre API avec :
python -c "import secrets; print(secrets.token_urlsafe(32))"

2. Pour le token admin par exemple : API_TOKEN_ADMIN = os.getenv("API_TOKEN_ADMIN")

3. Séparation des fonctions verifier_token_lecture et verifier_token_ecriture dans app/securite.py

4. Séparation déjà implémentée , oups un peu trop préventif
