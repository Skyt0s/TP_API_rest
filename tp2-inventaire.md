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

3. 
