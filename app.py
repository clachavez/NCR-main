from flask import Flask, request, jsonify
from flask_cors import CORS
from login import get_token
from process_excel import process_excel
from send_json import send_json
from ncr_pipeline import ejecutar_proceso_completo
import json

app = Flask(__name__)
CORS(app, origins=["http://localhost:3000"], methods=["GET", "POST"], allow_headers=["Content-Type", "Authorization"])
# Desactivar ordenamiento alfabético de claves en JSON
app.config['JSON_SORT_KEYS'] = False
stored_token = None

@app.route('/autologin', methods=['GET'])
def autologin():
    try:
        global stored_token
        stored_token = get_token()
        return jsonify({"token": stored_token})
    except Exception as e:
        return jsonify({"error": str(e)}), 401

@app.route('/upload_excel', methods=['POST'])
def upload_excel():
    file = request.files['file']
    json_data = process_excel(file)
    # Retornar JSON sin reordenar claves
    from flask import Response
    return Response(json.dumps(json_data, ensure_ascii=False), mimetype='application/json')

@app.route('/send_json', methods=['POST'])
def send_json_route():
    json_data = request.json
    if not stored_token:
        return jsonify({"error": "No token disponible. Inicie sesión primero."}), 403
    status, response = send_json(stored_token, json_data)
    return jsonify({"status": status, "response": response})

@app.route("/api/procesar-ncr", methods=["POST"])
def procesar_ncr():

    try:
        data = request.json

        jsounc_values = data["uncs"]
        punto_exp = data["puntoExpedicion"]

        print("UNC recibidos:", jsounc_values)
        print("Punto Expedición:", punto_exp)

        # 🔥 Ejecuta TODO el flujo automático
        ejecutar_proceso_completo(jsounc_values, punto_exp)

        return jsonify({
            "ok": True,
            "mensaje": "Proceso NCR ejecutado correctamente"
        })

    except Exception as e:
        print("ERROR:", str(e))
        return jsonify({
            "ok": False,
            "error": str(e)
        }), 500

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=8888)
