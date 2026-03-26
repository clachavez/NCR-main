import requests
import os
from dotenv import load_dotenv

load_dotenv('cred.env')  # Carga las variables del cred.env

def get_token():
    url = "http://20.226.77.115/api/login"
    usuario = os.getenv("API_USUARIO")
    password = os.getenv("API_PASSWORD")

    payload = {
        "usuario": usuario,
        "password": password
    }
    response = requests.post(url, json=payload)
    if response.status_code == 200:
        return response.json().get("token")
    else:
        raise Exception(f"Error de login: {response.text}")
