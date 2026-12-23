import html
import json
import re
from datetime import datetime
from pathlib import Path
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Analizador de Alertas NODOFARMA",
    page_icon="💊",
    layout="wide",
)

CLAVE_FARMACIAS_DEFECTO = "COFTE2026"
ADMIN_USUARIO_DEFECTO = "CRISTINA"
RUTA_TANDAS = Path(__file__).resolve().parent / "tandas_guardadas.json"
RUTA_CACHE_FICHAS = Path(__file__).resolve().parent / "fichas_cima_cache.json"

FARMACIAS_44001_44107 = {
    "44001": "ISABEL SAN BENITO MIR",
    "44002": "IGNACIO RIVAS ESTABEN",
    "44003": "DAVID GRANERO GARCÍA",
    "44004": "ANDREA REPOLLES PIAZUELO",
    "44005": "FCIA. CARELA QUILEZ C.B.",
    "44006": "CARLOS ESTEVAN MARTINEZ",
    "44007": "Fcia C.B. ESPALLARGAS-MUÑOZ",
    "44008": "FCIA. ABRIL C.B.",
    "44009": "ROSA Mª VICENT JUAN",
    "44010": "CRISTINA REIG PALMÍ",
    "44011": "RAQUEL DOMINGUEZ NAVARRO",
    "44012": "RAQUEL MARCO ALMAZAN",
    "44013": "MARTA LÁZARO NAVARRO",
    "44014": "ANGEL RESA VICENTE",
    "44015": "Mª CARMEN VALERO ARENÓS",
    "44016": "MARTA GISBERT GARZARAN",
    "44017": "SILVIA GARCIA LUENGO",
    "44018": "NAHUM CALACEIT PASTOR",
    "44019": "Mª PILAR NAVARRO RUBIO",
    "44020": "CARMEN HERNAIZ LORCA",
    "44021": "OLGA BERNAL TORRES",
    "44022": "JOSE FCO. SEGARRA BOIX",
    "44023": "RAFAEL MOLINOS SANCHO",
    "44024": "CARMEN MARÍA PÉREZ CORES",
    "44025": "IGNACIO GALLEGO FUENTES",
    "44026": "TOMAS TENA MALLEN",
    "44027": "ELENA VOICU ANDREI",
    "44028": "CRISTINA GARZARAN RUEDA",
    "44029": "FCIA. GINER C.B.",
    "44030": "NIEVES GIL COLLADO",
    "44031": "Mª ASUNCION DOSSET RODRIGUEZ",
    "44032": "Sin asignar (32)",
    "44033": "Sin asignar (33)",
    "44034": "ENCARNACIÓN CARDO PRATS",
    "44035": "ROSA Mª SORIANO MILIAN",
    "44036": "JOSÉ LUIS MONTESINOS GUZMAN",
    "44037": "Mª PILAR ALCALA HERNANDEZ",
    "44038": "Sin asignar (38)",
    "44039": "SANTIAGO BORRÁS TORTAJADA",
    "44040": "LUCÍA FUENTES BELTRÁN",
    "44041": "ERIKA ROJANO PEGUERO",
    "44042": "ELENA DOMÍNGUEZ CARDONA",
    "44043": "RAQUEL GINER SANCHO",
    "44044": "Sin asignar (44)",
    "44045": "AMPARO BARBERA SOLDADO",
    "44046": "MARIA TENA LEDESMA",
    "44047": "Mª LUISA GARCIA CALVO",
    "44048": "IGNACIO GARGALLO PASCUAL",
    "44049": "MARTA DOSSET CLAVERÍA",
    "44050": "JUDITH ONTOJA RODRIGUEZ",
    "44051": "EVA MARIA CALATAYUD GOMEZ",
    "44052": "INMACULADA ALEPUZ TUDELA",
    "44053": "MARÍA GUILLÉN ALVIRA",
    "44054": "MARIANO ANTº GIMENEZ ZURIAGA",
    "44055": "FARMACIA TORICO 13 C.B.",
    "44056": "ANA LAFUENTE MUÑOZ",
    "44057": "CARMEN MATEO BONO",
    "44058": "BEATRIZ TELLO ROCA",
    "44059": "DANIEL MARCO MARTIN",
    "44060": "Mª TERESA TORTAJADA MARTINEZ",
    "44061": "Mª LUISA SANCHIS GASCO",
    "44062": "ESTHER ESCORIHUELA GALINDO",
    "44063": "FARMACIA OPTICA VALDERROBRES C.B.",
    "44064": "ANA IULIANA AMBRUS",
    "44065": "BELEN GALVE MARTIN",
    "44066": "ROSA DEL CARMEN SORLI RODA",
    "44067": "ELISA DOBÓN PÉREZ",
    "44068": "CAYETANO GIL HERNANDEZ",
    "44069": "ANA ISABEL ROMERO PEREZ",
    "44070": "FCIA. BEATRIZ PEREZ-ELENA PEREZ, S.C.",
    "44071": "ANA ISABEL ANTON GILABERT",
    "44072": "SILVIA GOMEZ CATALAN",
    "44073": "CANDELA MARTÍNEZ AUCEJO",
    "44074": "Mª ELENA BEL ROÉ",
    "44075": "Mª JOSE VILLAFRANCA DOIZ",
    "44076": "MANUELA VICENTE JUDEZ",
    "44077": "CARMEN BERNUZ MARTÍNEZ",
    "44078": "MARÍA CLAVERA TARRAGÓ",
    "44079": "NURIA COLOMER GARCIA",
    "44080": "ANA VERDECHO SANCHO",
    "44081": "ANGELA FUENTES GUADALAJARA",
    "44082": "Sin asignar (82)",
    "44083": "JUAN SANCHEZ RECUENCO",
    "44084": "PABLO RUBIO ALIAGA",
    "44085": "Mª TERESA GARCÍA CUBEDO",
    "44086": "ENCARNACION CASES CULLA",
    "44087": "CRISTINA FERNÁNDEZ FDEZ. DE LARREA",
    "44088": "DESAMPARADOS ESTELLES MONTESINOS",
    "44089": "MARTA ITUERO GARCÍA",
    "44090": "JUAN PEDRO DEL ÁGUILA MARTÍN",
    "44091": "JUAN VICTORIA BOSCA",
    "44092": "JOSE ANGEL EJARQUE VILLORO",
    "44093": "Mª ISABEL BERTOMEU BARRERES",
    "44094": "Mª PAZ PIQUER MELENDEZ",
    "44095": "VICENTA VILA ALEIXANDRE",
    "44096": "PABLO PEIRO LLORET",
    "44097": "MONTSERRAT ALLOZA FERRER",
    "44098": "Mª REYES MONSONIS PEIRATS",
    "44099": "ENCARNACION YUSTE PLUMED",
    "44100": "FRANCISCO ANTº. CASAMAYOR SEBASTIA",
    "44101": "MARTA ABAD HOGELAND",
    "44102": "Sin asignar (102)",
    "44103": "Sin asignar (103)",
    "44104": "Mª CARMEN ROZALEN ESCRICHE",
    "44105": "ANTONIO HERNANDEZ TORRES",
    "44106": "NOELI MUÑOZ GIMENEZ",
    "44107": "Mª FRANCISCA MUÑOZ ESPILEZ",
    "PRUEBA": "FARMACIA DE PRUEBA",
}

