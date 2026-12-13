import os
import json
import requests
from typing import List
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
from typing import Literal
from dotenv import load_dotenv

load_dotenv()

DOCKER_API_URL = os.getenv("DOCKER_API_URL").rstrip("/")
API_TOKEN_ADMIN = os.getenv("API_TOKEN_ADMIN")
API_TOKEN_READER = os.getenv("API_TOKEN_READER")

app = FastAPI(
    title="API d'administration de conteneurs",
    description="Pilote les conteneurs Docker étiquetés adminapi.managed=true et répercute leur état dans NetBox.",
    version="1.0.0"
)

security = HTTPBearer(auto_error=False)

class Conteneur(BaseModel):
    id: str
    name: str
    image: str
    state: str

class ConteneurACreer(BaseModel):
    name: str = Field(
        pattern=r"^[a-z][a-z0-9-]{1,30}$",
        examples=["web1"]
    )
    image: Literal["nginx:alpine", "redis:alpine", "httpd:alpine"]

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

@app.get("/health", tags=["supervision"], operation_id="sante_health_get")
def sante_health_get():
    return {"status": "ok"}

@app.get("/containers", response_model=List[Conteneur], tags=["conteneurs"], operation_id="lister_containers_get")
def lister_containers_get(role: str = Depends(verifier_token_lecture)):
    filtres = json.dumps({"label": ["adminapi.managed=true"]})

    try:
        resp = requests.get(
            f"{DOCKER_API_URL}/containers/json",
            params={"all": "true", "filters": filtres},
            timeout=5
        )
        resp.raise_for_status()
    except requests.exceptions.RequestException as e:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Erreur de communication avec l'API Docker : {e}"
        )

    conteneurs = []
    for c in resp.json():
        conteneurs.append(
            Conteneur(
                id=c["Id"],
                name=c["Names"][0].lstrip("/") if c.get("Names") else "",
                image=c.get("Image", ""),
                state=c.get("State", "")
            )
        )

    return conteneurs

@app.get("/containers/{id}", response_model=Conteneur, tags=["conteneurs"], operation_id="lire_containers__identifiant__get")
def lire_containers_get(id: str, role: str = Depends(verifier_token_lecture)):
    try:
        resp = requests.get(
            f"{DOCKER_API_URL}/containers/{id}/json",
            timeout=5
        )
        if resp.status_code == 404:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Conteneur inconnu ou non géré par l'API"
            )
        resp.raise_for_status()
    except requests.exceptions.RequestException as e:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Erreur de communication avec l'API Docker : {e}"
        )

    data = resp.json()

    labels = data.get("Config", {}).get("Labels") or {}
    if labels.get("adminapi.managed") != "true":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conteneur inconnu ou non géré par l'API"
        )

    return Conteneur(
        id=data["Id"],
        name=data.get("Name", "").lstrip("/"),
        image=data.get("Config", {}).get("Image", ""),
        state=data.get("State", {}).get("Status", "")
    )

@app.post("/containers", response_model=Conteneur, status_code=status.HTTP_201_CREATED, tags=["conteneurs"], operation_id="creer_containers_post")
def creer_containers_post(body: ConteneurACreer, role: str = Depends(verifier_token_ecriture)):
    payload = {
        "Image": body.image,
        "Labels": {"adminapi.managed": "true"}
    }
    try:
        resp = requests.post(
            f"{DOCKER_API_URL}/containers/create",
            params={"name": body.name},
            json=payload,
            timeout=5
        )
        if resp.status_code == 409:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Conflit avec l'état actuel"
            )
        resp.raise_for_status()
    except HTTPException:
        raise
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(e))

    container_id = resp.json()["Id"]

    try:
        resp_start = requests.post(
            f"{DOCKER_API_URL}/containers/{container_id}/start",
            timeout=5
        )
        resp_start.raise_for_status()
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(e))

    try:
        resp_inspect = requests.get(
            f"{DOCKER_API_URL}/containers/{container_id}/json",
            timeout=5
        )
        resp_inspect.raise_for_status()
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(e))

    data = resp_inspect.json()
    return Conteneur(
        id=data["Id"],
        name=data.get("Name", "").lstrip("/"),
        image=data.get("Config", {}).get("Image", ""),
        state=data.get("State", {}).get("Status", "")
    )

