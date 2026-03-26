import os
import json
import re
import shutil

def anexar_json(input_folder='JSON'):
    print("=== Anexando JSONs generados ===")

    output_filename = 'Anexado.json'
    output_folder = os.path.join(input_folder, 'Generados')

    # Crear carpeta Generados si no existe
    os.makedirs(output_folder, exist_ok=True)

    all_jsons = []

    json_files = [
        f for f in os.listdir(input_folder)
        if f.endswith('.json') and f != output_filename
    ]

    if not json_files:
        print("No hay JSONs para anexar.")
        return

    json_files_sorted = sorted(
        json_files,
        key=lambda x: int(re.search(r'\d+', x).group())
    )

    for filename in json_files_sorted:
        file_path = os.path.join(input_folder, filename)

        with open(file_path, 'r', encoding='utf-8') as json_file:
            try:
                data = json.load(json_file)
                all_jsons.append(data)
            except json.JSONDecodeError as e:
                print(f"Error en {filename}: {e}")
                continue

    output_path = os.path.join(input_folder, output_filename)

    with open(output_path, 'w', encoding='utf-8') as all_json_file:
        json.dump(all_jsons, all_json_file, ensure_ascii=False, indent=4)

    print(f"Archivo generado: {output_path}")

    # Mover procesados
    for filename in json_files_sorted:
        shutil.move(
            os.path.join(input_folder, filename),
            os.path.join(output_folder, filename)
        )

    print("JSONs movidos a /Generados")