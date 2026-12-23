import html
import json
import re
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
            tandas_ok.append(
                {
                    "id": str(item.get("id") or f"tanda_{idx}"),
                    "propietario": str(item.get("propietario") or ""),
                    "nombre_propietario": str(item.get("nombre_propietario") or item.get("propietario") or "Usuario"),
                    "nombre": str(item.get("nombre") or ""),
                    "fecha_hora": str(item.get("fecha_hora") or ""),
                    "df": pd.DataFrame(registros).reset_index(drop=True),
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


def limpiar_html_ficha(raw_html: str) -> str:
    txt = re.sub(r"<style.*?>.*?</style>|<script.*?>.*?</script>", " ", str(raw_html or ""), flags=re.DOTALL | re.IGNORECASE)
    txt = re.sub(r"<[^>]+>", " ", txt)
    txt = html.unescape(txt)
    return re.sub(r"\s+", " ", txt).strip()


def extraer_fragmento_administracion(texto_doc: str) -> str:
    if not texto_doc:
        return ""
    m = re.search(
        r"(?:4\.2\.?\s*Posolog[íi]a\s+y\s+forma\s+de\s+administraci[óo]n|3\.\s*C[óo]mo\s+tomar\s+[^\n.]+|C[óo]mo\s+tomar\s+y\s+usar\s+[^\n.]+)"
        r"(.*?)(?=(?:4\.3\.?\s*Contraindicaciones|4\.4\.?\s*Advertencias|4\.?\s*Posibles\s+efectos\s+adversos|5\.\s*Conservaci[óo]n|$))",
        texto_doc,
        flags=re.IGNORECASE | re.DOTALL,
    )
    fragmento = m.group(1).strip() if m else texto_doc
    return re.sub(r"\s+", " ", fragmento)[:2200].strip()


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

    motivo_limpio = (motivo or "").strip()
    m_txt = (
        f" ({motivo_limpio.lower()})"
        if motivo_limpio and sin_tildes(motivo_limpio) not in {"no especificado", "revisar detalle de la alerta"}
        else ""
    )
    tipo_txt = str(tipo or "precaución").lower()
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
