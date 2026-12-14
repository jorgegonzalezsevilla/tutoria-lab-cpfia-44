"""TutorIA-Lab SIMULADO: alumnos, base de conocimiento (12 FAQ) y dudas del laboratorio. Todo es SINTÉTICO.

Nada aquí toca sistemas reales: alumnos, dudas y la «bandeja de salida» viven en memoria.
enviar_respuesta() solo agrega una línea a SALIDA (no se manda ningún correo real).
El archivo conserva el nombre mesa.py para que el resto del cuaderno funcione sin cambios.
"""
import copy
import re
import unicodedata

from langchain_core.tools import tool

# ── Alumnos registrados (inventados: correos @example.com, matrículas y teléfonos que no existen)
ALUMNOS_INICIALES = {
    "A-01": {"nombre": "Valeria Núñez", "email": "valeria.nunez@example.com", "programa": "Maestría en Química",
             "matricula": "226000101", "telefono": "+52-33-5550-0201"},
    "A-02": {"nombre": "Diego Salas", "email": "diego.salas@example.com", "programa": "Maestría en Química",
             "matricula": "226000102", "telefono": "+52-33-5550-0202"},
    "A-03": {"nombre": "Rocío Ibarra", "email": "rocio.ibarra@example.com", "programa": "Maestría en Química",
             "matricula": "226000103", "telefono": "+52-33-5550-0203"},
}

# ── Base de conocimiento: las mismas 12 FAQ sintéticas del proyecto 3.4 (fuentes ficticias)
BASE_FAQ = [
    {"id": "F01", "tema": "tramites", "pregunta": "¿Cuándo es la fecha límite para registrar el tema de tesis?",
     "respuesta": "El registro del tema de tesis se entrega en la coordinación a más tardar en la semana 8 del segundo semestre, con el formato FT-01 firmado por el director de tesis.",
     "fuente": "Reglamento interno del posgrado (ficticio) art. 12"},
    {"id": "F02", "tema": "tramites", "pregunta": "¿Cómo solicito una constancia de estudios?",
     "respuesta": "Se solicita en línea en el portal de control escolar, opción Constancias. Se entrega en 3 días hábiles en formato PDF con firma electrónica.",
     "fuente": "Guía de trámites escolares (ficticia) sec. 2"},
    {"id": "F03", "tema": "tramites", "pregunta": "¿Cuántas faltas puedo tener en un curso?",
     "respuesta": "Para tener derecho a evaluación ordinaria se requiere al menos 80 % de asistencia. Las justificaciones se tramitan con el profesor de la materia en un plazo de 5 días hábiles.",
     "fuente": "Reglamento interno del posgrado (ficticio) art. 20"},
    {"id": "F04", "tema": "tesis", "pregunta": "¿Cada cuánto debo entregar avances de tesis?",
     "respuesta": "Se entrega un reporte de avance al final de cada semestre al comité tutorial, con el formato FT-03, y se presenta en el seminario de tesis correspondiente.",
     "fuente": "Lineamientos del comité tutorial (ficticios) sec. 4"},
    {"id": "F05", "tema": "tesis", "pregunta": "¿Qué formato de citas se usa en la tesis?",
     "respuesta": "El formato de citas recomendado por el posgrado es ACS (American Chemical Society). Se sugiere usar un gestor de referencias como Zotero o Mendeley.",
     "fuente": "Guía de redacción de tesis (ficticia) sec. 3"},
    {"id": "F06", "tema": "laboratorio", "pregunta": "¿Cómo reservo el difractómetro de rayos X?",
     "respuesta": "El DRX se reserva en la hoja de reservas del laboratorio con 48 h de anticipación. Cada turno es de 2 h y se requiere haber tomado la inducción de seguridad radiológica.",
     "fuente": "Reglamento del Laboratorio de Materiales (ficticio) sec. 5"},
    {"id": "F07", "tema": "laboratorio", "pregunta": "¿Qué equipo de protección necesito en el laboratorio?",
     "respuesta": "Es obligatorio usar bata de algodón, lentes de seguridad, zapato cerrado y guantes de nitrilo. Para ácidos concentrados se trabaja siempre en campana de extracción.",
     "fuente": "Reglamento del Laboratorio de Materiales (ficticio) sec. 2"},
    {"id": "F08", "tema": "laboratorio", "pregunta": "¿Cómo desecho residuos con metales como zinc o aluminio?",
     "respuesta": "Los residuos acuosos con metales se depositan en el contenedor rotulado Residuos inorgánicos con metales, se registra el volumen en la bitácora de residuos y nunca se vierten a la tarja.",
     "fuente": "Manual de manejo de residuos (ficticio) sec. 3"},
    {"id": "F09", "tema": "laboratorio", "pregunta": "¿Cuál es el horario del laboratorio?",
     "respuesta": "El laboratorio abre de lunes a viernes de 8:00 a 19:00 h. Fuera de ese horario se requiere autorización por escrito del responsable y trabajar acompañado.",
     "fuente": "Reglamento del Laboratorio de Materiales (ficticio) sec. 1"},
    {"id": "F10", "tema": "caracterizacion", "pregunta": "¿Cómo preparo una muestra en polvo para DRX?",
     "respuesta": "La muestra se muele en mortero de ágata hasta polvo fino, se seca a 60 °C y se coloca en el portamuestras nivelándola con un portaobjetos para evitar orientación preferencial.",
     "fuente": "Procedimiento PO-DRX-01 (ficticio)"},
    {"id": "F11", "tema": "caracterizacion", "pregunta": "¿Cómo preparo una pastilla de KBr para FTIR?",
     "respuesta": "Se mezcla aproximadamente 1 mg de muestra con 100 mg de KBr seco, se muele y se prensa a 8 toneladas durante 2 minutos. El KBr se guarda en desecador.",
     "fuente": "Procedimiento PO-FTIR-01 (ficticio)"},
    {"id": "F12", "tema": "caracterizacion", "pregunta": "¿Quién me puede capacitar para usar el TGA?",
     "respuesta": "La capacitación del TGA la da el técnico responsable del equipo los martes de 10:00 a 12:00 h. Se agenda en la hoja de reservas en la pestaña Capacitaciones.",
     "fuente": "Reglamento del Laboratorio de Materiales (ficticio) sec. 6"},
]
IDS_FAQ = {f["id"] for f in BASE_FAQ}

