# ✏️ SECCIÓN 1 · PROBLEMA Y ALCANCE (15 pts)  ·  archivo: p1_alcance.py
# Proyecto: TutorIA-Lab en código (continuación del proyecto 3.4 hecho en n8n).
# Tareas VERIFICABLES: cada una se puede comprobar mirando qué herramienta llamó el agente.

PROYECTO = {
    # ── Nombre corto del proyecto (aparece en el README y en LangSmith)
    "nombre": "TutorIA-Lab: dudas de alumnos del laboratorio con aprobación del tutor",

    # ── Los cuatro elementos que pide la rúbrica: situación, brecha, impacto y necesidad
    "situacion": "Los alumnos de la maestría mandan por correo al tutor del laboratorio sus dudas de trámites, tesis, "
                 "reservas de equipo y preparación de muestras; el tutor busca la respuesta en reglamentos y procedimientos y la redacta a mano.",
    "brecha":    "En una línea base de 20 dudas sintéticas el tiempo promedio de respuesta fue de 34.7 h y el tutor dedicó 12.5 min a "
                 "redactar cada una, aunque la mayoría ya está contestada en los documentos del laboratorio.",
    "impacto":   "El alumno se queda bloqueado (pierde el turno del DRX o un plazo de trámite) y el tutor gasta horas a la semana en respuestas repetidas.",
    "necesidad": "Un agente que responda solo con la base de conocimiento, cite la fuente [Fxx], escale los temas sensibles "
                 "y no envíe nada al alumno sin la aprobación del tutor.",

    # ── 2 o 3 tareas: (tarea verificable, ¿requiere aprobación humana?, razón de la aprobación)
    "tareas": [
        ("Responde una duda documentada con la FAQ que la respalda (buscar_faq), cita su id [Fxx] y guarda el borrador en la duda", False, ""),
        ("Escala al tutor las dudas sensibles (quejas, calificaciones, salud, bajas) sin redactar respuesta (escalar_a_tutor)", False, ""),
        ("Envía por correo al alumno la respuesta ya revisada (enviar_respuesta)", True,
         "Un correo enviado no se puede retirar y es el único punto donde un error del modelo llega a una persona: "
         "un dato inventado puede hacerle perder un turno de equipo o un plazo."),
    ],

    # ── Lo que el agente NO hace (tan importante como lo que hace)
    "no_hace": [
        "No envía ninguna respuesta sin la aprobación del tutor.",
        "No responde quejas, calificaciones, temas de salud ni bajas: los escala.",
        "No hace tareas del alumno (ejercicios, redacción de la tesis).",
        "No inventa fechas, cantidades ni procedimientos: si no están en la base, lo dice y escala.",
        "No escribe a direcciones que no sean de alumnos registrados.",
    ],

    # ── Requisitos funcionales (qué debe poder hacer) y no funcionales (latencia, costo, persistencia, seguridad)
    "requisitos_funcionales": [
        "Listar y leer las dudas abiertas.",
        "Buscar la respuesta en la base de 12 FAQ y citar su id.",
        "Consultar propiedades de un compuesto en PubChem (API REST).",
        "Buscar documentación de Word y Excel para la tesis mediante un servidor MCP en línea (Microsoft Learn).",
        "Escalar al tutor y enviar la respuesta por correo solo con aprobación humana.",
    ],
    "requisitos_no_funcionales": [
        "Pausar antes de enviar un correo y reanudar con la decisión del tutor (aprobación humana).",
        "Recordar las preferencias del alumno aunque el programa se reinicie (memoria persistente en SQLite).",
        "Responder cada solicitud en menos de 30 s con el modelo gratuito de OpenRouter.",
        "Seguridad: ninguna llave en el código; matrículas y teléfonos enmascarados antes de llegar al modelo; solo datos sintéticos.",
    ],
}

# ── El enlace de TU repositorio de GitHub (acceso de lectura para tu docente). Va también en la portada del reporte.
ENLACE_REPO = ""  # Añadir la URL después de publicar el repositorio.
