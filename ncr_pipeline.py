import subprocess
from main import ejecutar_ncr


def ejecutar_proceso_completo(jsounc_values, dPunExp):
    print("Paso 1 -> Ejecutar NCR")
    ejecutar_ncr(jsounc_values, dPunExp)

    print("Paso 2 -> Ejecutar AnexarJSON.py")
    subprocess.run(["python", "AnexarJSON.py"], check=True)

    print("Paso 3 -> Ejecutar ArmarExcel.py")
    subprocess.run(["python", "ArmarExcel.py"], check=True)

    print("Proceso completo finalizado")