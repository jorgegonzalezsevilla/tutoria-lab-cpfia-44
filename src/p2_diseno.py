# ✏️ SECCIÓN 2 · DISEÑO DEL AGENTE (20 pts)  ·  archivo: p2_diseno.py
# El diagrama del reporte debe coincidir 1 a 1 con este código: si cambias algo aquí, cambia el diagrama.

# ── Instrucción de sistema. Dice QUÉ hace el agente; NO es un control de seguridad (eso va en p5_controles.py).
PROMPT = """Eres TutorIA-Lab, el asistente del tutor del Laboratorio de Materiales para dudas de alumnos de la maestría.
Para responder una duda: (1) léela con leer_duda si te dan su id; (2) busca la respuesta con buscar_faq;
(3) redacta un borrador breve (máximo 120 palabras) que use SOLO lo que devolvió buscar_faq y cite el id, por ejemplo [F06];
(4) revísalo con verificar_borrador y guárdalo con registrar_borrador; (5) solo si te piden enviarlo, usa enviar_respuesta
con el correo del alumno que da consultar_alumno.
Si la duda es sensible (quejas, calificaciones, salud, bajas) o buscar_faq no encuentra nada, NO la respondas: usa escalar_a_tutor.
Para la fórmula o la masa molar de un reactivo usa consultar_compuesto (nombre en inglés); para dudas de Word o Excel usa buscar_documentacion.
Nunca inventes fechas, cantidades, procedimientos ni enlaces. Si falta un dato (por ejemplo el id de la duda), pídelo.
No hagas tareas del alumno. Responde en español, de forma breve y en texto simple (sin Markdown)."""

# ── Memoria. True = SQLite en un archivo (sobrevive a un reinicio); False = en RAM (se pierde).
PERSISTENTE = True
MAX_MENSAJES = 24          # cuántos mensajes recientes ve el modelo en cada vuelta (corto plazo)

# ── Qué guarda la memoria y dónde.
MEMORIA = {
    "corto_plazo": "La conversación de cada hilo (thread_id): la duda, las llamadas a herramientas y sus resultados; la guarda el checkpointer SQLite y el modelo ve los últimos 24 mensajes.",
    "largo_plazo": "Preferencias estables de cada alumno (por ejemplo, respuestas cortas o su línea de tesis), guardadas en el store por usuario y leídas al inicio de cada conversación.",
    "al_reiniciar": "Con PERSISTENTE=True ambos (checkpointer y store) se vuelven a leer de memoria_agente.db: el hilo y las preferencias sobreviven; con False se perderían.",
}

# ── Decisión de diseño: ¿LangChain o LangGraph? Justificada con un requisito NO funcional.
DECISION = {
    "framework": "LangGraph",
    "requisito_no_funcional": "Pausar antes de enviar un correo hasta que el tutor apruebe (interrupt) y reanudar el mismo hilo después, incluso tras un reinicio.",
    "alternativa": "LangChain create_agent, que oculta el bucle y no deja poner la política en código entre «el modelo pide la herramienta» y «se ejecuta».",
    "razon": "El nodo de herramientas guardado (lista blanca, validación, límites, interrupt y bitácora) solo se puede insertar controlando las aristas del grafo.",
    "enrutamiento": "Después de «agente», si el último mensaje trae tool_calls va a «herramientas»; si no, termina. Las herramientas siempre regresan a «agente».",
    "paro": "El modelo responde con texto, o se alcanza recursion_limit (12 pasos), o el tutor rechaza el envío.",
}

# ── Tabla de decisiones de diseño: (decisión, opción elegida, alternativa, razón).
DECISIONES_DISENO = [
    ("Framework", "LangGraph", "LangChain create_agent", "Necesito la pausa humana y la política entre «pide» y «ejecuta»."),
    ("Patrón", "Un agente con herramientas y política en código", "Orquestador + 2 agentes (como en n8n 3.4)", "El revisor ahora es código determinista (verificar_borrador): más barato y repetible."),
    ("Memoria de corto plazo", "Checkpointer SQLite con thread_id", "Reenviar el historial a mano", "Se guarda solo y permite reanudar tras la aprobación o un reinicio."),
    ("Memoria de largo plazo", "Store por usuario", "Un archivo JSON suelto", "Se consulta por namespace dentro del mismo ciclo del grafo."),
    ("Base de conocimiento", "12 FAQ en código y búsqueda por palabras", "RAG con vectores", "Con 12 FAQ la búsqueda simple es suficiente y explicable."),
    ("Modelo", "nvidia/nemotron-3.5-lightning:free por OpenRouter (gratuito), con respaldo google/gemma-4-31b-it:free", "Gemini flash-lite (plantilla del curso) o DeepSeek de pago (usado en 3.4)", "Costo cero, una sola llave para varios modelos y respaldo automático si uno se satura; los datos son sintéticos."),
]