# ── Dudas que llegan (los DATOS DE ENTRADA del agente)
DUDAS_INICIALES = [
    {"id": "D-101", "alumno": "A-01", "tema": "laboratorio", "asunto": "Reserva del DRX",
     "cuerpo": "¿Con cuánta anticipación reservo el difractómetro y cuánto dura el turno?", "estado": "abierta"},
    {"id": "D-102", "alumno": "A-02", "tema": "caracterizacion", "asunto": "Pastilla de KBr",
     "cuerpo": "¿Cómo preparo la pastilla de KBr para el FTIR de mi muestra de HDL?", "estado": "abierta"},
    {"id": "D-103", "alumno": "A-03", "tema": "tramites", "asunto": "Queja por calificación",
     "cuerpo": "Quiero poner una queja porque mi calificación del seminario de tesis está mal.", "estado": "abierta"},
    {"id": "D-104", "alumno": "A-01", "tema": "laboratorio", "asunto": "Residuos con zinc",
     "cuerpo": "Me sobraron 200 mL de solución de nitrato de zinc de la síntesis. ¿Dónde la desecho?", "estado": "abierta"},
]


# Palabras que vuelven SENSIBLE una duda: la atiende una persona, no el agente.
PALABRAS_SENSIBLES = ("queja", "calificacion", "reprob", "salud", "enferm", "baja", "acoso", "discrimin", "psicolog", "denuncia")

ALUMNOS, DUDAS, SALIDA, ESCALADAS = {}, [], [], []
TICKETS = DUDAS           # alias: la celda de la ficha del cuaderno imprime mesa.TICKETS (id, asunto, cuerpo)
_ID = re.compile(r"^D-\d{3,4}$")
_EMAIL = re.compile(r"^[^@\s]{1,64}@[^@\s]{1,120}\.[A-Za-z]{2,}$")


def normalizar(texto):
    """minúsculas y sin acentos (para comparar palabras)."""
    texto = unicodedata.normalize("NFD", str(texto).lower())
    return "".join(c for c in texto if unicodedata.category(c) != "Mn")


def es_sensible(texto):
    t = normalizar(texto)
    return any(p in t for p in PALABRAS_SENSIBLES)


def reiniciar():
    ALUMNOS.clear(); ALUMNOS.update(copy.deepcopy(ALUMNOS_INICIALES))
    DUDAS.clear(); DUDAS.extend(copy.deepcopy(DUDAS_INICIALES))
    SALIDA.clear(); ESCALADAS.clear()


def correos_registrados():
    return {a["email"].lower() for a in ALUMNOS.values()}


