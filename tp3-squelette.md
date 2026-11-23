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