PRINCIPIOS_CONOCIDOS = {
    "eliquis": "apixabán",
    "apixaban": "apixabán",
    "celecoxib": "celecoxib",
    "xarelto": "rivaroxabán",
    "pradaxa": "dabigatrán",
    "sintrom": "acenocumarol",
    "aldocumar": "warfarina",
    "valsartan": "valsartán",
    "hidroclorotiazida": "hidroclorotiazida",
    "somazina": "citicolina",
    "citicolina": "citicolina",
    "metamizol": "metamizol",
    "alendronico": "ácido alendrónico",
    "furosemida": "furosemida",
    "bisoprolol": "bisoprolol",
    "nitrofix": "nitroglicerina",
    "alipza": "pitavastatina",
    "trajenta": "linagliptina",
    "citalopram": "citalopram",
    "alopurinol": "alopurinol",
    "acfol": "ácido fólico",
    "zaldiar": "tramadol y paracetamol",
    "tramadol": "tramadol",
    "paracetamol": "paracetamol",
    "eutirox": "levotiroxina",
    "levotiroxina": "levotiroxina",
    "aterina": "sulodexida",
    "sulodexida": "sulodexida",
    "rybelsus": "semaglutida",
    "semaglutida": "semaglutida",
    "noctamid": "lormetazepam",
    "lormetazepam": "lormetazepam",
    "simvastatina": "simvastatina",
}

FINAL_INCOMPLETO_RE = re.compile(
    r"(?:\.{2,}|\b(?:con|por|en|de|a|para|sin|mediante|ante|segun|y|o|e|u|como|que|"
    r"suelen|suele|pueden|puede|podrian|podria|del|al|la|el|los|las|un|una|unos|unas|"
    r"sus|su|entre|sobre|hacia|hasta|desde|tras|durante|mientras|porque|aunque|si))\s*$",
    re.IGNORECASE,
)

PATRON_INICIO_ALERTA = re.compile(
    r"(?:^|\n)[ \t]*(?:image|img|icono|icon)?[ \t]*"
    r"(INTERACCI[ÓO]N|CONTRAINDICACI[ÓO]N|PRECAUCI[ÓO]N|REACCI[ÓO]N\s+ADVERSA|DUPLICIDAD)",
    re.IGNORECASE,
)

FORMAS_FARMACEUTICAS = (
    r"COMPRIMIDOS\s+RECUBIERTOS(?:\s+CON\s+PELICULA)?|"
    r"COMPRIMIDOS\s+BUCODISPERSABLES|"
    r"COMPRIMIDOS\s+EFERVESCENTES|"
    r"COMPRIMIDOS\s+MASTICABLES|"
    r"COMPRIMIDOS\s+DISPERSABLES|"
    r"COMPRIMIDOS\s+LIBERACION\s+PROLONGADA|"
    r"COMPRIMIDOS|"
    r"CAPSULAS\s+DURAS|"
    r"CAPSULAS\s+BLANDAS|"
    r"CAPSULAS\s+GASTRORRESISTENTES|"
    r"CAPSULAS|"
    r"SOBRES\s+MONODOSIS|"
    r"SOBRES|"
    r"SOLUCION\s+ORAL|"
    r"SOLUCION\s+INYECTABLE|"
    r"SUSPENSION\s+ORAL|"
    r"GOTAS\s+ORALES|"
    r"PARCHES\s+TRANSDERMICOS|"
    r"INHALADOR|"
    r"COLIRIO|"
    r"POMADA|"
    r"CREMA|"
    r"GEL|"
    r"JARABE"
)

PATRON_CORTE_FORMA = re.compile(rf"({FORMAS_FARMACEUTICAS})(?=[A-ZÁÉÍÓÚÑ0-9])")
PATRON_COLORES_MULTI = ["#D6EAF8", "#E8DAEF"]
ORDEN_TIPOS = ["Interacción", "Contraindicación", "Precaución", "Reacción adversa", "Duplicidad"]


def leer_secreto(clave: str, defecto: str = "") -> str:
    try:
        secrets_obj = getattr(st, "secrets", None)
        if secrets_obj is not None and clave in secrets_obj:
            val = secrets_obj[clave]
            if val is not None and str(val).strip():
                return str(val).strip()
    except Exception:
        pass
    return defecto


def obtener_clave_farmacias() -> str:
    return leer_secreto("CLAVE_FARMACIAS", CLAVE_FARMACIAS_DEFECTO)


def obtener_clave_admin() -> str:
    for k in ("ADMIN_PASSWORD", "ADMIN_CLAVE", "APP_PASSWORD"):
        val = leer_secreto(k, "")
        if val:
            return val
    return obtener_clave_farmacias()


# --- Configuración de OpenAI ---
def obtener_api_key_openai() -> str:
    """Lee la clave exclusivamente desde los secretos/variables de entorno."""
    clave = leer_secreto("OPENAI_API_KEY", "")
    if clave:
        return clave
    try:
        import os
        return os.environ.get("OPENAI_API_KEY", "").strip()
    except Exception:
        return ""


def obtener_modelo_openai() -> str:
    return leer_secreto("OPENAI_MODEL", "gpt-4.1-mini")


def generar_resumen_con_ia(tipo: str, farmacos: str, motivo: str, detalle: str) -> dict:
    """Genera dos resúmenes separados: motivo principal y otras precauciones."""
    api_key = obtener_api_key_openai()
    if not api_key:
        raise RuntimeError("No está configurada OPENAI_API_KEY. Añádela en los Secrets de Streamlit antes de analizar.")

    try:
        from openai import OpenAI
    except ImportError as exc:
        raise RuntimeError("Falta instalar el paquete openai. Añade 'openai' a requirements.txt y vuelve a desplegar.") from exc

    detalle_completo = str(detalle or "").strip()
    motivo_original = str(motivo or "").strip()
    if not detalle_completo and not motivo_original:
        return {
            "Resumen del motivo": "El texto original no aporta información suficiente para explicar el motivo de la alerta.",
            "Otras precauciones": "El texto original no contiene otras precauciones que puedan resumirse."
        }
