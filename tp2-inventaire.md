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

4. 
