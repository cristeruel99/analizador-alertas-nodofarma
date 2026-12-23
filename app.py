import html
import json
import re
import urllib.parse
from datetime import datetime
from pathlib import Path
import pandas as pd
import requests
import streamlit as st
import streamlit.components.v1 as components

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

GRUPOS_TERAPEUTICOS = {
    "anticoagul": "anticoagulación y riesgo de sangrado",
    "apixaban": "anticoagulación y riesgo de sangrado",
    "rivaroxaban": "anticoagulación y riesgo de sangrado",
    "dabigatran": "anticoagulación y riesgo de sangrado",
    "acenocumarol": "anticoagulación y riesgo de sangrado",
    "warfarina": "anticoagulación y riesgo de sangrado",
    "sulodexida": "riesgo de sangrado y trastornos de la coagulación",
    "ibuprofeno": "función gastrointestinal, renal y cardiovascular",
    "naproxeno": "función gastrointestinal, renal y cardiovascular",
    "celecoxib": "función gastrointestinal, renal y cardiovascular",
    "enalapril": "presión arterial, función renal y potasio",
    "ramipril": "presión arterial, función renal y potasio",
    "losartan": "presión arterial, función renal y potasio",
    "valsartan": "presión arterial, función renal y potasio",
    "furosemida": "hidratación, electrolitos, función renal y tensión arterial",
    "espironolactona": "potasio sérico, función renal y tensión arterial",
    "levotiroxina": "control glucémico, antecedentes cardiovasculares y osteoporosis",
    "semaglutida": "control glucémico, tipo de diabetes y tolerancia digestiva",
    "lormetazepam": "sedación, caídas y posibles reacciones paradójicas",
}

