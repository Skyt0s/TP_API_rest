import requests

with requests.Session() as session:
    inventaire = session.get(
        "http://127.0.0.1:2375/containers/json",
        params={"all": "true"},
        timeout=5
    )
    inventaire.raise_for_status()

    for c in inventaire.json():
        nom = c["Names"][0].lstrip("/")
        print(f"Nom : {nom} | Image : {c['Image']} | État : {c['State']}")
