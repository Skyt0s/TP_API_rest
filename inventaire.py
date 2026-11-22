#!/usr/bin/env python3

import os
import sys
import requests
import json
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()
DOCKER_API_URL = os.getenv("DOCKER_API_URL", "").rstrip("/")
NETBOX_URL = os.getenv("NETBOX_URL", "").rstrip("/")
NETBOX_TOKEN = os.getenv("NETBOX_TOKEN")

if not DOCKER_API_URL or not NETBOX_URL or not NETBOX_TOKEN:
    print("Erreur : Variables manquantes dans le fichier .env (DOCKER_API_URL, NETBOX_URL ou NETBOX_TOKEN).", file=sys.stderr)
    sys.exit(1)

donnees = {
    "date": datetime.now().isoformat(),
    "conteneurs": [],
    "netbox": {}
}

try:
    with requests.Session() as session:
        try:
            get_inventaire = session.get(
                f"{DOCKER_API_URL}/containers/json",
                params={"all": "true"},
                timeout=5
            )
            get_inventaire.raise_for_status()
            inventaire = get_inventaire.json()

            for c in inventaire:
                c_id = c["Id"]
                c_nom = c["Names"][0].lstrip("/")

                get_stats = session.get(
                    f"{DOCKER_API_URL}/containers/{c_id}/stats",
                    params={"stream": "false"},
                    timeout=10
                )
                get_stats.raise_for_status()
                stats = get_stats.json()

                mem_usage = stats["memory_stats"].get("usage", 0)
                cache = stats["memory_stats"].get("stats", {}).get("cache", 0)
                mem_reelle_octets = mem_usage - cache
                mem_mo = mem_reelle_octets / (1024 * 1024)

                cpu_stats = stats["cpu_stats"]
                precpu_stats = stats["precpu_stats"]
                cpu_delta = cpu_stats["cpu_usage"]["total_usage"] - precpu_stats["cpu_usage"]["total_usage"]
                system_delta = cpu_stats.get("system_cpu_usage", 0) - precpu_stats.get("system_cpu_usage", 0)

                online_cpus = cpu_stats.get("online_cpus") or len(cpu_stats["cpu_usage"].get("percpu_usage", [1]))

                if system_delta > 0 and cpu_delta > 0:
                    cpu_percent = (cpu_delta / system_delta) * online_cpus * 100.0
                else:
                    cpu_percent = 0.0

                donnees["conteneurs"].append({
                    "nom": c_nom,
                    "image": c["Image"],
                    "etat": c["State"],
                    "cpu": cpu_percent,
                    "memoire_mo": mem_mo
                })
                
        except requests.exceptions.RequestException as e:
            print(f"Docker injoignable sur : {DOCKER_API_URL}\n{e}", file=sys.stderr)
            sys.exit(1)

        try:
            session.headers.update({
                "Authorization": f"Token {NETBOX_TOKEN}",
                "Accept": "application/json"
            })

            get_status = session.get(f"{NETBOX_URL}/api/status/", timeout=5)
            get_status.raise_for_status()
            netbox_version = get_status.json().get("netbox-version")

            url_page = f"{NETBOX_URL}/api/core/object-types/?limit=50"
            total_object_types = 0

            while url_page:
                get_types = session.get(url_page, timeout=5)
                get_types.raise_for_status()
                page_data = get_types.json()

                total_object_types += len(page_data.get("results", []))
                url_page = page_data.get("next")

            donnees["netbox"] = {
                "version": netbox_version,
                "nombre_types_objets": total_object_types
            }
            
        except requests.exceptions.RequestException as e:
            print(f"Netbox injoignable sur : {NETBOX_URL}\n{e}", file=sys.stderr)
            sys.exit(1)

    with open("inventaire.json", "w", encoding="utf-8") as f:
        json.dump(donnees, f, indent=4, ensure_ascii=False)

    print(json.dumps(donnees, indent=4, ensure_ascii=False))

except OSError as e:
    print(f"Impossible d'écrire le fichier inventaire.json : {e}", file=sys.stderr)
    sys.exit(1)
