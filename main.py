from prompt import generar_instrucciones
from asistente import TipoAsistente

instrucciones = generar_instrucciones()
asistente = TipoAsistente(instrucciones)
print(" Escribe 'salir' o 'exit' para terminar la conversación.")

while True:
    pregunta = input("Asesor > ")
    if pregunta.lower() in ("salir", "exit"):
        break
    if not pregunta.strip():
        print("Por favor, ingresa una pregunta")
        continue
    respuesta = asistente.enviar_mensaje(pregunta)
    print(f"Asistente > {respuesta}\n")