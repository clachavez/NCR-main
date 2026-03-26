import json
import pandas as pd
import codecs

def armar_excel(json_path='JSON/Anexado.json', output_excel='ListaNCR.xlsx'):

    print("=== Armando Excel final ===")

    def extraer_datos(json_data):
        datos_extraidos = []

        for item in json_data:
            dEst = item.get("dEst", "N/A")
            dPunExp = item.get("dPunExp", "N/A")
            dNumDoc = item.get("dNumDoc", "N/A")
            dFeEmiDE = item.get("dFeEmiDE", "N/A")
            dNumIDRec = item.get("gDatRec", {}).get("dNumIDRec", "N/A")
            dRucRec = item.get("gDatRec", {}).get("dRucRec", "N/A")
            dDVRec = item.get("gDatRec", {}).get("dDVRec", "N/A")
            dNomRec = item.get("gDatRec", {}).get("dNomRec", "N/A")
            dTotGralOpe = item.get("gTotSub", {}).get("dTotGralOpe", "N/A")

            gCamItem = item.get("gCamItem", [{}])[0]
            dTasaIVA = gCamItem.get("dTasaIVA", "N/A")
            dBasGravIVA = gCamItem.get("dBasGravIVA", "N/A")
            dLiqIVAItem = gCamItem.get("dLiqIVAItem", "N/A")

            gCamDEAsoc = item.get("gCamDEAsoc", [{}])[0]
            iTipDocAso = gCamDEAsoc.get("iTipDocAso", None)

            if iTipDocAso == 2:
                tipo_factura = "Factura Física"
                dNTimDI = gCamDEAsoc.get("dNTimDI", "N/A")
                factura_referida = f'{gCamDEAsoc.get("dEstDocAso", "N/A")}-{gCamDEAsoc.get("dPExpDocAso", "N/A")}-{gCamDEAsoc.get("dNumDocAso", "N/A")}'
                fecha_factura = gCamDEAsoc.get("dFecEmiDI", "N/A")
                dCdCDERef = None
            else:
                tipo_factura = "Factura Electrónica"
                dNTimDI = None
                factura_referida = None
                fecha_factura = None
                dCdCDERef = gCamDEAsoc.get("dCdCDERef", "N/A")

            datos_extraidos.append({
                "dPuntoExpedicion": f"{dEst}-{dPunExp}",
                "NumeroNotaCredito": dNumDoc,
                "FechaNCR": dFeEmiDE,
                "Documento": dNumIDRec,
                "RUC": dRucRec,
                "DigitoVerificador": dDVRec,
                "NombreRecibido": dNomRec,
                "IVA": dTasaIVA,
                "Base_GravadaIVA": dBasGravIVA,
                "Liq_IVA": dLiqIVAItem,
                "Total": dTotGralOpe,
                "TipoFactura": tipo_factura,
                "TimbradoFactura": dNTimDI,
                "FacturaReferida": factura_referida,
                "FechaFactura": fecha_factura,
                "CDCReferencia": dCdCDERef
            })

        return datos_extraidos

    with codecs.open(json_path, 'r', encoding='utf-8') as file:
        json_data = json.load(file)

    resultado = extraer_datos(json_data)

    df = pd.DataFrame(resultado)
    df.to_excel(output_excel, index=False)

    print(f"Excel generado: {output_excel}")