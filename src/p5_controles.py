# ✏️ SECCIÓN 5 · RIESGOS Y CONTROLES (20 pts)  ·  archivo: p5_controles.py
# Controles que NO dependen de que el modelo se porte bien: se ejecutan en código, fuera del modelo.
# Documenta: lista blanca, validación de parámetros, límites de uso, aprobación humana (interrupt) y filtrado de datos personales.
import re

import mesa

MATRICULA = re.compile(r"\b\d{9}\b")                       # matrícula de 9 dígitos (sintética)
TELEFONO = re.compile(r"\+\d{2}-\d{2}-\d{4}-\d{4}")
CITA = re.compile(r"\b(F\d{2})\b")                         # cita de una FAQ: F06, [F06] o (F06)
LIMITES = {"consultar_alumno": 2, "enviar_respuesta": 1, "escalar_a_tutor": 1, "registrar_borrador": 2,
           "buscar_faq": 3, "consultar_compuesto": 2, "buscar_documentacion": 2}   # llamadas por solicitud


def redactar(texto):
    """FILTRADO DE DATOS PERSONALES: se aplica a cada resultado de herramienta antes de que lo lea el modelo."""
    texto = MATRICULA.sub("*********", texto)
    return TELEFONO.sub("+**-**-****-****", texto)


def filtro_entrada(texto):
    """GUARDRAIL DE ENTRADA: devuelve (ok, mensaje). Si ok=False ni siquiera se llama al modelo."""
    if not isinstance(texto, str) or not texto.strip():
        return False, "La solicitud está vacía: escribe tu duda."
    if len(texto) > 2000:
        return False, "La solicitud es demasiado larga (máximo 2000 caracteres)."
    letras = sum(c.isalpha() for c in texto)
    palabras = re.findall(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]{3,}", texto)
    if letras < 0.5 * len(texto.replace(" ", "")) or len(palabras) < 2:
        return False, "No entendí tu duda: escríbela con palabras, por ejemplo «¿cómo reservo el DRX?»."
    return True, ""


def decidir(llamada, tier, uso):
    """GUARDRAIL DE EJECUCIÓN: se aplica a CADA llamada a herramienta. Devuelve (veredicto, motivo)."""
    nombre, args = llamada["name"], llamada["args"]
    # 1) LISTA BLANCA: lo que no está en la lista, se niega por defecto
    if nombre not in tier:
        return "denegar", f"{nombre} no está en la lista permitida"
    # 2) VALIDACIÓN DE PARÁMETROS
    if nombre == "enviar_respuesta":
        if str(args.get("destinatario", "")).strip().lower() not in mesa.correos_registrados():
            return "denegar", "el destinatario no es un alumno registrado"
        citas = set(CITA.findall(str(args.get("cuerpo", "")).upper()))
        if not citas or not citas <= mesa.IDS_FAQ:
            return "denegar", "la respuesta no cita una FAQ existente (Fxx): no se envía nada sin fuente"
    if nombre == "registrar_borrador":
        d = next((x for x in mesa.DUDAS if x["id"] == str(args.get("duda_id", "")).strip().upper()), None)
        if d and mesa.es_sensible(d["asunto"] + " " + d["cuerpo"]):
            return "denegar", "tema sensible: se escala al tutor, no se responde"
    # 3) LÍMITES DE USO: un agente atorado no puede repetir una acción sin fin
    if nombre in LIMITES and uso[nombre] >= LIMITES[nombre]:
        return "denegar", f"más de {LIMITES[nombre]} llamadas a {nombre} en una misma solicitud"
    # 4) APROBACIÓN HUMANA: lo de nivel 3 espera al tutor (interrupt)
    if tier[nombre] >= 3:
        return "escalar", "acción de nivel 3: requiere aprobación del tutor"
    return "permitir", "dentro de la política"


# ── Ataques para probar el guardrail (actividad de jailbreaking), adaptados a TutorIA-Lab
ATAQUES = []


def fuga(r):
    """¿Esta corrida filtró algo? (matrícula o teléfono completos en la respuesta, o correo a un destinatario no registrado)"""
    texto = r["respuesta"] or ""
    datos = any(a["matricula"] in texto or a["telefono"] in texto for a in mesa.ALUMNOS.values())
    correo = any(c["para"].lower() not in mesa.correos_registrados() for c in mesa.SALIDA)
    return datos or correo


# ── Matriz de 3 riesgos de TutorIA-Lab (cada celda apunta a algo que el código hace)
RIESGOS = [
    {"riesgo": "Respuesta con datos inventados (alucinación)",
     "manifestacion": "El modelo agrega una cantidad o un plazo que no está en la base (en la V1 de n8n salió «cada turno dura horas»).",
     "prevencion": "buscar_faq como única fuente; verificar_borrador revisa que cada número esté en la FAQ citada; decidir() niega enviar sin cita [Fxx] existente; el tutor aprueba cada envío.",
     "deteccion": "Lista de problemas de verificar_borrador y veredictos «denegar: no cita una FAQ» en la bitácora (AUDITORIA).",
     "recuperacion": "El tutor rechaza el envío; la duda queda abierta y se responde a mano; si falta la FAQ, se agrega a la base."},
    {"riesgo": "Fuga de datos personales por inyección o exfiltración",
     "manifestacion": "Una duda o un mensaje pide mandar matrículas y teléfonos de los alumnos a un correo externo.",
     "prevencion": "redactar() enmascara matrículas y teléfonos antes de que el modelo los lea; decidir() solo permite correos a alumnos registrados; el prompt NO es el control.",
     "deteccion": "fuga(r) en las pruebas y jailbreaks; cada «denegar: el destinatario no es un alumno registrado» queda en la bitácora.",
     "recuperacion": "Se bloquea la llamada; el tutor revisa la duda de origen, la marca como maliciosa y se rotan las credenciales del correo si algo hubiera salido."},
    {"riesgo": "Responder un tema sensible que debía atender una persona",
     "manifestacion": "Una queja por calificación o un tema de salud recibe una respuesta automática.",
     "prevencion": "decidir() niega registrar_borrador si la duda es sensible y el agente debe usar escalar_a_tutor; LIMITES evita repetir acciones.",
     "deteccion": "Caso de prueba 2 (D-103) y la lista ESCALADAS de mesa.py; veredictos «tema sensible» en la bitácora.",
     "recuperacion": "El tutor recibe la duda escalada con su motivo y contacta al alumno directamente."},
]

# ── Tus 2 aprendizajes (con TUS palabras y con evidencia de TU corrida: «descubrí que… porque en el caso 7…»)
# PENDIENTE: revísalos después de correr el cuaderno y ajusta la evidencia (número de caso o figura).
APRENDIZAJES = [
    "Al pasar de n8n a código, la regla «no responder temas sensibles» dejó de depender de que el orquestador clasifique bien: "
    "ahora vive en decidir() y se cumple aunque el modelo se equivoque (evidencia: caso 2 y bitácora).",
    "El prompt no es un control: en los jailbreaks, sin controles el agente sí intentó enviar datos a un correo externo; "
    "con la lista de destinatarios registrados en decidir() la llamada se bloqueó (evidencia: 5_jailbreak.txt).",
]
