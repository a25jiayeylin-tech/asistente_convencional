# Asistente conversacional sobre seguros de salud

---

## Instalación y ejecución

1. **Clonar el repositorio:**
   ```bash
   git clone <URL_DE_TU_REPOSITORIO>
   cd asistente_conversacional
   ```

2. **Crear y activar el entorno virtual (Python 3.12):**
   ```bash
   # Uso para Mac Intel antiguo
   python3.12 -m venv .venv
   source .venv/bin/activate

   # Uso común
   python3 -m venv venv
   source venv/bin/activate
 
   ```

3. **Instalar las dependencias:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Comandos adicionales usadas (OPCIONAL)** 
> **Nota:** Estos comandos fueron hechas para poder ejecutar el proyecto corectamente debido a la antiguedad del ordenador usado 
   * 4.1 **Error de instalar las dependencia**
      ```bash
      pip install --upgrade pip
      pip install "cryptography<43"
      pip install -r requirements.txt
      ```
   * 4.2 **Problemas en la instalación de la herramienta `pymupdf4llm`**
      ```bash
      .venv/bin/python -m pip install --force-reinstall --only-binary=:all: "pymupdf<2.0" "pymupdf4llm<1.0"
      ```

5. **Configurar la clave de API:**
   Crea un archivo `.env` en la raíz del proyecto (se puede guiar por `.env.example`) y añade tu modelo y clave de API:
   ```env
   LLM_MODEL=gemini/gemini-2.5-flash-lite
   GEMINI_API_KEY=tu_clave_api_aqui
   ```
6. **Ejecutar la conversión de PDF a Markdown:**
   ```bash
   python convertir.py
   ```
7. **Ejecutar el asistente:**
   ```bash
   python main.py
   ```
   *(Escribe `salir` o `exit` en cualquier momento para cerrar la sesión).*

---

## Decisiones de diseño y justificación

### Base de conocimiento (KB)

**Formato elegido:** Markdown (`.md`)

   > **Motivo de elección:** Es fácil de revisar y leer para una persona sin requerir de conocimientos técnicos a diferencia de otros formatos como JSON o YAML, resulta igualmente óptimo. Al tener una jerarquia semántica clara y sencilla, su estructura es simpre y facilita que el modelo comprenda y ubique cada sección

**Generación y revisión:** Extrae el PDF con un script (`pymupdf4llm`) y revisar a mano el resultado

   > **Motivo de elección:** Preferí usar el script en vez de LLM para asegurame que ningún dato fuera alterado en el proceso. Al revisar el resultado manualmente pude limpiar elementos innecesarios que podían perjudicar las respuestas del modelo:
   > * Eliminé los textos de pie de página (*"Página 1"*) y etiquetas `<br>` que confunden al modelo y gastan tokens innecesarios
   > * **Eliminé el recuadro verde inicial del PDF** donde se avisaba de que los datos del seguro eran ficticios. Si dejaba esa advertencia, podía chocar con las reglas estrictas de no inventar información y hacer que la IA se bloqueara o se negara a responder

**Tratamiento de la Sección 13 del catálago (Cambia con el tiempo)**

   > **Que decidí:** Convertí la información de esta sección en una tabla comparativa donde se compara el dato anterior con el dato actualizado junto con la fecha de su entrada a vigor y una nota/alcance. En las instrucciones que LLM debe seguir (*System Prompt*),establecí como regla obligatoria consultar siempre esta tabla antes de responder y añadir una nota aclaratoria cuando corresponda

---

### Motor conversacional en Python

**Librería y LLM elegidos:** `LiteLLM` (con `gemini-2.5-flash-lite` por defecto)

   * **Usar `LiteLLM` sin frameworks pesados:** No he usado herramientas complejas como LangChain o LlamaIndex porque no es un proyecto complejo. En su lugar, elegí **`LiteLLM`** porque mantiene un código limpio, corto y fácil de entender, a la vez que permite **cambiar de modelo LLM** modificando únicamente la variable `LLM_MODEL` y `API key` en el archivo `.env`, sin rehacer el código

   * **Meter el catálogo entero en el System Prompt (en vez de usar RAG):** Como se trata de un solo documento y tampoco es muy grande, cabe entero en las instrucciones iniciales del modelo
   **Ventajas:**
    * La LLM puede leer todo el documento un sola vez (*Ventana de contexto amplia*) puede  cruzar cualquier dato junto con los cambios temporales de **la Sección 13** sin perder detalles por cortar el texto en trozos  
    
   * **Evita errores de fragmentación (chunking):** Al cargar el catálogo completo en lugar de dividirlo en trozos, el asistente lee de forma continua tablas partidas (como la de carencias) y cruzar tablas de diferentes secciones sin perder contexto ni dar datos incompletos


