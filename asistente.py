import os
from dotenv import load_dotenv
from litellm import completion

load_dotenv(override=True)

class TipoAsistente:
    def __init__(self, instrucciones: str):
        self.model = os.getenv("LLM_MODEL", "gemini-2.5-flash-lite")

        self.historial = [{"role": "system", "content": instrucciones}]
    
    def enviar_mensaje(self, mensaje: str) -> str:
        self.historial.append({"role": "user", "content": mensaje})

        try:
            respuesta = completion(
                model=self.model,
                messages=self.historial,
            )
            texto_respuesta = respuesta.choices[0].message["content"]
            self.historial.append({"role": "assistant", "content": texto_respuesta})
            return texto_respuesta
            
        except Exception as e:
            self.historial.pop()
            return f"Error al conectar con el modelo ({self.model}): {e}"

        