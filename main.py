import pyodbc
from NCR_FF import proceso_factura_fisica
from NCR_FE import proceso_factura_electronica


def validate_invoice(jsounc_value):
    """Valida si el código tiene registro en CONTROL_SECUENCIA_FISCAL"""
    connection_string = (
        'Driver={SQL Server};'
        'Server=172.200.10.211;'
        'Database=CLASS_UA;'
        'UID=classsql;'
        'PWD=*Pa55w0rd*2014$$;'
    )

    conn = pyodbc.connect(connection_string)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT cfsnti, cfssec, cfsfpr, cfsfca
        FROM CONTROL_SECUENCIA_FISCAL
        WHERE cfsunc = ?
        AND cfsfca < '20241001'
        AND cfscdc = ''
    """, jsounc_value)

    fiscal_row = cursor.fetchone()

    cursor.close()
    conn.close()

    return fiscal_row is not None


# 🔥 ESTA FUNCIÓN ES LA QUE USA ncr_pipeline.py
def ejecutar_ncr(jsounc_values, dPunExp):
    print("==== INICIANDO PROCESO NCR ====")

    for jsounc_value in jsounc_values:
        print(f"Validando código: {jsounc_value}")

        if validate_invoice(jsounc_value):
            print(f"Factura Física -> {jsounc_value}")
            proceso_factura_fisica([jsounc_value], dPunExp)
        else:
            print(f"Factura Electrónica -> {jsounc_value}")
            proceso_factura_electronica([jsounc_value], dPunExp)

    print("==== FIN PROCESO NCR ====")