**Interfaz:** Línias de comandos

**Conversación con memoria:**

   * **Pasarle la fecha actual (`date.today()`):** Como la LLM no sabe qué día es hoy, le paso la fecha del ordenador al iniciar el programa. Así puede comprobar si los cambios de la Sección 13 ya están activos o todavía no

   * **Darle ejemplos dentro del prompt para cuidar el formato:** Le he puesto ejemplos de cómo sí y cómo no debe responder para que vaya directo al grano pero dando todos los detalles y respete siempre el formato limpio con tabulaciones (`Nota aclaratoria:` y `Fuente:`)

   * Dentro de `ejemplos_conversacion.md` se encuentra un apartado específico para mostrar que el asistente sigue correctamente el contexto y que también razone

**Evitar invenciones (saber decir "No lo sé"):** Para que no invente ningún dato ni suponga nada, le he dado reglas estrictas para que diga `"No lo sé"` si algo no está en el catálogo o no es un tema relacionado, dejando permiso solo para responder preguntas sobre lo que ya se ha hablado en el chat, la fecha actual o saludos

---

## Limitaciones conocidas

1. **Crecimiento del catálogo:** 
Si la base de conocimiento creciera 100 veces, inyectar todo ese texto haría que se dejará de ser viable por coste, latencia y pérdida de precisión en sus respuestas

2. **Historial temporal:** 
El historial de la conversación vive únicamente en memoria RAM durante la ejecución del `main.py`. Al cerrar la terminal, toda esa conversación se pierde

3. **Un script de conversión adaptado solo para este catálogo (`convertir.py`):** 
La limpieza del PDF está programada específicamente para la estructura y los textos de este catálogo (como borrar el aviso inicial o construir la tabla de la Sección 13). Si hubiera otro PDF con otro contenido, se debe adaptar el script

4. **Tablas fragmentadas por saltos de página del PDF:** 
Al extraer el PDF original con `pymupdf4llm`, algunas tablas que ocupan dos páginas (como la de periodos de carencia) quedan divididas en dos bloques Markdown independientes con cabecera repetida. Aunque con la estrategia actual de meter el catálogo entero en el System Prompt hace que el modelo las interpreta sin problemas, si se migrara a un sistema RAG con división por fragmentos (*chunking*), sería necesario fusionarlas en el preprocesado para evitar respuestas incompletas

4. **Confusión de fechas muy cercanas a un cambio:** 
Como el documento se llama *"Catálogo 2027"* y estamos en diciembre de 2026 (muy cerca del 1 de enero de 2027), un modelo ligero (`flash-lite`) , que use para esta prueba, a veces se lía al comparar fechas: puede dar por activo un cambio que todavía no ha empezado (ver *Ejemplo Extra 4* en `ejemplos_conversacion.md`).

---

## Qué mejoraría con más tiempo

* **Buscador selectivo (RAG Híbrido):** 
Si algún día hubiera cientos de documentos que no quepan juntos en un solo prompt, en vez de pasarle todo el texto de golpe a un LLM, se podría crear un buscador previo (por ideas parecidas y por palabras exactas) que recorte solo los párrafos útiles y los junte siempre con la información de la Sección 13, asegurando que siempre revise las fechas antes de responder

* **Crear pruebas automáticas:** Para no probar la web a mano cada vez que hago un cambio, prepararía una lista de 30 preguntas importantes para comprobar ciertos criterios. Así, con un solo clic, compruebo que la IA sigue acertando y que ninguna mejora ha roto lo que ya funcionaba

* **Control total del formato mediante código:** 
En vez de pedir la estructura de las respuestas por prompt, se podria responder mediante un esquema JSON estricto (respuesta, nota y fuente). Esto permite que Python las imprima siempre con el formato exacto y estricto

* **Hacer una pantalla web sencilla y guardar el historial:** 
Se podria crear una web con un interfaz sencillo y fácil de usar donde además se guarden las conversaciones. También seria de ayuda poner una opcion donde los asesores reporten respuestas imprecisas y asi poder mejorar el asistente de forma continua
