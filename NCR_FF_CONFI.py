import pyodbc
import json
from datetime import datetime

# Configuración conexión SQL Server
conn = pyodbc.connect(
    'Driver={SQL Server};Server=172.200.10.211;Database=CLASS_UA;UID=classsql;PWD=*Pa55w0rd*2014$$;'
)
cursor = conn.cursor()

# Leer JSON generado
json_path = r'JSON\Anexado.json'
with open(json_path, 'r', encoding='utf-8') as f:
    todos_los_json = json.load(f)

# Iniciar NCRSEC manual
ncrsec_counter = 296

# Mostrar resumen
print("Resumen de registros que se van a insertar:")
for item in todos_los_json:
    ncrpex = item.get("dEst") + "-" + item.get("dPunExp")
    dnumdoc = item.get("dNumDoc", "")
    fecha_str = item["gCamDEAsoc"][0].get("dFecEmiDI", "")
    print(f"NCRPEX: {ncrpex} | NCRSEC: {ncrsec_counter} | NCRUNC (dNumDoc): {dnumdoc} | Fecha: {fecha_str}")
    ncrsec_counter += 1

# Confirmación
confirm = input("\n¿Deseas proceder con la inserción? (s/n): ").strip().lower()
if confirm != 's':
    print("❌ Inserción cancelada por el usuario.")
    conn.close()
    exit()

# Reiniciar contador para la inserción
ncrsec_counter = 296

for item in todos_los_json:
    ncrpex = item.get("dEst") + "-" + item.get("dPunExp")
    dnumdoc = item.get("dNumDoc", "")

    # NCRSEC manual
    ncrsec = ncrsec_counter
    ncrsec_counter += 1

    # Fecha segura
    fecha_str = item["gCamDEAsoc"][0].get("dFecEmiDI", "")
    try:
        fecha_sql = datetime.strptime(fecha_str, "%Y-%m-%d") if fecha_str else None
    except ValueError:
        print(f"❌ Fecha inválida en registro {dnumdoc}: {fecha_str}. Se insertará NULL")
        fecha_sql = None

    # Insertar en SQL Server
    cursor.execute("""
        INSERT INTO Nota_de_Credito (
            NCRPEX, NCRSEC, NCRUNC, NCRJFR, NCRJSO, NCRFEC
        ) VALUES (?, ?, ?, ?, ?, ?)
    """,
    ncrpex,
    ncrsec,
    dnumdoc,
    json.dumps(item["gCamItem"], ensure_ascii=False),
    json.dumps(item, ensure_ascii=False),
    fecha_sql
    )

conn.commit()
conn.close()
print(f"✅ Inserción finalizada desde NCRSEC {ncrsec_counter-1}.")
