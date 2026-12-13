import os
import requests
from dotenv import load_dotenv

load_dotenv()

NETBOX_URL = os.environ.get("NETBOX_URL").rstrip("/")
NETBOX_TOKEN = os.environ.get("NETBOX_TOKEN")
TIMEOUT = 5

def creer_session() -> requests.Session:
    session = requests.Session()
    session.headers.update({
        "Authorization": f"Token {NETBOX_TOKEN}",
        "Accept": "application/json",
        "Content-Type": "application/json",
    })
    return session


session = creer_session()

def trouver_id_cluster(nom: str = "docker-local") -> int:
    try:
        resp = session.get(
            f"{NETBOX_URL}/api/virtualization/clusters/",
            params={"name": nom},
            timeout=TIMEOUT,
        )
        resp.raise_for_status()
    except requests.exceptions.RequestException as e:
        raise RuntimeError(f"Erreur de communication avec NetBox : {e}")

    resultats = resp.json()["results"]
    if not resultats:
        raise LookupError(f"Cluster introuvable dans NetBox : {nom}")

    return resultats[0]["id"]

def creer_vm(nom: str) -> dict:
    id_cluster = trouver_id_cluster()
    try:
        resp = session.post(
            f"{NETBOX_URL}/api/virtualization/virtual-machines/",
            json={"name": nom, "cluster": id_cluster, "status": "active"},
            timeout=TIMEOUT,
        )
        resp.raise_for_status()
    except requests.exceptions.RequestException as e:
        raise RuntimeError(f"Erreur de communication avec NetBox : {e}")
    return resp.json()

def trouver_vm(nom: str) -> dict | None:
    id_cluster = trouver_id_cluster()
    try:
        resp = session.get(
            f"{NETBOX_URL}/api/virtualization/virtual-machines/",
            params={"name": nom, "cluster_id": id_cluster},
            timeout=TIMEOUT,
        )
        resp.raise_for_status()
    except requests.exceptions.RequestException as e:
        raise RuntimeError(f"Erreur de communication avec NetBox : {e}")

    resultats = resp.json()["results"]
    return resultats[0] if resultats else None


def changer_statut_vm(id_vm: int, statut: str) -> dict:
    try:
        resp = session.patch(
            f"{NETBOX_URL}/api/virtualization/virtual-machines/{id_vm}/",
            json={"status": statut},
            timeout=TIMEOUT,
        )
        resp.raise_for_status()
    except requests.exceptions.RequestException as e:
        raise RuntimeError(f"Erreur de communication avec NetBox : {e}")
    return resp.json()

def supprimer_vm(id_vm: int) -> None:
    try:
        resp = session.delete(
            f"{NETBOX_URL}/api/virtualization/virtual-machines/{id_vm}/",
            timeout=TIMEOUT,
        )
        resp.raise_for_status()
    except requests.exceptions.RequestException as e:
        raise RuntimeError(f"Erreur de communication avec NetBox : {e}")
