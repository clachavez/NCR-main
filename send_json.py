import requests

def send_json(token, json_data):
    url = "http://20.226.77.115/api/receive_invoices"# URL de prueba
   #url = "http://4.228.82.204/api/receive_invoices" # URL producción
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    response = requests.post(url, json=json_data, headers=headers)
    return response.status_code, response.text