instrucciones = """Eres un asistente especializado en resumir alertas farmacológicas de NODOFARMA para farmacéuticos.

Debes analizar cuidadosamente el texto completo y devolver exclusivamente un JSON válido con dos campos: resumen_motivo y otras_precauciones.

PROCESO DE ANÁLISIS:
Antes de redactar, identifica qué información del texto corresponde directamente al MOTIVO ORIGINAL. No confundas el motivo con el nombre del medicamento ni con el conjunto de advertencias de su ficha técnica.

1. resumen_motivo:
- Explica qué riesgo, efecto o precaución concreta describe el texto para el motivo original.
- Busca y utiliza todos los fragmentos relacionados con ese motivo, aunque aparezcan en diferentes partes del texto.
- Incluye los mecanismos, consecuencias, circunstancias y matices que estén expresamente descritos.
- No te limites a repetir el nombre del motivo.
- No utilices frases genéricas como "valora el estado actual del paciente" o "conviene prestar atención".
- No repitas el nombre del medicamento ni copies literalmente párrafos completos.
- Redacta un resumen específico, informativo y comprensible.
- Si el texto no explica suficientemente la relación con el motivo, indícalo expresamente. No inventes una explicación.

2. otras_precauciones:
- Recoge las demás advertencias del texto que no estén relacionadas directamente con el motivo principal.
- Incluye enfermedades, contraindicaciones, situaciones especiales, interacciones, controles y riesgos que aparezcan expresamente.
- Agrupa las advertencias relacionadas para facilitar la lectura.
- No elimines información clínica importante por intentar acortar el texto.
- Si no hay otras advertencias relevantes, escribe: "No se describen otras precauciones relevantes en el texto de esta alerta."

REGLAS:
- Utiliza exclusivamente la información facilitada.
- No añadas conocimientos médicos externos ni recomendaciones propias.
- Respeta expresiones como puede, podría, contraindicado, requiere vigilancia o se recomienda.
- No transformes precauciones en contraindicaciones.
- No asignes niveles de gravedad.
- No inventes datos ni completes información ausente.
- Utiliza español claro, profesional y natural.
- Evita repetir la misma información en los dos campos.
- El resumen del motivo debe ser breve, pero incluir todos los matices importantes.
- Las otras precauciones pueden ser más extensas cuando el texto lo requiera.

FORMATO DE RESPUESTA:
Devuelve únicamente un JSON válido con esta estructura:
{
  "resumen_motivo": "Resumen específico del motivo principal",
  "otras_precauciones": "Resumen de las demás advertencias"
}
"""
    entrada = (
        f"TIPO DE ALERTA: {tipo}\nFÁRMACO(S): {farmacos}\n"
        f"MOTIVO ORIGINAL: {motivo_original or 'No especificado'}\n\n"
        f"TEXTO COMPLETO DE LA ALERTA:\n{detalle_completo or 'No hay detalle adicional.'}"
    )

    cliente = OpenAI(api_key=api_key, timeout=60.0, max_retries=2)
    respuesta = cliente.responses.create(
        model=obtener_modelo_openai(),
        instructions=instrucciones,
        input=entrada,
        max_output_tokens=900,
        store=False,
    )
    salida = (getattr(respuesta, "output_text", "") or "").strip()
    if not salida:
        raise RuntimeError("OpenAI no ha devuelto un resumen. Revisa la alerta e inténtalo de nuevo.")

    try:
        datos = json.loads(salida)
    except json.JSONDecodeError:
        # Recupera el objeto si el modelo ha añadido accidentalmente texto alrededor.
        coincidencia = re.search(r"\{.*\}", salida, flags=re.DOTALL)
        if not coincidencia:
            raise RuntimeError("La respuesta de OpenAI no tiene el formato esperado. Vuelve a intentarlo.")
        datos = json.loads(coincidencia.group(0))

    resumen_motivo = str(datos.get("resumen_motivo", "")).strip()
    otras = str(datos.get("otras_precauciones", "")).strip()
    if not resumen_motivo:
        raise RuntimeError("OpenAI no ha generado el resumen del motivo principal.")
    if not otras:
        otras = "No se han identificado otras precauciones relevantes en el texto de la alerta."
    if texto_esta_cortado(detalle_completo):
        otras += " El texto original parece estar incompleto."
    return {"Resumen del motivo": resumen_motivo, "Otras precauciones": otras}


def generar_resumenes_ia_dataframe(df: pd.DataFrame, progreso=None) -> pd.DataFrame:
    """Genera los dos resúmenes de cada alerta; no guarda resultados parciales si falla una llamada."""
    resultado = df.copy()
    resumenes_motivo = []
    otras_precauciones = []
    total = len(resultado)
    for i, fila in resultado.iterrows():
        resumen = generar_resumen_con_ia(
            str(fila.get("Tipo", "")),
            str(fila.get("Fármacos", "")),
            str(fila.get("Motivo", "")),
            str(fila.get("Detalle", "")),
        )
        resumenes_motivo.append(resumen["Resumen del motivo"])
        otras_precauciones.append(resumen["Otras precauciones"])
        if progreso is not None:
            progreso(len(resumenes_motivo) / total, text=f"Generando resúmenes IA: {len(resumenes_motivo)} de {total}")
    resultado["Resumen del motivo"] = resumenes_motivo
    resultado["Otras precauciones"] = otras_precauciones
    return resultado


def cargar_tandas_disco() -> list[dict]:
    try:
        if not RUTA_TANDAS.exists():
            return []
        raw = json.loads(RUTA_TANDAS.read_text(encoding="utf-8"))
        if not isinstance(raw, list):
            return []
        tandas_ok = []
        for idx, item in enumerate(raw):
            if not isinstance(item, dict):
                continue
            registros = item.get("registros", [])
            if not isinstance(registros, list):
                registros = []
            df_registros = pd.DataFrame(registros).reset_index(drop=True)
            if "Resumen del motivo" not in df_registros.columns and "Resumen" in df_registros.columns:
                df_registros["Resumen del motivo"] = df_registros["Resumen"]
            if "Resumen del motivo" not in df_registros.columns:
                df_registros["Resumen del motivo"] = "Resumen no disponible en esta tanda antigua."
            if "Otras precauciones" not in df_registros.columns:
                df_registros["Otras precauciones"] = "No se generó este apartado en la versión anterior."
            tandas_ok.append(
                {
                    "id": str(item.get("id") or f"tanda_{idx}"),
                    "propietario": str(item.get("propietario") or ""),
                    "nombre_propietario": str(item.get("nombre_propietario") or item.get("propietario") or "Usuario"),
                    "nombre": str(item.get("nombre") or ""),
                    "fecha_hora": str(item.get("fecha_hora") or ""),
                    "df": df_registros,
                }
            )
        return tandas_ok
    except Exception:
        return []


