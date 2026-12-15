import os
import secrets
from fastapi import Depends, HTTPException, status, Header
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv

load_dotenv()

API_TOKEN_ADMIN = os.getenv("API_TOKEN_ADMIN")
API_TOKEN_READER = os.getenv("API_TOKEN_READER")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET")

security = HTTPBearer(auto_error=False)

def verifier_token_lecture(credentials: HTTPAuthorizationCredentials = Depends(security)) -> str:
    if not credentials or credentials.scheme != "Bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token absent ou invalide"
        )
    token = credentials.credentials
    if not token or token not in (API_TOKEN_ADMIN, API_TOKEN_READER):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inconnu"
        )
    return "admin" if token == API_TOKEN_ADMIN else "lecteur"

def verifier_token_ecriture(role: str = Depends(verifier_token_lecture)) -> str:
    if role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Token valide mais rôle insuffisant"
        )
    return role

def verifier_secret_webhook(x_webhook_secret: str | None = Header(default=None)) -> None:
    if not x_webhook_secret or not secrets.compare_digest(x_webhook_secret, WEBHOOK_SECRET):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Secret de webhook absent ou faux"
        )
