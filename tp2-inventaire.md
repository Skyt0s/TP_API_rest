1. apt install python3.13-venv
python3 -m venv venv
source venv/bin/activate
pip install requests
pip freeze > requirements.txt

2. python3 ./inventaire.py

Nom : web1 | Image : nginx:alpine | État : exited
Nom : intrus | Image : nginx:alpine | État : exited
Nom : apirest-docker-api-1 | Image : tecnativa/docker-socket-proxy:v0.4.2 | État : running
Nom : apirest-netbox-1 | Image : netboxcommunity/netbox:v4.7-5.1.1 | État : running
Nom : apirest-netbox-postgres-1 | Image : postgres:17-alpine | État : running
Nom : apirest-netbox-redis-1 | Image : valkey/valkey:8-alpine | État : running
Nom : eager_nash | Image : hello-world | État : exited

3. ./inventaire.py 
Conteneur : web1            | CPU :   0.00 % | Mémoire :    0.00 Mo
Conteneur : intrus          | CPU :   0.00 % | Mémoire :    0.00 Mo
Conteneur : apirest-docker-api-1 | CPU :   0.00 % | Mémoire :   27.80 Mo
Conteneur : apirest-netbox-1 | CPU :   0.00 % | Mémoire : 1651.02 Mo
Conteneur : apirest-netbox-postgres-1 | CPU :   0.00 % | Mémoire :   70.71 Mo
Conteneur : apirest-netbox-redis-1 | CPU :   0.34 % | Mémoire :   18.12 Mo
Conteneur : eager_nash      | CPU :   0.00 % | Mémoire :    0.00 Mo

4.  ./inventaire.py 
{
    "date": "2026-11-22T17:30:48.829130",
    "conteneurs": [
        {
            "nom": "web1",
            "image": "nginx:alpine",
            "etat": "exited",
            "cpu": 0.0,
            "memoire_mo": 0.0
        },
        {
            "nom": "intrus",
            "image": "nginx:alpine",
            "etat": "exited",
            "cpu": 0.0,
            "memoire_mo": 0.0
        },
        {
            "nom": "apirest-docker-api-1",
            "image": "tecnativa/docker-socket-proxy:v0.4.2",
            "etat": "running",
            "cpu": 0.0,
            "memoire_mo": 27.8046875
        },
        {
            "nom": "apirest-netbox-1",
            "image": "netboxcommunity/netbox:v4.7-5.1.1",
            "etat": "running",
            "cpu": 0.006600000000000001,
            "memoire_mo": 1652.98828125
        },
        {
            "nom": "apirest-netbox-postgres-1",
            "image": "postgres:17-alpine",
            "etat": "running",
            "cpu": 1.5357,
            "memoire_mo": 70.70703125
        },
        {
            "nom": "apirest-netbox-redis-1",
            "image": "valkey/valkey:8-alpine",
            "etat": "running",
            "cpu": 0.4512244897959184,
            "memoire_mo": 18.1171875
        },
        {
            "nom": "eager_nash",
            "image": "hello-world",
            "etat": "exited",
            "cpu": 0.0,
            "memoire_mo": 0.0
        }
    ]
}

5. ./inventaire.py 
{
    "date": "2026-11-22T17:51:06.760945",
    "conteneurs": [
        {
            "nom": "web1",
            "image": "nginx:alpine",
            "etat": "exited",
            "cpu": 0.0,
            "memoire_mo": 0.0
        },
        {
            "nom": "intrus",
            "image": "nginx:alpine",
            "etat": "exited",
            "cpu": 0.0,
            "memoire_mo": 0.0
        },
        {
            "nom": "apirest-docker-api-1",
            "image": "tecnativa/docker-socket-proxy:v0.4.2",
            "etat": "running",
            "cpu": 0.0,
            "memoire_mo": 27.8046875
        },
        {
            "nom": "apirest-netbox-1",
            "image": "netboxcommunity/netbox:v4.7-5.1.1",
            "etat": "running",
            "cpu": 0.007676767676767676,
            "memoire_mo": 1654.35546875
        },
        {
            "nom": "apirest-netbox-postgres-1",
            "image": "postgres:17-alpine",
            "etat": "running",
            "cpu": 0.0,
            "memoire_mo": 70.7109375
        },
        {
            "nom": "apirest-netbox-redis-1",
            "image": "valkey/valkey:8-alpine",
            "etat": "running",
            "cpu": 0.5122222222222222,
            "memoire_mo": 18.1171875
        },
        {
            "nom": "eager_nash",
            "image": "hello-world",
            "etat": "exited",
            "cpu": 0.0,
            "memoire_mo": 0.0
        }
    ],
    "netbox": {
        "version": "4.7.3",
        "nombre_types_objets": 163
    }
}

6. docker compose stop docker-api
[+] stop 1/1
 ✔ Container apirest-docker-api-1 Stopped                                                                                                                                                                                                                                 0.4s

./inventaire.py 
Docker injoignable sur : http://127.0.0.1:2375
HTTPConnectionPool(host='127.0.0.1', port=2375): Max retries exceeded with url: /containers/json?all=true (Caused by NewConnectionError("HTTPConnection(host='127.0.0.1', port=2375): Failed to establish a new connection: [Errno 111] Connection refused"))

echo $?
1

docker compose start docker-api
[+] start 1/1
 ✔ Container apirest-docker-api-1 Started   