def guardar_tandas_disco(lista_tandas: list[dict]):
    try:
        serializable = []
        for t in lista_tandas:
            df_t = t.get("df")
            registros = df_t.to_dict(orient="records") if isinstance(df_t, pd.DataFrame) else []
            serializable.append(
                {
                    "id": t.get("id", ""),
                    "propietario": t.get("propietario", ""),
                    "nombre_propietario": t.get("nombre_propietario", ""),
                    "nombre": t.get("nombre", ""),
                    "fecha_hora": t.get("fecha_hora", ""),
                    "registros": registros,
                }
            )
        RUTA_TANDAS.write_text(json.dumps(serializable, ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception:
        pass


def cargar_cache_fichas() -> dict:
    try:
        if RUTA_CACHE_FICHAS.exists():
            data = json.loads(RUTA_CACHE_FICHAS.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data
    except Exception:
        pass
    return {}


def guardar_cache_fichas(cache: dict):
    try:
        RUTA_CACHE_FICHAS.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception:
        pass


def autenticar(usuario_entrada: str, clave_entrada: str) -> dict | None:
    u = (usuario_entrada or "").strip()
    p = (clave_entrada or "").strip()
    if not u or not p:
        return None

    admin_user = leer_secreto("ADMIN_USUARIO", ADMIN_USUARIO_DEFECTO)
    if admin_user and u.upper() == admin_user.upper():
        if p == obtener_clave_admin():
            return {
                "username": admin_user.upper(),
                "nombre": leer_secreto("ADMIN_NOMBRE", "Administración"),
                "rol": "admin",
            }
        return None

    u_norm = u.upper() if u.upper() == "PRUEBA" else u
    if u_norm in FARMACIAS_44001_44107:
        if p == obtener_clave_farmacias():
            return {
                "username": u_norm,
                "nombre": f"{u_norm} · {FARMACIAS_44001_44107[u_norm]}",
                "rol": "usuario",
            }
        return None

    return None


def sin_tildes(texto: str) -> str:
    return (
        str(texto or "")
        .lower()
        .replace("á", "a")
        .replace("é", "e")
        .replace("í", "i")
        .replace("ó", "o")
        .replace("ú", "u")
        .replace("ü", "u")
    )


def limpiar_ruido(texto: str) -> str:
    limpio = re.sub(r"Crear\s+incidencia", " ", str(texto or ""), flags=re.IGNORECASE)
    limpio = re.sub(r"Alerta\s+Revisada", " ", limpio, flags=re.IGNORECASE)
    return re.sub(r"\s+", " ", limpio).strip()


def texto_esta_cortado(texto: str) -> bool:
    limpio = re.sub(r"\s+", " ", str(texto or "")).strip()
    if not limpio:
        return False
    return bool(FINAL_INCOMPLETO_RE.search(limpio))


def normalizar_tipo(tipo_raw: str) -> str:
    t = str(tipo_raw or "").upper().strip()
    if "INTERACCI" in t:
        return "Interacción"
    if "CONTRAINDICACI" in t:
        return "Contraindicación"
    if "PRECAUCI" in t:
        return "Precaución"
    if "REACCI" in t:
        return "Reacción adversa"
    if "DUPLICIDAD" in t:
        return "Duplicidad"
    return t.capitalize()


def extraer_bloques(texto_completo: str) -> list:
    texto = str(texto_completo or "").replace("\r\n", "\n").replace("\r", "\n").strip()
    coincidencias = list(PATRON_INICIO_ALERTA.finditer(texto))
    if not coincidencias:
        return []
    bloques = []
    for i, match in enumerate(coincidencias):
        inicio = match.start(1)
        fin = coincidencias[i + 1].start() if i + 1 < len(coincidencias) else len(texto)
        bloques.append((normalizar_tipo(match.group(1)), texto[inicio:fin].strip()))
    return bloques


def separar_elementos_pegados(cadena_encabezado: str) -> list:
    marcada = PATRON_CORTE_FORMA.sub(r"\1|||", cadena_encabezado)
    marcada = re.sub(
        r"(\d+\s*(?:mg|g|mcg|ml|ui|%))\s*(?=[A-ZÁÉÍÓÚÑ]{4,})",
        r"\1|||",
        marcada,
        flags=re.IGNORECASE,
    )
    elementos = []
    for parte in marcada.split("|||"):
        limpia = limpiar_ruido(parte).strip(" -•\t\n")
        if limpia:
            elementos.append(limpia)
    if len(elementos) == 1:
        m_cond = re.search(
            r"^(.*?(?:\b\d+\s*(?:mg|g|mcg|ml|ui|%)\b|"
            r"\b(?:COMPRIMIDOS(?:\s+RECUBIERTOS(?:\s+CON\s+PELICULA)?)?|CAPSULAS|SOBRES|"
            r"SOLUCION\s+ORAL|SUSPENSION\s+ORAL|JARABE|GOTAS\s+ORALES|INHALADOR|COLIRIO|POMADA|CREMA|GEL)\b))\s*"
            r"([A-ZÁÉÍÓÚÑ][A-ZÁÉÍÓÚÑa-záéíóúñ\s]{2,})$",
            elementos[0],
        )
        if m_cond:
            f_part = m_cond.group(1).strip()
            m_part = m_cond.group(2).strip()
            if f_part and m_part:
                return [f_part, m_part]
    return elementos


def detectar_farmaco_sencillo(farmacos: str, cuerpo_low: str) -> str:
    f_low = sin_tildes(farmacos or "")
    for clave, nombre in PRINCIPIOS_CONOCIDOS.items():
        if clave in f_low or clave in cuerpo_low:
            return nombre
    base = (farmacos or "").split("+")[0].strip()
    base = re.sub(
        r"\b\d+(?:[.,]\d+)?\s*(?:mg|g|mcg|microgramos|ml|ui|%)\b.*$",
        "",
        base,
        flags=re.IGNORECASE,
    ).strip()
    return base.lower() if base else "este medicamento"


def extraer_resumen_claro_bloque(tipo: str, motivo: str, cuerpo: str, farmacos: str = "") -> str:
    texto_limpio = re.sub(r"\s+", " ", limpiar_ruido(cuerpo)).strip()
    texto_sin_corchetes = re.sub(r"\[([^\]]+)\]", r"\1", texto_limpio)
    low = sin_tildes(f"{motivo or ''} {texto_sin_corchetes}")
    farmaco = detectar_farmaco_sencillo(farmacos, low)

    frases = []

    if any(k in low for k in ["diabet", "insulina", "hipoglucemiante", "antidiabetic", "glucem"]):
        frases.append(
            f"Prestar especial atención si hay diabetes, ya que {farmaco} puede aumentar las "
            f"necesidades de insulina o de antidiabéticos orales y cambiar el azúcar en sangre; "
            f"conviene controlar la glucemia y ajustar el tratamiento si es necesario."
        )

    if any(
        k in low
        for k in [
            "rabdomiolisis",
            "enfermedad muscular",
            "dolor muscular",
            "debilidad muscular",
            "miopat",
            "hipotiroid",
        ]
    ):
        frases.append(
            f"Con {farmaco} y antecedentes de hipotiroidismo o riesgo muscular, conviene vigilar "
            f"si aparece dolor, debilidad o calambres musculares (sobre todo si el tiroides no "
            f"está bien controlado) y consultar si hay síntomas nuevos o dudas."
        )

    if any(
        k in low
        for k in [
            "cardiovascular",
            "coronaria",
            "angina",
            "hipertension",
            "taquiarrit",
            "insuficiencia cardiaca",
            "aterosclerosis",
            "hipotension",
            "vasculopatia",
            "infarto",
        ]
    ):
        frases.append(
            "Revisar también posibles antecedentes cardiovasculares (como cardiopatía isquémica, "
            "insuficiencia cardíaca, arritmias o cambios en la tensión arterial) y vigilar si "
            "aparecen síntomas o mareos."
        )

    if "osteopor" in low:
        frases.append(
            "Tener en cuenta el riesgo de osteoporosis, especialmente en pacientes mayores o "
            "mujeres posmenopáusicas."
        )

    if any(k in low for k in ["hemorrag", "sangrado", "coagulacion"]):
        frases.append(
            "Vigilar si hay riesgo de sangrados o hematomas y revisar otros tratamientos que "
            "puedan favorecerlos."
        )

    if "reaccion paradoj" in low or "reacciones paradoj" in low:
        frases.append(
            "Vigilar posibles efectos contrarios a lo esperado (como agitación, nerviosismo o "
            "cambios de conducta) y consultar si aparecen síntomas nuevos."
        )

    if any(k in low for k in ["cetoacidosis", "diabetes mellitus tipo 1", "coma diabetico"]):
        frases.append(
            "Comprobar bien el tipo de diabetes, ya que no es adecuado para diabetes tipo 1 ni "
            "para descompensaciones agudas o cetoacidosis (no sustituye a la insulina)."
        )

    if frases:
        return " ".join(frases)

    pistas_defecto = []
    if any(k in low for k in ["rinon", "renal", "creatinina", "aclaramiento"]):
        pistas_defecto.append("cómo está el riñón")
    if any(k in low for k in ["higado", "hepatic", "transaminas"]):
        pistas_defecto.append("cómo está el hígado")
    if any(k in low for k in ["estomago", "gastric", "ulcer", "digestiv", "nause", "diarre", "estrenim"]):
        pistas_defecto.append("si hay molestias digestivas")
    if any(k in low for k in ["mareo", "somnolenc", "sueno", "insomnio", "ansiedad", "animo"]):
        pistas_defecto.append("si hay mareos, cansancio o cambios en el sueño o el ánimo")
    if any(k in low for k in ["interaccion", "asociacion", "concomitant", "junto con"]):
        pistas_defecto.append("si toma otros medicamentos que puedan interferir")

    motivo_limpio = (motivo or "").strip()
    m_txt = (
        f" ({motivo_limpio.lower()})"
        if motivo_limpio and sin_tildes(motivo_limpio) not in {"no especificado", "revisar detalle de la alerta"}
        else ""
    )
    tipo_txt = str(tipo or "precaución").lower()

    if pistas_defecto:
        union_pistas = (
            pistas_defecto[0]
            if len(pistas_defecto) == 1
            else ", ".join(pistas_defecto[:-1]) + " o " + pistas_defecto[-1]
        )
        return (
            f"Alerta de {tipo_txt} con {farmaco}{m_txt}. Conviene revisar {union_pistas} "
            f"y comprobar si hay síntomas nuevos o dudas."
        )

    if tipo_txt == "duplicidad":
        return (
            f"Posible duplicidad con {farmaco}{m_txt}. Comprobar si el paciente ya toma otro "
            f"medicamento igual o con un efecto parecido para no repetir dosis."
        )
    if tipo_txt == "contraindicación":
        return (
            f"Alerta de contraindicación con {farmaco}{m_txt}. Comprobar antes de tomarlo si se "
            f"da la situación indicada en el aviso y consultar si hay dudas."
        )
    return (
        f"Alerta de {tipo_txt} con {farmaco}{m_txt}. "
        f"Revisar cómo está el paciente y si presenta síntomas nuevos o dudas con el tratamiento."
    )


def extraer_resumen(tipo: str, motivo: str, cuerpo: str, farmacos: str = "") -> str:
    cuerpo_limpio = re.sub(r"\s+", " ", str(cuerpo or "")).strip()
    resumen = extraer_resumen_claro_bloque(tipo, motivo, cuerpo_limpio, farmacos).strip()
    if texto_esta_cortado(cuerpo_limpio) and "texto original venía incompleto" not in resumen.lower():
        resumen = f"{resumen} El texto original venía incompleto."
    return resumen


def determinar_grado(tipo: str, motivo: str, cuerpo: str) -> str:
    m_low = sin_tildes(motivo)
    c_low = sin_tildes(cuerpo)
    todo_low = f"{m_low} {c_low}"

    frases_habituales_seguras = [
        "frecuentemente utilizada en clinica",
        "frecuentemente utilizados en clinica",
        "amplia experiencia clinica",
        "bastante segura",
        "bien tolerada",
        "uso habitual",
        "asociacion habitual",
        "sin significacion clinica",
        "poco significativo",
        "riesgo bajo",
    ]
    if tipo in ["Interacción", "Precaución"] and any(f in todo_low for f in frases_habituales_seguras):
        return "Sin importancia"

    m_imp = re.search(
        r"\bIMPORTANCIA\b\s*(.*?)(?=\s*\b(?:MECANISMO|EVIDENCIAS|REFERENCIAS)\b|$)",
        c_low,
    )
    imp_txt = m_imp.group(1) if m_imp else ""

    if imp_txt:
        if any(p in imp_txt for p in ["sin significacion", "poco significativo", "minima", "baja"]):
            return "Sin importancia"
        if "leve" in imp_txt:
            return "Leve"
        if any(p in imp_txt for p in ["moderad", "media"]):
            return "Media"
        if any(p in imp_txt for p in ["muy grave", "mortal", "alta", "contraindicada"]):
            return "Importante"

    if tipo == "Contraindicación":
        return "Importante"

    if tipo == "Precaución":
        if any(
            k in c_low
            for k in [
                "insuficiencia renal severa",
                "insuficiencia hepatica severa",
                "sindrome serotoninergico",
                "depresion respiratoria",
                "cetoacidosis",
            ]
        ):
            return "Importante"
        if any(
            k in c_low
            for k in [
                "convuls",
                "epilep",
                "insuficiencia renal",
                "insuficiencia hepatica",
                "insuficiencia respiratoria",
                "hemorragia",
                "reaccion paradojica",
                "reacciones paradojicas",
            ]
        ):
            return "Media"
        return "Leve"

    if tipo == "Reacción adversa":
        if any(
            k in todo_low
            for k in [
                "anafilax",
                "shock anafilactico",
                "angioedema",
                "stevens-johnson",
                "necrolisis epidermica",
                "agranulocitosis",
                "rabdomiolisis",
            ]
        ):
            return "Importante"
        return "Leve"

    if tipo == "Duplicidad":
        return "Media"

    return "Media"


def parsear_bloque_alerta(tipo: str, bloque_texto: str) -> list:
    lineas_raw = [l.strip() for l in bloque_texto.splitlines() if l.strip()]
    if not lineas_raw:
        return []

    lineas_sin_ruido = [limpiar_ruido(l) for l in lineas_raw]
    lineas = [l for l in lineas_sin_ruido if l]
    if not lineas:
        return []

    primera = re.sub(
        r"^(?:image|img|icono|icon)?\s*"
        r"(INTERACCI[ÓO]N|CONTRAINDICACI[ÓO]N|PRECAUCI[ÓO]N|REACCI[ÓO]N\s+ADVERSA|DUPLICIDAD)\s*",
        "",
        lineas[0],
        flags=re.IGNORECASE,
    ).strip()

    encabezados = []
    if primera:
        encabezados.extend(separar_elementos_pegados(primera))

    cuerpo_lineas = []
    for l in lineas[1:]:
        if (
            len(cuerpo_lineas) == 0
            and len(l) <= 130
            and not l.endswith(".")
            and not re.match(r"^(IMPORTANCIA|MECANISMO|EVIDENCIAS|REFERENCIAS)\b", l, re.IGNORECASE)
        ):
            encabezados.extend(separar_elementos_pegados(l))
        else:
            cuerpo_lineas.append(l)

    cuerpo = limpiar_ruido(" ".join(cuerpo_lineas)).strip()

    if not encabezados:
        return [
            {
                "Tipo": tipo,
                "Fármacos": "No especificado",
                "Motivo": "Revisar detalle de la alerta",
                "Resumen del motivo": extraer_resumen(tipo, "Revisar detalle de la alerta", cuerpo, "No especificado"),
                "Otras precauciones": "Pendiente de generar con IA.",
                "Grado": determinar_grado(tipo, "Revisar detalle de la alerta", cuerpo),
                "Detalle": cuerpo,
            }
        ]

    if tipo == "Interacción":
        if len(encabezados) >= 2:
            farmacos = f"{encabezados[0]} + {encabezados[1]}"
            motivo = " / ".join(encabezados[2:]) if len(encabezados) > 2 else "Interacción farmacológica"
        else:
            farmacos = encabezados[0]
            motivo = "Interacción farmacológica"
        return [
            {
                "Tipo": tipo,
                "Fármacos": farmacos,
                "Motivo": motivo,
                "Resumen del motivo": extraer_resumen(tipo, motivo, cuerpo, farmacos),
                "Otras precauciones": "Pendiente de generar con IA.",
                "Grado": determinar_grado(tipo, motivo, cuerpo),
                "Detalle": cuerpo,
            }
        ]

    if tipo == "Reacción adversa":
        if len(encabezados) >= 2:
            farmacos = encabezados[0]
            motivo = " / ".join(encabezados[1:])
        else:
            farmacos = encabezados[0]
            motivo = "Reacción adversa"
        return [
            {
                "Tipo": tipo,
                "Fármacos": farmacos,
                "Motivo": motivo,
                "Resumen del motivo": extraer_resumen(tipo, motivo, cuerpo, farmacos),
                "Otras precauciones": "Pendiente de generar con IA.",
                "Grado": determinar_grado(tipo, motivo, cuerpo),
                "Detalle": cuerpo,
            }
        ]

    if tipo in ["Contraindicación", "Precaución", "Duplicidad"]:
        if len(encabezados) >= 2:
            farmacos = encabezados[0]
            motivo = " / ".join(encabezados[1:])
        else:
            farmacos = encabezados[0]
            motivo = tipo
        return [
            {
                "Tipo": tipo,
                "Fármacos": farmacos,
                "Motivo": motivo,
                "Resumen del motivo": extraer_resumen(tipo, motivo, cuerpo, farmacos),
                "Otras precauciones": "Pendiente de generar con IA.",
                "Grado": determinar_grado(tipo, motivo, cuerpo),
                "Detalle": cuerpo,
            }
        ]

    return [
        {
            "Tipo": tipo,
            "Fármacos": " / ".join(encabezados),
            "Motivo": tipo,
            "Resumen del motivo": extraer_resumen(tipo, tipo, cuerpo, " / ".join(encabezados)),
                "Otras precauciones": "Pendiente de generar con IA.",
            "Grado": determinar_grado(tipo, tipo, cuerpo),
            "Detalle": cuerpo,
        }
    ]


def analizar_alertas(texto_completo: str) -> pd.DataFrame:
    bloques = extraer_bloques(texto_completo)
    filas = []
    for tipo, bloque_texto in bloques:
        filas.extend(parsear_bloque_alerta(tipo, bloque_texto))
    if not filas:
        return pd.DataFrame(columns=["Tipo", "Fármacos", "Motivo", "Resumen del motivo", "Otras precauciones", "Grado", "Detalle"])
    df = pd.DataFrame(filas)
    df["Tipo"] = pd.Categorical(df["Tipo"], categories=ORDEN_TIPOS, ordered=True)
    df = df.sort_values(["Tipo", "Fármacos"], kind="stable").reset_index(drop=True)
    df["Tipo"] = df["Tipo"].astype(str)
    return df


def construir_mapa_colores(df_visible: pd.DataFrame) -> dict:
    conteo_farmaco = df_visible["Fármacos"].value_counts()
    farmacos_multi = sorted([f for f, cnt in conteo_farmaco.items() if cnt >= 2])
    mapa = {}
    for idx, f in enumerate(farmacos_multi):
        mapa[f] = PATRON_COLORES_MULTI[idx % len(PATRON_COLORES_MULTI)]
    return mapa


def estilizar_tabla_alertas(df_visible: pd.DataFrame):
    mapa_colores = construir_mapa_colores(df_visible)

    def aplicar_estilo_fila(row):
        bg = mapa_colores.get(row["Fármacos"], "")
        if not bg:
            return [""] * len(row)
        return [f"background-color: {bg}; color: #111111;"] * len(row)

    styler = df_visible.style.apply(aplicar_estilo_fila, axis=1)
    try:
        styler = styler.hide(axis="index")
    except Exception:
        pass
    return styler


def obtener_tandas_visibles(usuario: dict) -> list[dict]:
    tandas = st.session_state.get("tandas_guardadas", [])
    if usuario["rol"] == "admin":
        return list(reversed(tandas))
    return [t for t in reversed(tandas) if t.get("propietario") == usuario["username"]]


# --- Sesión ---
if "usuario_actual" not in st.session_state:
    st.session_state.usuario_actual = None
if "tandas_guardadas" not in st.session_state:
    st.session_state.tandas_guardadas = cargar_tandas_disco()
if "cache_fichas_cima" not in st.session_state:
    st.session_state.cache_fichas_cima = cargar_cache_fichas()
if "df_actual" not in st.session_state:
    st.session_state.df_actual = pd.DataFrame(columns=["Tipo", "Fármacos", "Motivo", "Resumen del motivo", "Otras precauciones", "Grado", "Detalle"])
if "tanda_activa_nombre" not in st.session_state:
    st.session_state.tanda_activa_nombre = ""
if "tanda_activa_id" not in st.session_state:
    st.session_state.tanda_activa_id = None

# --- Pantalla de login ---
if st.session_state.usuario_actual is None:
    st.title("💊 Analizador de Alertas NODOFARMA")
    st.caption("Acceso restringido a farmacias (44001–44107 / PRUEBA) y administración.")

    with st.form("form_login", clear_on_submit=False):
        col_u, col_p = st.columns(2)
        with col_u:
            user_input = st.text_input("Usuario o código de farmacia", placeholder="Ej. 44001, PRUEBA o CRISTINA")
        with col_p:
            pass_input = st.text_input("Contraseña", type="password", placeholder="Introduce la contraseña")
        submitted = st.form_submit_button("Entrar", type="primary")

    if submitted:
        sesion = autenticar(user_input, pass_input)
        if sesion:
            st.session_state.usuario_actual = sesion
            st.session_state.df_actual = pd.DataFrame(columns=["Tipo", "Fármacos", "Motivo", "Resumen del motivo", "Otras precauciones", "Grado", "Detalle"])
            st.session_state.tanda_activa_nombre = ""
            st.session_state.tanda_activa_id = None
            st.rerun()
        else:
            st.error("Usuario o contraseña incorrectos.")
    st.stop()

usuario = st.session_state.usuario_actual
es_admin = usuario["rol"] == "admin"

col_cab_izq, col_cab_der = st.columns([5, 1])
with col_cab_izq:
    st.title("💊 Analizador de Alertas NODOFARMA")
    st.caption(f"Sesión iniciada como: **{usuario['nombre']}**")
with col_cab_der:
    st.write("")
    if st.button("Cerrar sesión", use_container_width=True):
        st.session_state.usuario_actual = None
        st.session_state.df_actual = pd.DataFrame(columns=["Tipo", "Fármacos", "Motivo", "Resumen del motivo", "Otras precauciones", "Grado", "Detalle"])
        st.session_state.tanda_activa_nombre = ""
        st.session_state.tanda_activa_id = None
        st.rerun()

st.markdown(
    "Pega el texto copiado desde **NODOFARMA**. El sistema separa las alertas y utiliza inteligencia artificial "
    "para separar la explicación del motivo principal de las demás precauciones descritas en el texto original."
)

st.warning(
    "**Confidencialidad:** el texto de cada alerta se enviará a la API de OpenAI para generar el resumen. "
    "No incluyas nombres, apellidos, DNI, CIP, teléfonos, direcciones ni otros datos que identifiquen al paciente. "
    "Utiliza la herramienta únicamente con información que estés autorizado/a a tratar y conforme a los criterios "
    "de protección de datos establecidos por tu organización."
)
consentimiento_envio_ia = st.checkbox(
    "Confirmo que he revisado el texto y he eliminado los datos personales identificativos antes de enviarlo a OpenAI.",
    value=False,
    key="consentimiento_envio_ia",
)

nombre_tanda_input = st.text_input(
    "Nombre de la tanda / paciente (opcional)",
    value=st.session_state.tanda_activa_nombre,
    placeholder="Ej. Paciente mostrador mañana / Revisión 44001",
)

texto_entrada = st.text_area(
    "Texto de alertas copiado de NODOFARMA",
    height=240,
    placeholder="Pega aquí uno o varios bloques de alertas de NODOFARMA...",
)

col_btn1, col_btn2, col_btn3 = st.columns([2, 2, 4])
with col_btn1:
    analizar_clicked = st.button("🔍 Analizar y guardar tanda", type="primary", use_container_width=True)
with col_btn2:
    limpiar_clicked = st.button("🧹 Limpiar vista actual", use_container_width=True)

if limpiar_clicked:
    st.session_state.df_actual = pd.DataFrame(columns=["Tipo", "Fármacos", "Motivo", "Resumen del motivo", "Otras precauciones", "Grado", "Detalle"])
    st.session_state.tanda_activa_nombre = ""
    st.session_state.tanda_activa_id = None
    st.rerun()

if analizar_clicked:
    if not texto_entrada.strip():
        st.warning("Por favor, pega primero el texto de las alertas.")
    elif not consentimiento_envio_ia:
        st.error("Para generar los resúmenes con IA, confirma primero que has eliminado los datos identificativos del texto.")
    elif not obtener_api_key_openai():
        st.error("No está configurada la clave OPENAI_API_KEY. Configúrala en los Secrets de Streamlit antes de analizar.")
    else:
        df_base = analizar_alertas(texto_entrada)
        if df_base.empty:
            st.error("No se detectaron alertas válidas.")
        else:
            barra_progreso = st.progress(0, text="Preparando alertas para el resumen con IA...")
            try:
                df_resultado = generar_resumenes_ia_dataframe(df_base, progreso=barra_progreso)
                barra_progreso.empty()
            except Exception as exc:
                barra_progreso.empty()
                st.error(f"No se han podido generar todos los resúmenes con OpenAI. No se ha guardado la tanda. Detalle: {exc}")
                st.stop()

            st.session_state.df_actual = df_resultado
            ahora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            nombre_final = nombre_tanda_input.strip() or f"Tanda {datetime.now().strftime('%d/%m %H:%M')}"
            tanda_id = f"{usuario['username']}_{datetime.now().strftime('%Y%m%d%H%M%S%f')}"

            nueva_tanda = {
                "id": tanda_id,
                "propietario": usuario["username"],
                "nombre_propietario": usuario["nombre"],
                "nombre": nombre_final,
                "fecha_hora": ahora,
                "df": df_resultado.copy(),
            }
            st.session_state.tandas_guardadas.append(nueva_tanda)
            guardar_tandas_disco(st.session_state.tandas_guardadas)
            st.session_state.tanda_activa_nombre = nombre_final
            st.session_state.tanda_activa_id = tanda_id
            st.success(f"Tanda **{nombre_final}** guardada ({len(df_resultado)} alertas con resumen IA).")

df_actual = st.session_state.df_actual
if not df_actual.empty:
    if "Resumen del motivo" not in df_actual.columns and "Resumen" in df_actual.columns:
        df_actual["Resumen del motivo"] = df_actual["Resumen"]
    if "Resumen del motivo" not in df_actual.columns:
        df_actual["Resumen del motivo"] = "Resumen no disponible en esta tanda antigua."
    if "Otras precauciones" not in df_actual.columns:
        df_actual["Otras precauciones"] = "No se generó este apartado en la versión anterior."
    st.session_state.df_actual = df_actual

if not df_actual.empty:
    st.subheader(f"Resultado actual{f' — {st.session_state.tanda_activa_nombre}' if st.session_state.tanda_activa_nombre else ''}")

    tipos_disponibles = [t for t in ORDEN_TIPOS if t in df_actual["Tipo"].unique()]
    col_f1, col_f2 = st.columns([2, 2])
    with col_f1:
        filtro_tipo = st.multiselect("Filtrar por tipo", options=tipos_disponibles, default=tipos_disponibles)
    with col_f2:
        filtro_texto = st.text_input("Buscar por fármaco, motivo o resumen", placeholder="Ej. simvastatina, eutirox, diabetes...")

    df_visible = df_actual.copy()
    if filtro_tipo:
        df_visible = df_visible[df_visible["Tipo"].isin(filtro_tipo)]
    if filtro_texto.strip():
        q = sin_tildes(filtro_texto.strip())
        mask = (
            df_visible["Fármacos"].apply(lambda x: q in sin_tildes(x))
            | df_visible["Motivo"].apply(lambda x: q in sin_tildes(x))
            | (df_visible["Resumen del motivo"].apply(lambda x: q in sin_tildes(x)) | df_visible["Otras precauciones"].apply(lambda x: q in sin_tildes(x)))
        )
        df_visible = df_visible[mask]

    df_visible = df_visible.reset_index(drop=True)

    st.dataframe(
        estilizar_tabla_alertas(df_visible[["Tipo", "Fármacos", "Motivo", "Resumen del motivo", "Otras precauciones", "Grado"]]),
        use_container_width=True,
        hide_index=True,
    )

    with st.expander("Consultar el texto original completo de cada alerta"):
        for numero, (_, alerta) in enumerate(df_visible.iterrows(), start=1):
            st.markdown(f"**{numero}. {alerta['Tipo']} · {alerta['Fármacos']}**")
            st.caption(f"Motivo: {alerta['Motivo']}")
            st.write(alerta["Detalle"] or "No se ha conservado detalle adicional.")
            if numero < len(df_visible):
                st.divider()

    csv_bytes = df_visible[["Tipo", "Fármacos", "Motivo", "Resumen del motivo", "Otras precauciones", "Grado", "Detalle"]].to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        "⬇️ Descargar CSV de la vista actual",
        data=csv_bytes,
        file_name=f"alertas_{usuario['username'].lower()}.csv",
        mime="text/csv",
    )

st.divider()
st.subheader("🗂️ Tandas guardadas")

tandas_visibles = obtener_tandas_visibles(usuario)
if not tandas_visibles:
    st.info("Aún no hay tandas guardadas.")
else:
    for t in tandas_visibles:
        cant = len(t["df"]) if isinstance(t.get("df"), pd.DataFrame) else 0
        cab = f"**{t['nombre']}** · {t['fecha_hora']} · {cant} alertas"
        if es_admin:
            cab += f" · *{t.get('nombre_propietario', t.get('propietario', ''))}*"
        c1, c2, c3 = st.columns([6, 1.5, 1.5])
        with c1:
            st.markdown(cab)
        with c2:
            if st.button("Cargar", key=f"cargar_{t['id']}", use_container_width=True):
                st.session_state.df_actual = t["df"].copy()
                st.session_state.tanda_activa_nombre = t["nombre"]
                st.session_state.tanda_activa_id = t["id"]
                st.rerun()
        with c3:
            if st.button("Borrar", key=f"borrar_{t['id']}", use_container_width=True):
                st.session_state.tandas_guardadas = [
                    x for x in st.session_state.tandas_guardadas if x["id"] != t["id"]
                ]
                guardar_tandas_disco(st.session_state.tandas_guardadas)
                if st.session_state.tanda_activa_id == t["id"]:
                    st.session_state.df_actual = pd.DataFrame(columns=["Tipo", "Fármacos", "Motivo", "Resumen del motivo", "Otras precauciones", "Grado", "Detalle"])
                    st.session_state.tanda_activa_nombre = ""
                    st.session_state.tanda_activa_id = None
                st.rerun()
