import os
import json
import requests
from typing import List
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
from typing import Literal
from app.securite import verifier_token_lecture, verifier_token_ecriture, verifier_secret_webhook
from app.netbox_client import creer_vm, trouver_vm, changer_statut_vm, supprimer_vm
from fastapi.responses import PlainTextResponse

DOCKER_API_URL = os.getenv("DOCKER_API_URL").rstrip("/")
remediations = 0

app = FastAPI(
    title="API d'administration de conteneurs",
    description="Pilote les conteneurs Docker étiquetés adminapi.managed=true et répercute leur état dans NetBox.",
    version="1.0.0"
)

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

class Alerte(BaseModel):
    alert: Literal["container_down"]
    container: str = Field(
        pattern=r"^[a-z][a-z0-9-]{1,30}$",
        examples=["web1"]
    )

R401 = {401: {"description": "Token absent ou inconnu"}}
R403 = {403: {"description": "Token valide mais rôle insuffisant"}}
R404 = {404: {"description": "Conteneur inconnu ou non géré par l'API"}}
R409 = {409: {"description": "Conflit avec l'état actuel"}}

@app.get("/health", summary="Vérifie que l'API répond", tags=["supervision"], operation_id="sante_health_get")
def sante_health_get():
    return {"status": "ok"}

@app.get("/containers", summary="Liste les conteneurs gérés", response_model=List[Conteneur], tags=["conteneurs"], operation_id="lister_containers_get", responses={**R401})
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

@app.get("/containers/{id}", summary="Détail d'un conteneur géré", response_model=Conteneur, tags=["conteneurs"], operation_id="lire_containers__identifiant__get", responses={**R401, **R404})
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

@app.post("/containers", summary="Crée et démarre un conteneur", response_model=Conteneur, status_code=status.HTTP_201_CREATED, tags=["conteneurs"], operation_id="creer_containers_post", responses={**R401, **R403, **R409})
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
        creer_vm(body.name)
    except (RuntimeError, LookupError) as e:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=f"Erreur NetBox : {e}")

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

@app.post( "/containers/{id}/start", summary="Démarre un conteneur arrêté", response_model=Conteneur, tags=["conteneurs"], operation_id="demarrer_containers__identifiant__start_post", responses={**R401, **R403, **R404, **R409})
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

    nom = data.get("Name", "").lstrip("/")
    try:
        vm = trouver_vm(nom)
        if vm:
            changer_statut_vm(vm["id"], "active")
    except (RuntimeError, LookupError) as e:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=f"Erreur NetBox : {e}")

    data = requests.get(f"{DOCKER_API_URL}/containers/{id}/json", timeout=5).json()
    return Conteneur(
        id=data["Id"],
        name=data.get("Name", "").lstrip("/"),
        image=data.get("Config", {}).get("Image", ""),
        state=data.get("State", {}).get("Status", "")
    )

@app.post("/containers/{id}/stop", summary="Arrête un conteneur", response_model=Conteneur, tags=["conteneurs"], operation_id="arreter_containers__identifiant__stop_post", responses={**R401, **R403, **R404, **R409})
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

    nom = data.get("Name", "").lstrip("/")
    try:
        vm = trouver_vm(nom)
        if vm:
            changer_statut_vm(vm["id"], "offline")
    except (RuntimeError, LookupError) as e:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=f"Erreur NetBox : {e}")

    data = requests.get(f"{DOCKER_API_URL}/containers/{id}/json", timeout=5).json()
    return Conteneur(
        id=data["Id"],
        name=data.get("Name", "").lstrip("/"),
        image=data.get("Config", {}).get("Image", ""),
        state=data.get("State", {}).get("Status", "")
    )

@app.delete("/containers/{id}", summary="Supprime un conteneur", status_code=status.HTTP_204_NO_CONTENT, tags=["conteneurs"], operation_id="supprimer_containers__identifiant__delete", responses={**R401, **R403, **R404})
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
    try:
        nom = data.get("Name", "").lstrip("/")
        vm = trouver_vm(nom)
        if vm:
            supprimer_vm(vm["id"])
    except (RuntimeError, LookupError) as e:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=f"Erreur NetBox : {e}")

@app.post("/webhooks/alerts", summary="Reçoit une alerte et redémarre le conteneur visé", status_code=status.HTTP_202_ACCEPTED, tags=["webhooks"], operation_id="recevoir_alerte_webhooks_alerts_post", dependencies=[Depends(verifier_secret_webhook)], responses={401: {"description": "Secret de webhook absent ou faux"}, **R404})
def recevoir_alerte_webhooks_alerts_post(alerte: Alerte):
    try:
        resp = requests.get(f"{DOCKER_API_URL}/containers/{alerte.container}/json", timeout=5)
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
        return {"status": "accepted", "action": "none"}

    try:
        resp_start = requests.post(f"{DOCKER_API_URL}/containers/{alerte.container}/start", timeout=10)
        resp_start.raise_for_status()
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(e))
    global remediations
    remediations += 1

    try:
        vm = trouver_vm(alerte.container)
        if vm:
            changer_statut_vm(vm["id"], "active")
    except (RuntimeError, LookupError) as e:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=f"Erreur NetBox : {e}")

    return {"status": "accepted", "action": "restarted"}

@app.get("/metrics", summary="Métriques au format Prometheus", response_class=PlainTextResponse, tags=["supervision"], operation_id="metriques_metrics_get")
def metriques():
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

    etats = {"running": 0, "exited": 0}
    for c in resp.json():
        etat = c.get("State", "unknown")
        etats[etat] = etats.get(etat, 0) + 1

    lignes = [
        "# HELP adminapi_containers Nombre de conteneurs gérés, par état.",
        "# TYPE adminapi_containers gauge",
        *[f'adminapi_containers{{state="{etat}"}} {n}' for etat, n in sorted(etats.items())],
        "# HELP adminapi_remediations_total Redémarrages déclenchés par une alerte.",
        "# TYPE adminapi_remediations_total counter",
        f"adminapi_remediations_total {remediations}",
    ]
    return "\n".join(lignes) + "\n"