TEXTO_VALSARTAN_ESTANDAR = (
    "Revisar la función renal y los niveles de potasio, ya que el valsartán puede provocar un "
    "deterioro de la función renal y un aumento del potasio en sangre. Comprobar también la tensión "
    "arterial, especialmente si el paciente presenta mareos, hipotensión o deshidratación. Prestar "
    "atención a posibles interacciones con IECA (enalapril, ramipril), espironolactona y suplementos "
    "de potasio, por el riesgo de hiperpotasemia, hipotensión y alteración renal."
)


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
            df_t = pd.DataFrame(registros).reset_index(drop=True)
            tandas_ok.append(
                {
                    "id": str(item.get("id") or f"tanda_{idx}"),
                    "propietario": str(item.get("propietario") or ""),
                    "nombre_propietario": str(item.get("nombre_propietario") or item.get("propietario") or "Usuario"),
                    "nombre": str(item.get("nombre") or ""),
                    "fecha_hora": str(item.get("fecha_hora") or ""),
                    "df": df_t,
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


def limpiar_fragmento_cortado(texto: str) -> str:
    limpio = re.sub(r"\s+", " ", str(texto or "")).strip()
    if not limpio:
        return ""
    if limpio.endswith("...") or re.search(
        r"\b(?:con|por|en|de|a|para|sin|mediante|ante|segun|y|o|e|u)\s*$",
        limpio,
        flags=re.IGNORECASE,
    ):
        limpio = re.sub(
            r"(?:\.{3}|\b(?:con|por|en|de|a|para|sin|mediante|ante|segun|y|o|e|u))\s*$",
            "",
            limpio,
            flags=re.IGNORECASE,
        ).strip(" ,;:-")
        return f"{limpio} [texto original incompleto]" if limpio else ""
    return limpio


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


def sintetizar_con_motivo(seccion_limpia: str, motivo: str) -> str:
    oraciones = [o.strip(" .:-") for o in re.split(r"(?<=[.!?])\s+", seccion_limpia) if o.strip(" .:-")]
    if not oraciones:
        return f"Precaución relacionada con {motivo.lower()}."
    cuerpo_oraciones = oraciones[1:] if len(oraciones) > 1 and len(oraciones[0]) < 35 else oraciones
    texto_util = " ".join(cuerpo_oraciones[:2]).strip(" .")
    texto_util = re.sub(
        r"^(?:La\s+administraci[óo]n\s+de\s+[^,]+?,\s*especial?mente\s+por\s+v[íi]a\s+parenteral,\s*|"
        r"Tampoco\s+se\s+aconseja\s+usar\s+[^,]+?en\s+pacientes\s+con\s+|"
        r"Se\s+recomienda\s+[^,]+?,\s*)",
        "",
        texto_util,
        flags=re.IGNORECASE,
    ).strip(" .")
    if len(texto_util) > 170:
        texto_util = re.split(r",\s*tales\s+como\b", texto_util, maxsplit=1, flags=re.IGNORECASE)[0].strip(" .")
    if not texto_util:
        return f"Precaución relacionada con {motivo.lower()}."
    return texto_util[0].upper() + texto_util[1:] + "."


def detectar_etiqueta_farmaco(farmacos: str, cuerpo_norm: str) -> str:
    f_norm = sin_tildes(farmacos or "")
    for clave, desc in PRINCIPIOS_CONOCIDOS.items():
        if clave in f_norm or clave in cuerpo_norm:
            return desc
    nombre_corto = (farmacos.split(" + ")[0].strip() if farmacos else "").strip()
    return nombre_corto if nombre_corto else "este medicamento"


def detectar_enfoque_grupo(farmacos: str, cuerpo_low: str) -> str:
    texto_busqueda = f"{sin_tildes(farmacos or '')} {cuerpo_low}"
    for clave, enfoque in GRUPOS_TERAPEUTICOS.items():
        if clave in texto_busqueda:
            return enfoque
    return ""


def extraer_dato_cuerpo_relevante(cuerpo_sin_corchetes: str, motivo: str) -> str:
    texto = re.sub(r"\b(?:IMPORTANCIA|MECANISMO|EVIDENCIAS|REFERENCIAS)\b\s*:?", " ", cuerpo_sin_corchetes, flags=re.IGNORECASE)
    texto = re.sub(r"\s+", " ", texto).strip(" .:-")
    if not texto or len(texto) < 12:
        return ""
    m_low = sin_tildes(motivo or "")
    t_low = sin_tildes(texto)
    if "angina" in m_low and any(k in t_low for k in ["suicid", "autolesi"]):
        return ""
    if "dislipem" in m_low and "insuficiencia renal" in t_low and len(t_low) < 25:
        return ""
    palabras_m = [
        re.sub(r"[^a-z]", "", sin_tildes(p))
        for p in (motivo or "").split()
        if len(re.sub(r"[^a-z]", "", sin_tildes(p))) >= 4
    ]
    oraciones = [o.strip(" .:-") for o in re.split(r"(?<=[.!?])\s+", texto) if len(o.strip(" .:-")) > 10]
    for p in palabras_m:
        for o in oraciones:
            if p in sin_tildes(o):
                limpia = limpiar_fragmento_cortado(o)
                if not limpia:
                    return ""
                if not limpia.endswith(".") and "[texto original incompleto]" not in limpia:
                    limpia += "."
                return limpia if len(limpia) <= 220 else limpia[:217].rsplit(" ", 1)[0] + "..."
    primera = limpiar_fragmento_cortado(oraciones[0] if oraciones else texto)
    if not primera:
        return ""
    if not primera.endswith(".") and "[texto original incompleto]" not in primera:
        primera += "."
    return primera if len(primera) <= 220 else primera[:217].rsplit(" ", 1)[0] + "..."


def formatear_lista_es(items: list[str]) -> str:
    if not items:
        return ""
    if len(items) == 1:
        return items[0]
    return ", ".join(items[:-1]) + " y " + items[-1]


def texto_aviso_corte(dato_cuerpo: str, cuerpo_limpio: str = "") -> str:
    if "[texto original incompleto]" in (dato_cuerpo or "") or "[texto original incompleto]" in (cuerpo_limpio or ""):
        return " El texto original de la alerta aparece incompleto."
    return ""


def resumir_alerta_valsartan(tipo: str, motivo: str, cuerpo_sin_corchetes: str, dato_cuerpo: str = "") -> str:
    c_low = sin_tildes(cuerpo_sin_corchetes)
    m_low = sin_tildes(motivo or "")

    matices = []
    if any(k in c_low for k in ["insuficiencia cardiaca", "cirrosis", "estenosis", "hipertension renal", "renovascular"]):
        matices.append("mayor atención si existe insuficiencia cardíaca, cirrosis hepática o estenosis/hipertensión renal")
    if "ictus" in m_low or "vasculopatia" in c_low or "infarto" in c_low:
        matices.append("evitar bajadas bruscas de presión arterial o hipotensión que puedan comprometer la perfusión cerebral o coronaria")
    if tipo == "Contraindicación":
        matices.append("comprobar que no exista contraindicación absoluta activa antes de dispensar")

    extra = ""
    if matices:
        extra = " Tener en cuenta: " + "; ".join(matices) + "."
    elif dato_cuerpo and not any(k in sin_tildes(dato_cuerpo) for k in ["hipertension", "mareos", "cansancio"]):
        extra = f" Detalle: {dato_cuerpo}"

    aviso_corte = texto_aviso_corte(dato_cuerpo)
    if m_low and m_low not in {"no especificado", "revisar detalle de la alerta"}:
        return f"Motivo ({motivo.strip()}): {TEXTO_VALSARTAN_ESTANDAR}{extra}{aviso_corte}"
    return f"{TEXTO_VALSARTAN_ESTANDAR}{extra}{aviso_corte}"


def resumir_precaucion_profesional(etiqueta_f: str, cuerpo_sin_corchetes: str, motivo: str = "") -> str:
    c_low = sin_tildes(cuerpo_sin_corchetes)
    advertencias = []

    if any(k in c_low for k in ["insuficiencia renal", "clcr", "renal severa"]):
        advertencias.append("función renal")
    if any(k in c_low for k in ["insuficiencia hepatica", "hepatica severa"]):
        advertencias.append("función hepática")
    if any(k in c_low for k in ["convuls", "epilep"]):
        advertencias.append("riesgo convulsivo")
    if "serotoninerg" in c_low:
        advertencias.append("síndrome serotoninérgico")
    if any(k in c_low for k in ["insuficiencia respiratoria", "depresion respiratoria"]):
        advertencias.append("depresión respiratoria")

    if not advertencias:
        m_txt = f" ({motivo})" if motivo else ""
        return (
            f"Alerta de precaución asociada a {etiqueta_f}{m_txt}. "
            f"Sin datos clínicos o farmacológicos que permitan identificar un problema relacionado con la medicación, "
            f"no se considera necesaria una intervención específica."
        )

    lista_txt = formatear_lista_es(advertencias)
    return (
        f"Alerta de precaución asociada a {etiqueta_f}. "
        f"Se revisan las advertencias relativas a {lista_txt}. "
        f"Sin datos clínicos o farmacológicos que permitan identificar un problema relacionado con la medicación, "
        f"no se considera necesaria una intervención específica."
    )


def resumen_general_limpio(tipo: str, motivo: str, cuerpo_sin_corchetes: str, farmacos: str = "") -> str:
    c_low = sin_tildes(cuerpo_sin_corchetes)
    etiqueta_f = detectar_etiqueta_farmaco(farmacos, c_low)
    enfoque = detectar_enfoque_grupo(farmacos, c_low)
    motivo_limpio = (motivo or "").strip()
    tiene_motivo = bool(motivo_limpio and sin_tildes(motivo_limpio) not in {"no especificado", "revisar detalle de la alerta"})

    partes = []
    if tiene_motivo:
        partes.append(f"Alerta de {tipo.lower()} asociada a {etiqueta_f} (motivo: {motivo_limpio}).")
    else:
        partes.append(f"Alerta de {tipo.lower()} asociada a {etiqueta_f}.")

    if enfoque:
        partes.append(f"Conviene revisar los aspectos relacionados con {enfoque}.")
    else:
        dato = extraer_dato_cuerpo_relevante(cuerpo_sin_corchetes, motivo_limpio)
        if dato:
            partes.append(f"Puntos destacados del texto: {dato}")

    partes.append(
        "Sin datos clínicos o farmacológicos adicionales del paciente, la valoración final requiere comprobar su contexto."
    )
    return " ".join(partes)


def frase_ram_directa(etiqueta_f: str, motivo_txt: str, m_low: str, f_low: str, c_low: str) -> str:
    es_diabetes = "diabet" in m_low
    es_dislipemia = "dislipem" in m_low
    es_hiperuricemia = "hiperuricem" in m_low
    es_depresion = "depres" in m_low
    es_hta = any(k in m_low for k in ["hipertension", "tension arterial", "presion arterial"])
    es_angina_o_ci = any(k in m_low for k in ["angina", "cardiopatia isquem", "isquem", "infarto", "miocardio"])
    es_dolor = "dolor" in m_low

    if "furosemida" in f_low:
        if es_diabetes:
            return f"Precaución en persona diabética al tomar {etiqueta_f} porque puede producir hiperglucemia o descompensación del azúcar."
        if es_dislipemia:
            return f"Precaución en dislipemia con {etiqueta_f} porque puede alterar lípidos (colesterol/triglicéridos) de forma dosis-dependiente."
        if es_hiperuricemia:
            return f"Precaución en hiperuricemia con {etiqueta_f} porque puede elevar el ácido úrico y precipitar gota."

    if "alopurinol" in f_low:
        if es_diabetes:
            return f"Precaución en diabetes con {etiqueta_f} si se describe alteración metabólica; vigilar control glucémico."
        if es_depresion:
            return f"Precaución en depresión con {etiqueta_f} porque se han descrito casos raros de estado de ánimo bajo o cambios neuropsiquiátricos."
        if es_dislipemia:
            return f"Precaución en dislipemia con {etiqueta_f} si se asocia a alteración metabólica o función renal/hepática."
        if es_hta:
            return f"Precaución en hipertensión con {etiqueta_f} si aparecen cambios tensionales o síntomas cardiovasculares."
        if es_angina_o_ci:
            return f"Precaución en cardiopatía isquémica o angina con {etiqueta_f} ante posibles molestias torácicas o cambios cardíacos."
        if es_dolor:
            return f"Precaución si aparece dolor con {etiqueta_f}; valorar molestias digestivas (dolor abdominal, náuseas) o síntomas nuevos."

    if "bisoprolol" in f_low:
        if es_depresion:
            return f"Precaución en depresión con {etiqueta_f} porque puede favorecer decaimiento o trastornos del sueño."
        if es_dislipemia:
            return f"Precaución en dislipemia con {etiqueta_f} por posibles cambios en el perfil lipídico propios de betabloqueantes."
        if es_dolor:
            return f"Precaución si hay dolor con {etiqueta_f}; revisar si es molestia gastrointestinal (dolor abdominal, estreñimiento o diarrea)."

    if "alendronico" in f_low and es_dolor:
        return f"Precaución con {etiqueta_f} si hay dolor abdominal o retroesternal/esofágico; comprobar toma correcta para evitar irritación o úlcera esofágica."

    if "nitrofix" in f_low and es_dolor:
        return f"Precaución con {etiqueta_f} si aparece dolor abdominal, cefalea o malestar al usar el parche."

    if "acfol" in f_low and es_depresion:
        return f"Precaución en depresión con {etiqueta_f} porque se han notificado cambios anímicos o neuropsiquiátricos raros."

    if "citalopram" in f_low and es_dolor:
        return f"Precaución con {etiqueta_f} si aparece dolor osteomuscular o mialgia."

    if "alipza" in f_low and es_dolor:
        return f"Precaución con {etiqueta_f} si hay dolor abdominal o muscular; vigilar si se acompaña de malestar o síntomas de alarma."

    if "trajenta" in f_low:
        if es_hiperuricemia:
            return f"Precaución en hiperuricemia con {etiqueta_f} porque figura entre las reacciones metabólicas descritas."
        if es_dolor:
            return f"Precaución con {etiqueta_f} ante dolor osteomuscular o abdominal persistente."

    if "hiperglucemia" in c_low and es_diabetes:
        return f"Precaución en persona diabética con {etiqueta_f} porque una reacción adversa descrita es la hiperglucemia."
    if "hiperuricemia" in c_low and es_hiperuricemia:
        return f"Precaución en hiperuricemia con {etiqueta_f} porque puede aumentar el ácido úrico."

    return f"Precaución en {motivo_txt} con {etiqueta_f} porque {motivo_txt} figura como reacción adversa descrita; revisar si hay síntomas."


def extraer_resumen(tipo: str, motivo: str, cuerpo: str, farmacos: str = "") -> str:
    cuerpo_limpio = limpiar_fragmento_cortado(limpiar_ruido(cuerpo))
    cuerpo_sin_corchetes = re.sub(r"\[([^\]]+)\]", r"\1", cuerpo_limpio).strip()
    c_low = sin_tildes(cuerpo_sin_corchetes)
    m_low = sin_tildes(motivo or "")
    f_low = sin_tildes(farmacos or "")
    etiqueta_f = detectar_etiqueta_farmaco(farmacos, c_low)
    motivo_limpio = (motivo or "").strip()
    tiene_motivo = bool(motivo_limpio and m_low not in {"no especificado", "revisar detalle de la alerta"})
    motivo_txt = motivo_limpio.lower() if tiene_motivo else "la condición clínica indicada"
    dato_cuerpo = extraer_dato_cuerpo_relevante(cuerpo_sin_corchetes, motivo_limpio)
    aviso_corte = texto_aviso_corte(dato_cuerpo, cuerpo_limpio)
    nota = f" Detalle de la alerta: {dato_cuerpo}" if dato_cuerpo else ""
    cabecera = f"Alerta de {tipo.lower()} asociada a {etiqueta_f}" + (f" (motivo: {motivo_limpio}). " if tiene_motivo else ". ")

    # Reglas dinámicas basadas en el CONTENIDO REAL del bloque (antes que comodines por motivo/marca)
    if any(k in c_low for k in ["reacciones paradojicas", "reaccion paradojica"]):
        return (
            f"{cabecera}"
            f"Pueden producirse reacciones paradójicas (efectos contrarios a los esperados, como agitación, "
            f"inquietud, irritabilidad, alteraciones del sueño o cambios conductuales), especialmente al inicio, "
            f"tras cambios de dosis o en pacientes mayores. Vigilar si aparecen síntomas nuevos y consultar si se "
            f"presentan.{aviso_corte}"
        )

    if any(k in c_low for k in ["cetoacidosis", "diabetes mellitus tipo 1", "coma diabetico"]):
        return (
            f"{cabecera}"
            f"El texto advierte de que no se espera que sea eficaz en diabetes mellitus tipo 1, "
            f"cetoacidosis diabética ni en cuadros hiperglucémicos agudos (no sustituye a la insulina). "
            f"Conviene confirmar el tipo de diabetes y el contexto clínico actual del paciente.{aviso_corte}"
        )

    if any(k in c_low for k in ["riesgos de hemorragias", "riesgo de hemorragia", "trastornos congenitos o adquiridos"]):
        return (
            f"{cabecera}"
            f"Aunque no suele alterar los parámetros habituales de coagulación, puede aumentar el riesgo "
            f"de hemorragias en pacientes con trastornos predisponentes o tratamientos asociados que favorezcan "
            f"el sangrado. Revisar el contexto clínico y la medicación del paciente.{aviso_corte}"
        )

    if any(k in c_low for k in ["incremento en las dosis de insulina", "hipoglucemiante oral", "antidiabetic"]):
        return (
            f"{cabecera}"
            f"El texto señala que puede aumentar las necesidades de insulina o de antidiabéticos orales, "
            f"por lo que conviene controlar la glucemia con más frecuencia (especialmente al inicio o tras "
            f"cambios de dosis) y valorar posibles ajustes del tratamiento.{aviso_corte}"
        )

    if "valsartan" in f_low or "valsartan" in c_low:
        return resumir_alerta_valsartan(tipo, motivo_limpio, cuerpo_sin_corchetes, dato_cuerpo)

    if tipo == "Contraindicación":
        claves_adv = []
        if any(k in c_low for k in ["hipersensib", "alerg"]):
            claves_adv.append("alergia o hipersensibilidad al principio activo o a sus componentes")
        if any(k in c_low for k in ["hemorragia activa", "sangrado activo", "hemorragia clinicamente"]):
            claves_adv.append("sangrado activo clínicamente relevante")
        if any(k in c_low for k in ["lesion", "condicion", "riesgo de hemorragia grave", "riesgo de sangrado"]):
            claves_adv.append("lesiones o condiciones con alto riesgo de hemorragia grave")
        if any(k in c_low for k in ["anticoagulante", "antiagregante", "fibrinolit", "aine"]):
            claves_adv.append("uso concomitante con otros anticoagulantes o fármacos que aumenten el sangrado")
        if any(k in c_low for k in ["hepatica", "higado", "coagulopatia", "cirrosis"]):
            claves_adv.append("enfermedad hepática asociada a coagulopatía o riesgo relevante de sangrado")
        if any(k in c_low for k in ["renal", "aclaramiento", "creatinina", "dialisis"]):
            claves_adv.append("limitación o contraindicación por función renal")
        if any(k in c_low for k in ["embarazo", "gestacion", "teratogen"]):
            claves_adv.append("embarazo")
        if "lactancia" in c_low:
            claves_adv.append("lactancia")
        if any(k in c_low for k in ["trombo", "isquem", "infarto", "miocardio", "ictus", "cerebrovascular"]):
            claves_adv.append("antecedentes o riesgo trombótico/isquémico")

        if not claves_adv and tiene_motivo:
            claves_adv.append(motivo_txt)

        if claves_adv:
            if len(claves_adv) == 1:
                enum_txt = claves_adv[0]
            else:
                enum_txt = ", ".join(claves_adv[:-1]) + " o " + claves_adv[-1]

            contexto_motivo = f" ante el motivo registrado ({motivo_limpio})" if tiene_motivo else ""
            return (
                f"Esta alerta corresponde a las contraindicaciones asociadas a {etiqueta_f}{contexto_motivo}. "
                f"En resumen, el texto advierte de que no debe administrarse si el paciente presenta {enum_txt}, "
                f"por lo que conviene revisar el contexto clínico del paciente antes de dispensar.{aviso_corte}"
            )

    if tipo == "Precaución":
        es_hta = any(k in m_low for k in ["hipertension", "tension arterial", "presion arterial"])
        es_angina_o_ci = any(k in m_low for k in ["angina", "cardiopatia isquem", "isquem", "infarto", "miocardio"])
        es_diabetes = "diabet" in m_low
        es_dolor = "dolor" in m_low
        es_cirugia = "cirug" in m_low
        es_depresion = "depres" in m_low
        es_dislipemia = "dislipem" in m_low
        es_hiperuricemia = "hiperuricem" in m_low

        if any(k in f_low for k in ["zaldiar", "tramadol"]):
            return resumir_precaucion_profesional(etiqueta_f, cuerpo_sin_corchetes, motivo_limpio)

        if "bisoprolol" in f_low:
            if es_angina_o_ci:
                return f"No conviene suspender {etiqueta_f} de forma brusca por riesgo de rebote o empeoramiento de la angina.{nota}"
            if es_diabetes:
                return f"Con {etiqueta_f} en diabetes, ten presente que puede enmascarar síntomas de hipoglucemia (como las palpitaciones), salvo el sudor.{nota}"
            if es_cirugia:
                return f"Si hay cirugía programada, la retirada o mantenimiento de {etiqueta_f} debe pautarse con el médico (habitualmente con margen previo si se interrumpe).{nota}"
            if es_depresion:
                return f"Conviene observar el estado anímico al iniciar o ajustar {etiqueta_f} y consultar si aparece decaimiento o empeoramiento.{nota}"

        if "nitrofix" in f_low:
            return f"Al usar {etiqueta_f} en patología isquémica, vigila mareos, hipotensión o cefalea al inicio y el seguimiento si hay infarto o insuficiencia cardíaca recientes.{nota}"

        if "furosemida" in f_low:
            if es_angina_o_ci:
                return f"Con {etiqueta_f}, evita bajadas bruscas de tensión o deshidratación que comprometan el riego coronario.{nota}"
            if es_diabetes:
                return f"Vigila hidratación, electrolitos y control glucémico con {etiqueta_f}, adaptando líquidos y sal según indicación médica.{nota}"
            if es_hiperuricemia:
                return f"{etiqueta_f.capitalize()} puede elevar el ácido úrico; pregunta si el paciente tiene antecedentes de gota o molestias articulares.{nota}"
            if es_dislipemia:
                return f"En dislipemia con {etiqueta_f}, conviene revisar el control metabólico general y confirmar que no haya deterioro renal asociado.{nota}"

        if "metamizol" in f_low and es_angina_o_ci:
            return f"Con {etiqueta_f} en enfermedad coronaria o angina, vigila posibles bajadas de tensión o inestabilidad circulatoria y el estado renal/hepático.{nota}"

        if "alendronico" in f_low:
            if es_dolor:
                return f"Comprueba que {etiqueta_f} se toma en ayunas con un vaso lleno de agua y sin tumbarse después; si hay ardor, dolor al tragar o dolor torácico, consulta al médico.{nota}"
            if es_diabetes:
                return f"Mantén la pauta de toma esofágica correcta de {etiqueta_f} y revisa si hay molestias digestivas o cambios en el control glucémico.{nota}"

        if "alipza" in f_low and es_dolor:
            return f"Si el dolor que aparece con {etiqueta_f} es muscular, debilidad o calambres (sobre todo con fiebre o malestar), conviene valorar niveles de CPK y consultar.{nota}"

        if "trajenta" in f_low:
            if es_diabetes:
                return f"Con {etiqueta_f}, revisa el control glucémico —especialmente si hay cirugía o cuadros agudos— y recuerda que no sustituye a la insulina en diabetes tipo 1.{nota}"
            if es_dolor:
                return f"Si el dolor con {etiqueta_f} es abdominal intenso y persistente (a veces hacia la espalda), conviene descartar pancreatitis y consultar al médico.{nota}"

        if "eliquis" in f_low:
            if es_cirugia:
                return f"Ante cirugía con {etiqueta_f}, debe planificarse con el médico la pausa previa (24–48 h según sangrado del procedimiento) y la reanudación.{nota}"
            if es_hta:
                return f"Mantener bien controlada la presión arterial con {etiqueta_f} es clave para reducir el riesgo de sangrado; vigila hematomas o sangrados.{nota}"

        if "citalopram" in f_low:
            if es_diabetes:
                return f"Con {etiqueta_f} en diabetes, vigila fluctuaciones de glucemia (hipo o hiperglucemia) al iniciar o cambiar dosis.{nota}"
            if es_angina_o_ci:
                return f"En cardiopatía isquémica con {etiqueta_f}, ten en cuenta el riesgo de prolongación del QT y vigila palpitaciones, mareos o síntomas cardíacos.{nota}"

        if es_hta:
            return f"Revisa el control de la presión arterial y la tolerancia a {etiqueta_f}, vigilando mareos, cansancio o subidas tensionales.{nota}"

        if detectar_enfoque_grupo(farmacos, c_low):
            return resumen_general_limpio(tipo, motivo_limpio, cuerpo_sin_corchetes, farmacos)

        return resumir_precaucion_profesional(etiqueta_f, cuerpo_sin_corchetes, motivo_limpio)

    if tipo == "Reacción adversa":
        es_critica_ram = any(
            k in f"{m_low} {c_low}"
            for k in ["anafilax", "shock anafilactico", "angioedema", "stevens-johnson", "necrolisis epidermica", "agranulocitosis", "rabdomiolisis"]
        )
        if es_critica_ram:
            return (
                f"Precaución alta con {etiqueta_f} ({motivo_txt}): si aparecen síntomas compatibles o empeoramiento agudo, consultar o derivar de inmediato.{nota}"
            )
        return frase_ram_directa(etiqueta_f, motivo_txt, m_low, f_low, c_low)

    bloques_imp = re.findall(
        r"\bIMPORTANCIA\b\s*(.*?)(?=\s*\b(?:IMPORTANCIA|MECANISMO|EVIDENCIAS|REFERENCIAS)\b|$)",
        cuerpo_sin_corchetes,
        re.IGNORECASE,
    )
    if bloques_imp:
        elegido = bloques_imp[-1].strip(" .:-") if len(bloques_imp) > 1 else bloques_imp[0].strip(" .:-")
        if len(bloques_imp) == 1:
            elegido = re.split(r"(?<=[.!?])\s+", elegido)[0].strip(" .:-")
        if elegido:
            return elegido + ("." if not elegido.endswith(".") else "")

    secciones = [
        re.sub(r"\[([^\]]+)\]", r"\1", s.strip(" .:-"))
        for s in re.split(r"\s+-\s+", " " + cuerpo_sin_corchetes)
        if s.strip()
    ]
    if tiene_motivo:
        claves = [
            re.sub(r"[^a-z]", "", sin_tildes(p))
            for p in motivo_limpio.split()
            if len(re.sub(r"[^a-z]", "", sin_tildes(p))) >= 4
        ]
        for clave in claves:
            for sec in secciones:
                if clave and clave in sin_tildes(sec):
                    return sintetizar_con_motivo(sec, motivo_limpio)

    return resumen_general_limpio(tipo, motivo_limpio, cuerpo_sin_corchetes, farmacos)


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
