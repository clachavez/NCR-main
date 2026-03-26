import pandas as pd
import pyodbc
import json
import os
from datetime import datetime
import unicodedata

def safe_split(value, sep, index):
    try:
        part = value.split(sep)[index]
        if index < 2:  # establecimiento o punto de expedición
            return part.zfill(3)
        else:  # número de documento
            return part.zfill(7)  # asegura mínimo 7 dígitos
    except:
        return ""


# Conexión a la base de datos
connection_string = 'Driver={SQL Server};Server=172.200.10.211;Database=CLASS_UA;UID=classsql;PWD=*Pa55w0rd*2014$$;'
conn = pyodbc.connect(connection_string)
cursor = conn.cursor()

# Variables iniciales
dEst = "001"
dPunExp = "007"
fecha_hora_actual = datetime.now()

# Leer el archivo Excel
excel_path = r'C:\Users\clara.chavez\OneDrive - americana.edu.py\Escritorio\NCR - copia\NCR-main\ListaNCR (1).xlsx'
data = pd.read_excel(excel_path)

# Normalizar nombres de columnas
data.columns = [
    unicodedata.normalize('NFKD', col.strip().replace(" ", "_")).encode('ascii', errors='ignore').decode('utf-8').lower()
    for col in data.columns
]


# Lista para acumular todos los JSON
todos_los_json = []

for index, row in data.iterrows():
    try:
        ncrpex = f"{dEst}-{dPunExp}"
        factura_referida = str(row.get("facturareferida", ""))
        refest = safe_split(factura_referida, "-", 0)
        refpex = safe_split(factura_referida, "-", 1)
        refnum = safe_split(factura_referida, "-", 2).zfill(7)

        cursor.execute("SELECT MAX(NCRSEC) FROM Nota_de_Credito WHERE NCRPEX = ?", ncrpex)
        last_NCRSEC = cursor.fetchone()[0]
        last_NCRSEC = 1 if last_NCRSEC is None else last_NCRSEC + 1

        # Fecha factura: intentar formato explícito YYYY-MM-DD, luego fallback
        raw_fecha = row.get("fechafactura", None)
        if pd.notna(raw_fecha) and isinstance(raw_fecha, str):
            fecha_factura = pd.to_datetime(raw_fecha, format="%Y-%m-%d", errors='coerce')
            if pd.isnull(fecha_factura):
                fecha_factura = pd.to_datetime(raw_fecha, dayfirst=False, errors='coerce')
        else:
            fecha_factura = pd.to_datetime(raw_fecha, dayfirst=False, errors='coerce')

        if pd.isnull(fecha_factura):
            fecha_factura = fecha_hora_actual

        # Documento limpio (str vacío si es NaN)
        valor = row.get("documento", "")
        if pd.notna(valor):
            dNumIDRec = str(int(valor))
        else:
         dNumIDRec = ""

          
        ruc_val = row.get("ruc","")
        if pd.notna(ruc_val):
            dRucRec = str(int( ruc_val))
        else:
            dRucRec = ""

        # Dígito verificador 
        digitoverificador_raw = row.get("digitoverificador")
        if pd.isna(digitoverificador_raw) or digitoverificador_raw == '':
            dDVRec_val = ''
        else:
            dDVRec_val = int(digitoverificador_raw)

        # NumeroNotaCredito para dNumDoc
        dnumdoc_val = row.get("numeronotacredito")
        if pd.isna(dnumdoc_val):
            dnumdoc_val = ""
        else:
            dnumdoc_val = str(int(dnumdoc_val)).strip()  

        if dNumIDRec:
             iNatRec = 2
        elif dRucRec:
            iNatRec = 1
        else:
            iNatRec = 0

        timbrado_raw = row.get("timbradofactura", "")
        if pd.isna(timbrado_raw) or timbrado_raw == "":
            dNTimDI_val = ""
        else:
            dNTimDI_val = str(int(timbrado_raw))


        nuevo_json = {
            "iTiDE": 5,
            "dEst": dEst,
            "dPunExp": dPunExp,
            "dNumDoc": dnumdoc_val,
            "dFeEmiDE": fecha_hora_actual.strftime("%Y-%m-%d %H:%M:%S"),
            "iTImp": 1,
            "cMoneOpe": "PYG",
            "dCondTiCam": None,
            "dTiCam": None,
            "gDatRec": {
                "iNatRec": iNatRec,
                "iTiOpe": 2,
                "iTipIDRec": 1,
                "cPaisRec": "PRY",
                "iTiContRec": "2",
                "dNumIDRec": dNumIDRec,
                "dRucRec": dRucRec,
                "dDVRec": dDVRec_val,
                "dNomRec": str(row.get("nombrerecibido", "")).strip(),
                "dDirRec": str(row.get("direccion", "")).strip(),
                "dNumCasRec": 0,
                "cCiuRec": 1,
                "dEmailRec": str(row.get("correo", "")).strip(),
            },
            "iMotEmi": 2,
            "gCamItem": [
                {
                    "dCodInt": "1",
                    "dDesProSer": str(row.get("tipofactura", "")).strip(),
                    "cUniMed": 77,
                    "dDesUniMed": "UNI",
                    "dCantProSer": 1,
                    "dPUniProSer": float(row.get("total", 0)),
                    "dTotBruOpeItem": float(row.get("total", 0)),
                    "dTotOpeItem": float(row.get("total", 0)),
                    "iAfecIVA": 3
                }
            ],
            "gTotSub": {
                "dSubExe": float(row.get("total", 0)),
                "dTotOpe": float(row.get("total", 0)),
                "dTotDesc": 0,
                "dTotDescGlotem": 0,
                "dTotAntItem": 0,
                "dTotAnt": 0,
                "dPorcDescTotal": 0,
                "dDescTotal": 0,
                "dAnticipo": 0,
                "dRedon": 0,
                "dTotGralOpe": float(row.get("total", 0)),
                "dTotalGs": None
            },
            "gCamDEAsoc": [
                {
                    "iTipDocAso": 2,
                    "dNTimDI": dNTimDI_val,
                    "dEstDocAso": refest,
                    "dPExpDocAso": refpex,
                    "dNumDocAso": refnum,
                    "iTipoDocAso": 1,
                    "dFecEmiDI": fecha_factura.strftime("%Y-%m-%d")
                }
            ]
        }
        todos_los_json.append(nuevo_json)  # ¡ESTO FALTABA!
    except Exception as e:  
        print(f"Error procesando fila {index}: {e}")
output_folder = 'JSON'
os.makedirs(output_folder, exist_ok=True)  # Crea la carpeta si no existe

filename = os.path.join(output_folder, 'Anexado.json')

try:
    with open(filename, 'w', encoding='utf-8') as json_file:
        json.dump(todos_los_json, json_file, ensure_ascii=False, indent=4)
    print(f"\n✅ Todos los JSON guardados juntos en '{filename}'")
except Exception as e:
    print(f"❌ Error guardando archivo JSON: {e}")