@app.post( "/containers/{id}/start", response_model=Conteneur, tags=["conteneurs"], operation_id="demarrer_containers__identifiant__start_post")
def demarrer_containers_start(id: str, role: str = Depends(verifier_token_ecriture)):
    try:
        resp = requests.get(f"{DOCKER_API_URL}/containers/{id}/json", timeout=5)
        if resp.status_code == 404:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conteneur inconnu ou non géré par l'API")
        resp.raise_for_status()
    except HTTPException:
        raise
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(e))

    data = resp.json()
    labels = data.get("Config", {}).get("Labels") or {}
    if labels.get("adminapi.managed") != "true":
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conteneur inconnu ou non géré par l'API")

    if data.get("State", {}).get("Status") == "running":
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Conflit avec l'état actuel")

    try:
        resp_start = requests.post(f"{DOCKER_API_URL}/containers/{id}/start", timeout=10)
        resp_start.raise_for_status()
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(e))

    data = requests.get(f"{DOCKER_API_URL}/containers/{id}/json", timeout=5).json()
    return Conteneur(
        id=data["Id"],
        name=data.get("Name", "").lstrip("/"),
        image=data.get("Config", {}).get("Image", ""),
        state=data.get("State", {}).get("Status", "")
    )

@app.post("/containers/{id}/stop", response_model=Conteneur, tags=["conteneurs"], operation_id="arreter_containers__identifiant__stop_post")
def arreter_containers_stop(id: str, role: str = Depends(verifier_token_ecriture)):
    try:
        resp = requests.get(f"{DOCKER_API_URL}/containers/{id}/json", timeout=5)
        if resp.status_code == 404:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conteneur inconnu ou non géré par l'API")
        resp.raise_for_status()
    except HTTPException:
        raise
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(e))

    data = resp.json()
    labels = data.get("Config", {}).get("Labels") or {}
    if labels.get("adminapi.managed") != "true":
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conteneur inconnu ou non géré par l'API")

    if data.get("State", {}).get("Status") != "running":
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Conflit avec l'état actuel")

    try:
        resp_stop = requests.post(f"{DOCKER_API_URL}/containers/{id}/stop", timeout=10)
        resp_stop.raise_for_status()
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(e))

    data = requests.get(f"{DOCKER_API_URL}/containers/{id}/json", timeout=5).json()
    return Conteneur(
        id=data["Id"],
        name=data.get("Name", "").lstrip("/"),
        image=data.get("Config", {}).get("Image", ""),
        state=data.get("State", {}).get("Status", "")
    )

@app.delete("/containers/{id}", status_code=status.HTTP_204_NO_CONTENT, tags=["conteneurs"], operation_id="supprimer_containers__identifiant__delete")
def supprimer_containers_delete(id: str, role: str = Depends(verifier_token_ecriture)):
    try:
        resp = requests.get(f"{DOCKER_API_URL}/containers/{id}/json", timeout=5)
        if resp.status_code == 404:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conteneur inconnu ou non géré par l'API")
        resp.raise_for_status()
    except HTTPException:
        raise
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(e))

    data = resp.json()
    labels = data.get("Config", {}).get("Labels") or {}
    if labels.get("adminapi.managed") != "true":
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conteneur inconnu ou non géré par l'API")

    try:
        resp_del = requests.delete(
            f"{DOCKER_API_URL}/containers/{id}",
            params={"force": "true"},
            timeout=10
        )
        resp_del.raise_for_status()
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(e))
