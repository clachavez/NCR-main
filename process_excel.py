import pandas as pd
import json
from datetime import datetime
import os
import unicodedata

def process_excel(file):
    """Procesa un archivo Excel y genera JSONs de Notas de Crédito"""
    
    df = pd.read_excel(file)
    
    # Normalizar nombres de columnas (minúsculas sin espacios)
    df.columns = [
        unicodedata.normalize('NFKD', col.strip().replace(" ", "_")).encode('ascii', errors='ignore').decode('utf-8').lower()
        for col in df.columns
    ]
    
    json_list = []
    dEst = "001"
    dPunExp = "013"  # Punto de expedición
    fecha_hora_actual = datetime.now()
    
    for index, row in df.iterrows():
        try:
            # Valores establecimiento y punto
            factura_referida = str(row.get("facturareferida", ""))
            
            # Parsear la factura referida (001-008-0060450)
            parts = factura_referida.split('-')
            dEstDocAso = parts[0].zfill(3) if len(parts) > 0 else ""
            dPExpDocAso = parts[1].zfill(3) if len(parts) > 1 else ""
            dNumDocAso = parts[2].zfill(7) if len(parts) > 2 else ""
            
            # Fecha factura
            raw_fecha = row.get("fechafactura", None)
            try:
                if isinstance(raw_fecha, str):
                    fecha_factura = pd.to_datetime(raw_fecha, format="%Y-%m-%d")
                else:
                    fecha_factura = pd.to_datetime(raw_fecha)
            except:
                fecha_factura = fecha_hora_actual
            
            # Documento (string vacío si no existe)
            valor = row.get("documento", "")
            dNumIDRec = str(int(valor)) if pd.notna(valor) and str(valor).strip() != "" else ""
            
            # RUC (string)
            ruc_val = row.get("ruc", "")
            dRucRec = str(int(ruc_val)) if pd.notna(ruc_val) and str(ruc_val).strip() != "" else ""
            
            # Dígito verificador (número, no string)
            dv_raw = row.get("digitoverificador", "")
            try:
                dDVRec = int(dv_raw) if pd.notna(dv_raw) and str(dv_raw).strip() != "" else ""
            except:
                dDVRec = ""
            
            # Número nota crédito (string)
            dnumdoc = row.get("numeronotacredito", "")
            dNumDoc = str(int(dnumdoc)).zfill(7) if pd.notna(dnumdoc) and str(dnumdoc).strip() != "" else ""
            
            # Timbrado (string)
            timbrado = row.get("timbradofactura", "")
            dNTimDI = str(int(timbrado)) if pd.notna(timbrado) and str(timbrado).strip() != "" else ""
            
            # Determinar tipo de naturaleza
            if dNumIDRec and dNumIDRec.strip():
                iNatRec = 2
            elif dRucRec and dRucRec.strip():
                iNatRec = 1
            else:
                iNatRec = 1
            
            # Total (float)
            total = float(row.get("total", 0)) if pd.notna(row.get("total")) else 0
            
            # Construir JSON exactamente como se espera (orden correcto)
            json_item = {
                "iTiDE": 5,
                "dEst": dEst,
                "dPunExp": dPunExp,
                "dNumDoc": dNumDoc,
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
                    "dDVRec": dDVRec,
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
                        "dPUniProSer": total,
                        "dTotBruOpeItem": total,
                        "dTotOpeItem": total,
                        "iAfecIVA": 3
                    }
                ],
                "gTotSub": {
                    "dSubExe": total,
                    "dTotOpe": total,
                    "dTotDesc": 0,
                    "dTotDescGlotem": 0,
                    "dTotAntItem": 0,
                    "dTotAnt": 0,
                    "dPorcDescTotal": 0,
                    "dDescTotal": 0,
                    "dAnticipo": 0,
                    "dRedon": 0,
                    "dTotGralOpe": total,
                    "dTotalGs": None
                },
                "gCamDEAsoc": [
                    {
                        "iTipDocAso": 2,
                        "dNTimDI": dNTimDI,
                        "dEstDocAso": dEstDocAso,
                        "dPExpDocAso": dPExpDocAso,
                        "dNumDocAso": dNumDocAso,
                        "iTipoDocAso": 1,
                        "dFecEmiDI": fecha_factura.strftime("%Y-%m-%d")
                    }
                ]
            }
            
            json_list.append(json_item)
            
        except Exception as e:
            print(f"⚠️ Error procesando fila {index}: {e}")
            continue
    
    return json_list
