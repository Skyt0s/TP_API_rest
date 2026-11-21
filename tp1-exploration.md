1. docker run -d --name web1 --label adminapi.managed=true nginx:alpine
docker run -d --name intrus nginx:alpine
2. D=http://127.0.0.1:2375

Version : curl -s $D/version
Lister les conteneurs : curl -s "$D/containers/json"
Lister les labels : curl -sg "$D/containers/json?filters={\"label\":[\"adminapi.managed=true\"]}"
Détails de web1 : curl -s "$D/containers/web1/json"

3. curl -sX POST -w "%{http_code}" "$D/containers/web1/stop"
204 si réussite
304 si déjà arrêté
404 si le conteneur n'existe pas

4. N=http://127.0.0.1:8080/api

curl -s -X POST $N/users/tokens/provision/ \
     -H "Content-Type: application/json" -H "Accept: application/json" \
     -d '{"username": "admin", "password": "admin"}'

export NETBOX_TOKEN="nbt_xxxxxxxxxxxx.yyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyy"
A="Authorization: Bearer $NETBOX_TOKEN"
