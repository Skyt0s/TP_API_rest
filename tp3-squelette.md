1. pip install fastapi uvicorn python-dotenv
pip freeze > requirements.txt
mkdir app
touch app/__init__.py
touch app/main.py

2. uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 --env-file .env
INFO:     Will watch for changes in these directories: ['/home/skytos/ESGI/M1/API_REST/TP_API_rest']
INFO:     Loading environment from '.env'
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [1463128] using StatReload
INFO:     Started server process [1463130]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     192.168.47.1:51145 - "GET / HTTP/1.1" 404 Not Found
INFO:     192.168.47.1:51145 - "GET /favicon.ico HTTP/1.1" 404 Not Found
INFO:     192.168.47.1:57944 - "GET /docs HTTP/1.1" 200 OK
INFO:     192.168.47.1:57944 - "GET /openapi.json HTTP/1.1" 200 OK

3. uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 --env-file .env

curl -i -H "Authorization: Bearer <TOKEN>" http://127.0.0.1:8000/containers
HTTP/1.1 200 OK
date: Sun, 22 Nov 2026 23:56:27 GMT
server: uvicorn
content-length: 77
content-type: application/json

[{"id":"e45340998559","name":"web1","image":"nginx:alpine","state":"exited"}]

4. curl -i -H "Authorization: Bearer <TOKEN>" http://127.0.0.1:8000/containers/e45340998559
HTTP/1.1 200 OK
date: Mon, 23 Nov 2026 00:10:26 GMT
server: uvicorn
content-length: 75
content-type: application/json

{"id":"e45340998559","name":"web1","image":"nginx:alpine","state":"exited"

5. Déjà fait

6. Seul problème corrigé, l'id de docker était tronqué

7.  docker compose up -d --build api
[+] Building 57.1s (12/12) FINISHED                                                                                                                                                                                                                                           
 => [internal] load local bake definitions                                                                                                                                                                                                                               0.0s
 => => reading from stdin 522B                                                                                                                                                                                                                                           0.0s
 => [internal] load build definition from dockerfile                                                                                                                                                                                                                     0.0s
 => => transferring dockerfile: 253B                                                                                                                                                                                                                                     0.0s
 => [internal] load metadata for docker.io/library/python:3.13-slim                                                                                                                                                                                                     16.9s
 => [internal] load .dockerignore                                                                                                                                                                                                                                        0.0s
 => => transferring context: 2B                                                                                                                                                                                                                                          0.0s
 => [1/5] FROM docker.io/library/python:3.13-slim@sha256:e48f59cdba69a3cbd9ed2cf0f348d90d45a8d350d98134cf1070bc106ee9ed90                                                                                                                                               13.2s
 => => resolve docker.io/library/python:3.13-slim@sha256:e48f59cdba69a3cbd9ed2cf0f348d90d45a8d350d98134cf1070bc106ee9ed90                                                                                                                                                0.0s
 => => sha256:f7a79299dedd5c817d47e3f61cf6eecae73b92cb193a1ef52180a46b0161c50a 248B / 248B                                                                                                                                                                               0.3s
 => => sha256:0069ea31add00b9f63dbb3f0bcee44990654c5e2c17ccfeaeae47e74edf44498 1.29MB / 1.29MB                                                                                                                                                                           3.2s
 => => sha256:faa890a31e98e11bc3138d9549c86441024fdb24bd555bb0bca17dc9a6c5b565 11.92MB / 11.92MB                                                                                                                                                                         3.0s
 => => sha256:37fb86c2a767b88d500c6872195f88078f64765fe0d2f9cc375cc2efbd4c0a41 29.86MB / 29.86MB                                                                                                                                                                         9.4s
 => => extracting sha256:37fb86c2a767b88d500c6872195f88078f64765fe0d2f9cc375cc2efbd4c0a41                                                                                                                                                                                2.0s
 => => extracting sha256:0069ea31add00b9f63dbb3f0bcee44990654c5e2c17ccfeaeae47e74edf44498                                                                                                                                                                                0.3s
 => => extracting sha256:faa890a31e98e11bc3138d9549c86441024fdb24bd555bb0bca17dc9a6c5b565                                                                                                                                                                                1.4s
 => => extracting sha256:f7a79299dedd5c817d47e3f61cf6eecae73b92cb193a1ef52180a46b0161c50a                                                                                                                                                                                0.0s
 => [internal] load build context                                                                                                                                                                                                                                        0.0s
 => => transferring context: 10.20kB                                                                                                                                                                                                                                     0.0s
 => [2/5] WORKDIR /code                                                                                                                                                                                                                                                  0.4s
 => [3/5] COPY requirements.txt .                                                                                                                                                                                                                                        0.0s
 => [4/5] RUN pip install --no-cache-dir -r requirements.txt                                                                                                                                                                                                            19.7s
 => [5/5] COPY app ./app                                                                                                                                                                                                                                                 0.1s 
 => exporting to image                                                                                                                                                                                                                                                   6.2s 
 => => exporting layers                                                                                                                                                                                                                                                  1.9s 
 => => exporting manifest sha256:a55e3064cc5be9d98e7ac4e9ee856e6473db81604a898baeaab52cd0c93fe61a                                                                                                                                                                        0.0s 
 => => exporting config sha256:a76a999572201a8ce5930073419ee29817baddf84b50b9853a8fd8e22bf486b7                                                                                                                                                                          0.0s 
 => => exporting attestation manifest sha256:12ed053d05139221ee4a6eeef5cd94bea9028b20f51c709be89fa057b2b302d6                                                                                                                                                            0.0s 
 => => exporting manifest list sha256:034e99e4a894fd1d2c7cf70855d984008fbe47cebb35662ef6d5cba3be02aec2                                                                                                                                                                   0.0s
 => => naming to docker.io/library/apirest-api:latest                                                                                                                                                                                                                    0.0s
 => => unpacking to docker.io/library/apirest-api:latest                                                                                                                                                                                                                 4.2s
 => resolving provenance for metadata file                                                                                                                                                                                                                               0.2s
[+] up 3/3
 ✔ Image apirest-api              Built                                                                                                                                                                                                                                  57.2s
 ✔ Container apirest-docker-api-1 Running                                                                                                                                                                                                                                 0.0s
 ✔ Container apirest-api-1        Started                                                                                                                                                                                                                                 0.8s

./verifier.py 
== lecture : 7/7 ==
  [ok] GET /health répond 200 et {"status": "ok"}
  [ok] GET /containers répond 200 avec une liste JSON
  [ok] la liste contient le conteneur étiqueté, avec id, name, image et state
  [ok] la liste ne montre pas les conteneurs sans label
  [ok] GET /containers/{id} répond 200 avec le bon conteneur
  [ok] GET /containers/{id} répond 404 pour un identifiant inconnu
  [ok] GET /containers/{id} répond 404 pour un conteneur sans label
