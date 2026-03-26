import os
import json
import pyodbc
import pandas as pd
import chardet
import re
from datetime import datetime


def proceso_factura_electronica(jsounc_values, dPunExp):
    # Configura la conexión a la base de datos
    connection_string = 'Driver={SQL Server};Server=172.200.10.211;Database=CLASS_UA;UID=classsql;PWD=*Pa55w0rd*2014$$;'
    conn = pyodbc.connect(connection_string)
    cursor = conn.cursor()

    for jsounc_value in jsounc_values:
        # Ejecutar el SELECT para obtener el JSON original
        cursor.execute("SELECT TOP 1 JSOJSO FROM CONTROL_SECUENCIA_FISCAL_JSON WHERE jsounc = ? ORDER BY jsouni DESC", jsounc_value)
        row = cursor.fetchone()

        if row:
            # Detectar la codificación del texto
            raw_data = row[0].encode('latin1')
            detected_encoding = chardet.detect(raw_data)['encoding']

            try:
                # Convertir el texto usando la codificación detectada
                original_json_str = raw_data.decode(detected_encoding)

                # Manejar múltiples JSON concatenados utilizando un stack
                jsons = []
                current_json_str = ""
                stack = 0

                for char in original_json_str:
                    if char == '{':
                        stack += 1
                    elif char == '}':
                        stack -= 1

                    current_json_str += char

                    if stack == 0 and current_json_str.strip():
                        try:
                            json_part = json.loads(current_json_str)
                            jsons.append(json_part)
                            current_json_str = ""  # Reiniciar para el próximo JSON
                        except json.JSONDecodeError as e:
                            print(f"Error al decodificar una parte del JSON concatenado para jsounc_value {jsounc_value}: {e}")
                            current_json_str = ""  # Reiniciar para intentar con el próximo

            except (UnicodeDecodeError, json.JSONDecodeError) as e:
                print(f"Error al decodificar o parsear el JSON para jsounc_value {jsounc_value}: {e}")
                continue

            # Obtener los códigos CDC para el campo dCdCDERef (uno por cada JSON)
            cursor.execute("SELECT DISTINCT cfscdc FROM CONTROL_SECUENCIA_FISCAL WHERE cfsunc = ?", jsounc_value)
            cdc_rows = cursor.fetchall()
            dCdCDERefs = [cdc_row[0] for cdc_row in cdc_rows] if cdc_rows else []

            if len(dCdCDERefs) < len(jsons):
                print(f"Advertencia: No hay suficientes CDCs para los JSONs para jsounc_value {jsounc_value}")
                continue

            for idx, original_json in enumerate(jsons):
                dEst = "001"  
                ncrpex = f"{dEst}-{dPunExp}"  # Formar el valor de NCRPEX

                # Obtener el máximo NCRSEC basado en el NCRPEX actual
                cursor.execute("SELECT MAX(NCRSEC) FROM Nota_de_Credito WHERE NCRPEX = ?", ncrpex)
                last_NCRSEC = cursor.fetchone()[0]
                if last_NCRSEC is None:
                    last_NCRSEC = 1  # Comenzar desde 1 si no hay registros previos
                else:
                    last_NCRSEC += 1  # Incrementar en 1 para el nuevo dNumDoc

                # Obtener el CDC correspondiente para este JSON
                dCdCDERef = dCdCDERefs[idx]
                fecha_hora_actual = datetime.now()

                nuevo_json = {
                "iTiDE": 5,  # Este valor es fijo
                "dEst": dEst,  # ASIGNADO ANTES
                "dPunExp": dPunExp,  # ASIGNADO ANTES
                "dNumDoc": str(last_NCRSEC),
                "dFeEmiDE": fecha_hora_actual.strftime("%Y-%m-%d %H:%M:%S"),  # Formatear la fecha y hora
                "iTImp": original_json.get("iTImp"),
                "cMoneOpe": original_json["cMoneOpe"],
                "dCondTiCam": original_json["dCondTiCam"],
                "dTiCam": original_json["dTiCam"],  # Debe ser el mismo que en la factura asociada
                "gDatRec": {
                    "iNatRec": int(original_json["gDatRec"]["iNatRec"]),  # Convertir a entero
                    "iTiOpe": int(original_json["gDatRec"]["iTiOpe"]),  # Convertir a entero
                    "iTipIDRec": original_json["gDatRec"]["iTipIDRec"],
                    "cPaisRec": original_json["gDatRec"]["cPaisRec"],
                    "iTiContRec": original_json["gDatRec"]["iTiContRec"],
                    "dNumIDRec": original_json["gDatRec"]["dNumIDRec"],
                    "dRucRec": original_json["gDatRec"]["dRucRec"],
                    "dDVRec": original_json["gDatRec"]["dDVRec"],
                    "dNomRec": original_json["gDatRec"]["dNomRec"],
                    "dDirRec": original_json["gDatRec"]["dDirRec"],
                    "dNumCasRec": original_json["gDatRec"]["dNumCasRec"],
                    "cCiuRec": original_json["gDatRec"]["cCiuRec"],
                    "dEmailRec": original_json["gDatRec"]["dEmailRec"]
                },
                "iMotEmi": 2,  # Este valor es fijo
                "gCamItem": [
                    {
                        "dCodInt": original_json["gCamItem"][0]["dCodInt"],
                        "dDesProSer": original_json["gCamItem"][0]["dDesProSer"],
                        "cUniMed": original_json["gCamItem"][0]["cUniMed"],
                        "dDesUniMed": original_json["gCamItem"][0]["dDesUniMed"],
                        "dCantProSer": original_json["gCamItem"][0]["dCantProSer"],
                        "dPUniProSer": original_json["gCamItem"][0]["dPUniProSer"],
                        "dTotBruOpeItem": original_json["gCamItem"][0]["dTotBruOpeItem"],
                        "dTotOpeItem": original_json["gCamItem"][0]["dTotOpeItem"],
                        "iAfecIVA": original_json["gCamItem"][0]["iAfecIVA"],
                        "dPropIVA":original_json["gCamItem"][0]["dPropIVA"],
                        "dTasaIVA":original_json["gCamItem"][0]["dTasaIVA"],
                        "dBasGravIVA":original_json["gCamItem"][0]["dBasGravIVA"],
                        "dLiqIVAItem":original_json["gCamItem"][0]["dLiqIVAItem"],
                        "dBasExe":original_json["gCamItem"][0]["dBasExe"]
                    }
                ],
                "gTotSub": {
                    "dSubExe": original_json["gTotSub"]["dSubExe"],
                    "dSub5":original_json["gTotSub"]["dSub5"],
                    "dSub10":original_json["gTotSub"]["dSub10"],
                    "dTotOpe": original_json["gTotSub"]["dTotOpe"],
                    "dTotDesc": original_json["gTotSub"]["dTotDesc"],
                    "dTotDescGlotem": original_json["gTotSub"]["dTotDescGlotem"],
                    "dTotAntItem": original_json["gTotSub"]["dTotAntItem"],
                    "dTotAnt": original_json["gTotSub"]["dTotAnt"],
                    "dPorcDescTotal": original_json["gTotSub"]["dPorcDescTotal"],
                    "dDescTotal": original_json["gTotSub"]["dDescTotal"],
                    "dAnticipo": original_json["gTotSub"]["dAnticipo"],
                    "dRedon": original_json["gTotSub"]["dRedon"],
                    "dTotGralOpe": original_json["gTotSub"]["dTotGralOpe"],
                    "dIVA5":original_json["gTotSub"]["dIVA5"],
                    "dIVA10":original_json["gTotSub"]["dIVA10"],
                    "dLiqTotIVA5":original_json["gTotSub"]["dLiqTotIVA5"],
                    "dLiqTotIVA10":original_json["gTotSub"]["dLiqTotIVA10"],
                    "dIVAComi":original_json["gTotSub"]["dIVAComi"],
                    "dTotIVA":original_json["gTotSub"]["dTotIVA"],
                    "dBaseGrav5":original_json["gTotSub"]["dBaseGrav5"],
                    "dBaseGrav10":original_json["gTotSub"]["dBaseGrav10"],
                    "dTBasGraIVA":original_json["gTotSub"]["dTBasGraIVA"],
                    "dTotalGs": original_json["gTotSub"]["dTotalGs"]
                },
                "gCamDEAsoc": [
                    {
                        "iTipDocAso": 1,
                        "dCdCDERef": dCdCDERef  # Valor de CDC obtenido de la consulta
                    }
                ]
            }


                # Guardar el JSON
                output_folder = 'JSON'
                os.makedirs(output_folder, exist_ok=True)
                filename = os.path.join(output_folder, f'nuevo_json_{ncrpex}-{last_NCRSEC}.json')
                with open(filename, 'w', encoding='utf-8') as json_file:
                    json.dump(nuevo_json, json_file, ensure_ascii=False, indent=4)

                print(f"JSON guardado como '{filename}'.")

                #Insertar en la tabla Nota_de_Credito
                cursor.execute("""
                    INSERT INTO Nota_de_Credito (NCRUNC, NCRJFR, NCRJSO, NCRFEC, NCRPEX, NCRSEC) 
                    VALUES (?, ?, ?, ?, ?, ?)
            """, jsounc_value, row[0], json.dumps(nuevo_json, ensure_ascii=False), fecha_hora_actual, ncrpex, last_NCRSEC)
                conn.commit()
    # Cerrar la conexión
    cursor.close()
    conn.close()