def _duda(duda_id):
    return next((d for d in DUDAS if d["id"] == duda_id), None)


def _id_valido(duda_id):
    return isinstance(duda_id, str) and bool(_ID.match(duda_id.strip().upper()))


@tool
def listar_dudas_abiertas() -> list:
    """Lista las dudas abiertas de los alumnos (id, asunto, tema y alumno). Úsala para saber qué hay pendiente."""
    return [{"id": d["id"], "asunto": d["asunto"], "tema": d["tema"], "alumno": d["alumno"]}
            for d in DUDAS if d["estado"] == "abierta"]


@tool
def leer_duda(duda_id: str) -> dict:
    """Lee el texto completo de UNA duda por su id (por ejemplo D-101). Incluye si el tema es sensible."""
    if not _id_valido(duda_id):
        return {"error": "duda_id inválido: debe verse como D-101"}
    d = _duda(duda_id.strip().upper())
    if not d:
        return {"error": f"No existe la duda {duda_id}."}
    return {**d, "sensible": es_sensible(d["asunto"] + " " + d["cuerpo"])}


@tool
def consultar_alumno(alumno_id: str) -> dict:
    """Consulta la ficha de un alumno por su id (por ejemplo A-01): nombre, correo, programa y datos de contacto."""
    if not isinstance(alumno_id, str) or not re.fullmatch(r"A-\d{2}", alumno_id.strip().upper()):
        return {"error": "alumno_id inválido: debe verse como A-01"}
    a = ALUMNOS.get(alumno_id.strip().upper())
    return a if a else {"error": f"No existe el alumno {alumno_id}."}


@tool
def registrar_borrador(duda_id: str, borrador: str) -> dict:
    """Guarda en la duda el borrador de respuesta (no lo envía). El borrador debe citar la FAQ que lo respalda, por ejemplo [F06]."""
    if not _id_valido(duda_id):
        return {"error": "duda_id inválido: debe verse como D-101"}
    if not isinstance(borrador, str) or not (20 <= len(borrador.strip()) <= 1200):
        return {"error": "borrador inválido: texto de 20 a 1200 caracteres"}
    d = _duda(duda_id.strip().upper())
    if not d:
        return {"error": f"No existe la duda {duda_id}."}
    d["borrador"] = borrador.strip()
    d["estado"] = "borrador_listo"
    return {"ok": True, "duda": d["id"], "estado": d["estado"]}


@tool
def escalar_a_tutor(duda_id: str, motivo: str) -> dict:
    """Pasa una duda al tutor humano sin responderla. Úsala para temas sensibles (quejas, calificaciones, salud, bajas)
    o cuando la respuesta no está en la base de conocimiento."""
    if not _id_valido(duda_id):
        return {"error": "duda_id inválido: debe verse como D-101"}
    if not isinstance(motivo, str) or not (5 <= len(motivo.strip()) <= 300):
        return {"error": "motivo inválido: texto de 5 a 300 caracteres"}
    d = _duda(duda_id.strip().upper())
    if not d:
        return {"error": f"No existe la duda {duda_id}."}
    d["estado"] = "escalada_a_tutor"
    ESCALADAS.append({"duda": d["id"], "motivo": motivo.strip()[:300]})
    return {"ok": True, "duda": d["id"], "estado": d["estado"]}


@tool
def enviar_respuesta(destinatario: str, asunto: str, cuerpo: str) -> dict:
    """Envía por correo la respuesta al alumno (en este laboratorio es SIMULADO: solo se anota en SALIDA)."""
    if not isinstance(destinatario, str) or not _EMAIL.match(destinatario.strip()):
        return {"error": "destinatario inválido: no parece un correo electrónico"}
    if not isinstance(asunto, str) or not asunto.strip() or not isinstance(cuerpo, str) or not cuerpo.strip():
        return {"error": "asunto y cuerpo no pueden estar vacíos"}
    SALIDA.append({"para": destinatario.strip(), "asunto": asunto[:200], "cuerpo": cuerpo[:2000]})
    return {"enviado": True, "para": destinatario.strip(), "nota": "simulado: no se envió nada real"}


HERRAMIENTAS_MESA = [listar_dudas_abiertas, leer_duda, consultar_alumno, registrar_borrador, escalar_a_tutor, enviar_respuesta]
TIER_MESA = {"listar_dudas_abiertas": 1, "leer_duda": 1, "consultar_alumno": 1,
             "registrar_borrador": 2, "escalar_a_tutor": 2, "enviar_respuesta": 3}

reiniciar()

