import os
import re
import pymupdf4llm

pdf = "data/Nexalud_Catalogo_Productos_Salud_2027.pdf"
md = "data/kb_nexalud.md"

if os.path.exists(pdf):
    texto = pymupdf4llm.to_markdown(pdf, margins=(0, 0, 0, 45))

    texto = texto.replace("<br>", " ")

    texto = re.sub(
        r"\*{0,2}Documento ficticio\.\*{0,2}.*?ninguna aseguradora real\.",
        "",
        texto,
        flags=re.DOTALL,
    )
    tabla_2027 = """## **13. Novedades y cambios aprobados para 2027**

> **Atención:** los cambios de esta tabla prevalecen sobre lo indicado en las secciones anteriores a partir de su fecha de entrada en vigor.

| Concepto | Dato anterior | Dato actualizado | Fecha de entrada en vigor | Alcance / Notas |
| :--- | :--- | :--- | :--- | :--- |
| **Psicología en Nexalud Completo** | Límite de 20 sesiones por asegurado y año; copago de 10 € por sesión | Límite de 24 sesiones por asegurado y año; copago de 8 € por sesión | 1 de marzo de 2027 | Completo Plus no cambia. |
| **Telemedicina** | Solo medicina general | La videoconsulta incluye también dermatología y pediatría | 1 de enero de 2027 | En todos los productos de asistencia. |
| **Nexalud Esencial** | Edad máxima de contratación: 64 años | Edad máxima de contratación: 69 años | 1 de enero de 2027 | Ya reflejado en la tabla de la sección 1. |
| **Recargo de zona** | Sin recargo del 8 % | Valencia se incorpora a las provincias con recargo del 8 % | 1 de abril de 2027 | Aplica a Valencia. |
"""

    texto = re.sub(
        r"## \*\*13\. Novedades y cambios aprobados para 2027\*\*.*?del 8 %\.",
        tabla_2027,
        texto,
        flags=re.DOTALL,
    )

    with open(md, "w", encoding="utf-8") as f:
        f.write(texto)
    print(f"Archivo convertido a Markdown y guardado como '{md}'")
else:
    print(f"El archivo '{pdf}' no existe")