#!/usr/bin/python3

import requests

D="http://127.0.0.1:2375"

with requests.Session() as session:
    get_inventaire = session.get(
        f"{D}/containers/json",
        params={"all": "true"},
        timeout=5
    )
    get_inventaire.raise_for_status()
    inventaire = get_inventaire.json()

    for c in inventaire:
        c_id = c["Id"]
        c_nom = c["Names"][0].lstrip("/")

        get_stats = session.get(
            f"{D}/containers/{c_id}/stats",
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

        print(f"Conteneur : {c_nom:<15} | CPU : {cpu_percent:6.2f} % | Mémoire : {mem_mo:7.2f} Mo")
