import os
import requests
from dotenv import load_dotenv

load_dotenv()

NETBOX_URL = os.environ.get("NETBOX_URL").rstrip("/")
NETBOX_TOKEN = os.environ.get("NETBOX_TOKEN")

def creer_session() -> requests.Session:
    session = requests.Session()
    session.headers.update({
        "Authorization": f"Token {NETBOX_TOKEN}",
        "Accept": "application/json",
        "Content-Type": "application/json",
    })
    return session


session = creer_session()
