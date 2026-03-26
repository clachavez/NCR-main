import os
import json
import pyodbc
import chardet
from datetime import datetime


def proceso_factura_fisica(jsounc_values, dPunExp):
    # Configura la conexión a la base de datos
    connection_string = 'Driver={SQL Server};Server=172.200.10.211;Database=CLASS_UA;UID=classsql;PWD=*Pa55w0rd*2014$$;'
    conn = pyodbc.connect(connection_string)
    cursor = conn.cursor()
    dEst = "001"  
    ncrpex = f"{dEst}-{dPunExp}"  # Formar el valor de NCRPEX

    for jsounc_value in jsounc_values:
        # Obtener el máximo NCRSEC basado en el NCRPEX actual
        cursor.execute("SELECT MAX(NCRSEC) FROM Nota_de_Credito WHERE NCRPEX = ?", ncrpex)
        last_NCRSEC = cursor.fetchone()[0]
        if last_NCRSEC is None:
            last_NCRSEC = 1  # Comenzar desde 1 si no hay registros previos
        else:
            last_NCRSEC += 1  # Incrementar en 1 para el nuevo dNumDoc

        # Validar si la consulta tiene resultados
        cursor.execute("""
            SELECT cfsnti, cfssec, cfsfpr, cfsfca 
            FROM CONTROL_SECUENCIA_FISCAL 
            WHERE cfsunc = ? AND cfsfca < '20241001'
        """, jsounc_value)
        fiscal_row = cursor.fetchone()

        if fiscal_row:  # Si la validación tiene datos
            print(f"Datos encontrados en CONTROL_SECUENCIA_FISCAL para jsounc_value {jsounc_value}. Usando procedimiento almacenado...")

            # Ejecutar el procedimiento almacenado para obtener el JSON
            cursor.execute("EXEC STPR_FE_JSON_FE_CAJAS_WRAPPER @CAJUNI = ?, @PRODUCCION = 'S';", jsounc_value)

            sp_result = cursor.fetchone()

            if sp_result and sp_result[0]:
                original_json_str = sp_result[0]  # JSON generado por el SP
            else:
                print(f"No se pudo obtener JSON del procedimiento almacenado para jsounc_value {jsounc_value}.")
                continue

            # Procesar el JSON
            original_json = json.loads(original_json_str)

            # Extraer valores de fiscal_row
            cfsnti_parts = fiscal_row[0].split('-')
            dEstDocAso = cfsnti_parts[0]
            dPExpDocAso = cfsnti_parts[1]
            dNTimDI = cfsnti_parts[2]
            dNumDocAso = f"{int(fiscal_row[1]):07d}"  # Completar con ceros a la izquierda
            dFecEmiDI = fiscal_row[2].strftime("%Y-%m-%d")  # Formatear la fecha de emisión
            # Concatenar los valores
            referencia_factura = f"{dEstDocAso}-{dPExpDocAso}-{dNumDocAso}"
            # Construir el JSON completo
            fecha_hora_actual = datetime.now()
            nuevo_json = {
                "iTiDE": 5,
                "dEst": dEst,
                "dPunExp": dPunExp,
                "dNumDoc": str(last_NCRSEC),
                "dFeEmiDE": fecha_hora_actual.strftime("%Y-%m-%d %H:%M:%S"),
                "iTImp": original_json.get("iTImp"),
                "cMoneOpe": original_json["cMoneOpe"],
                "dCondTiCam": original_json["dCondTiCam"],
                "dTiCam": original_json["dTiCam"],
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
                "iMotEmi": 2,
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
                        "iTipDocAso": 2,
                        "dNTimDI": dNTimDI,
                        "dEstDocAso": dEstDocAso,
                        "dPExpDocAso": dPExpDocAso,
                        "dNumDocAso": dNumDocAso,
                        "iTipoDocAso": 1,
                        "dFecEmiDI": dFecEmiDI
                    }
                ]
            }
        else:  # Si no se cumple la validación
            print(f"No se encontraron datos en CONTROL_SECUENCIA_FISCAL para jsounc_value {jsounc_value}.")
            continue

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
        """, jsounc_value, referencia_factura, json.dumps(nuevo_json, ensure_ascii=False), fecha_hora_actual, ncrpex, last_NCRSEC)
        conn.commit()

    # Cerrar la conexión
    cursor.close()
    conn.close()
