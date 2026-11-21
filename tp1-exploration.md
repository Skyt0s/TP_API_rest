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

5. curl -s -X POST $N/virtualization/cluster-types/ -H "$A" \
     -H "Content-Type: application/json" -H "Accept: application/json" \
     -d '{"name": "Docker", "slug": "docker"}'

{"id":1,"url":"http://127.0.0.1:8080/api/virtualization/cluster-types/1/","display_url":"http://127.0.0.1:8080/virtualization/cluster-types/1/","display":"Docker","name":"Docker","slug":"docker","description":"","owner":null,"comments":"","tags":[],"custom_fields":{},"created":"2026-11-21T20:11:05.856191Z","last_updated":"2026-11-21T20:11:05.856210Z","cluster_count":0}

curl -s -X POST $N/virtualization/clusters/ -H "$A" \
     -H "Content-Type: application/json" -H "Accept: application/json" \
     -d '{"name": "docker-local", "type": 1}'

{"id":1,"url":"http://127.0.0.1:8080/api/virtualization/clusters/1/","display_url":"http://127.0.0.1:8080/virtualization/clusters/1/","display":"docker-local","name":"docker-local","type":{"id":1,"url":"http://127.0.0.1:8080/api/virtualization/cluster-types/1/","display":"Docker","name":"Docker","slug":"docker","description":""},"group":null,"status":{"value":"active","label":"Active"},"tenant":null,"scope_type":null,"scope_id":null,"scope":null,"description":"","owner":null,"comments":"","tags":[],"custom_fields":{},"created":"2026-11-21T20:11:22.232257Z","last_updated":"2026-11-21T20:11:22.232275Z","device_count":0,"virtualmachine_count":0,"allocated_vcpus":null,"allocated_memory":null,"allocated_disk":null}
