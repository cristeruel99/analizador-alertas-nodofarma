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

PALABRAS_COLGADAS = (
    r"con|por|en|de|a|para|sin|mediante|ante|segun|y|o|e|u|como|que|suelen|suele|"
    r"pueden|puede|podrian|podria|del|al|la|el|los|las|un|una|unos|unas|sus|su"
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


def limpiar_fragmento_cortado(texto: str) -> tuple[str, bool]:
    """
    Devuelve (texto_limpio, estaba_cortado).
    Si el texto viene cortado, recorta el final colgado y marca estaba_cortado=True.
    """
    limpio = re.sub(r"\s+", " ", str(texto or "")).strip()
    if not limpio:
        return "", False

    cortado = bool(
        limpio.endswith("...")
        or re.search(rf"\b(?:{PALABRAS_COLGADAS})\s*$", limpio, flags=re.IGNORECASE)
    )

    if cortado:
        limpio = re.sub(
            rf"(?:\.{3}|\b(?:{PALABRAS_COLGADAS}))\s*$",
            "",
            limpio,
            flags=re.IGNORECASE,
        ).strip(" ,;:-")
        # Si queda una coma con un trozo corto colgado detrás, intentamos cortar en la última coma o punto
        if re.search(rf",\s*[^,]*\b(?:{PALABRAS_COLGADAS})\s*$", limpio, flags=re.IGNORECASE):
            partes_coma = limpio.rsplit(",", 1)
            if len(partes_coma[0].strip()) >= 15:
                limpio = partes_coma[0].strip(" ,;:-")

    return limpio, cortado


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


def detectar_etiqueta_farmaco(farmacos: str, cuerpo_norm: str) -> str:
    f_norm = sin_tildes(farmacos or "")
    for clave, desc in PRINCIPIOS_CONOCIDOS.items():
        if clave in f_norm or clave in cuerpo_norm:
            return desc
    nombre_corto = (farmacos.split(" + ")[0].strip() if farmacos else "").strip()
    nombre_corto = re.sub(
        r"\b\d+(?:[.,]\d+)?\s*(?:mg|g|mcg|microgramos|ml|ui|%)\b.*$",
        "",
        nombre_corto,
        flags=re.IGNORECASE,
    ).strip()
    return nombre_corto if nombre_corto else "este medicamento"


def extraer_idea_sencilla(cuerpo_sin_corchetes: str, motivo: str) -> tuple[str, bool]:
    """
    Extrae una idea breve y limpia del cuerpo sin que se corte a medias.
    Devuelve (idea_limpia, estaba_cortado).
    """
    texto = re.sub(
        r"\b(?:IMPORTANCIA|MECANISMO|EVIDENCIAS|REFERENCIAS)\b\s*:?",
        " ",
        cuerpo_sin_corchetes,
        flags=re.IGNORECASE,
    )
    texto = re.sub(r"\s+", " ", texto).strip(" .:-")
    if not texto:
        return "", False

    oraciones = [o.strip(" .:-") for o in re.split(r"(?<=[.!?])\s+", texto) if len(o.strip(" .:-")) > 6]
    palabras_m = [
        re.sub(r"[^a-z]", "", sin_tildes(p))
        for p in (motivo or "").split()
        if len(re.sub(r"[^a-z]", "", sin_tildes(p))) >= 4
    ]

    elegida = oraciones[0] if oraciones else texto
    for p in palabras_m:
        for o in oraciones:
            if p in sin_tildes(o):
                elegida = o
                break
        else:
            continue
        break

    limpia, cortado = limpiar_fragmento_cortado(elegida)
    if not limpia:
        return "", cortado

    # Si es muy larga, acortamos en coma o palabra sin cortar a mitad de palabra
    if len(limpia) > 155:
        cortado = True
        trozo = limpia[:152]
        if "," in trozo:
            trozo = trozo.rsplit(",", 1)[0].strip()
        elif " " in trozo:
            trozo = trozo.rsplit(" ", 1)[0].strip()
        limpia, _ = limpiar_fragmento_cortado(trozo)

    if limpia and not limpia.endswith("."):
        limpia += "."
    return limpia, cortado


def extraer_resumen(tipo: str, motivo: str, cuerpo: str, farmacos: str = "") -> str:
    cuerpo_limpio, cortado_cuerpo = limpiar_fragmento_cortado(limpiar_ruido(cuerpo))
    cuerpo_sin_corchetes = re.sub(r"\[([^\]]+)\]", r"\1", cuerpo_limpio).strip()
    c_low = sin_tildes(cuerpo_sin_corchetes)
    m_low = sin_tildes(motivo or "")
    f_low = sin_tildes(farmacos or "")
    etiqueta_f = detectar_etiqueta_farmaco(farmacos, c_low)
    motivo_limpio = (motivo or "").strip()
    tiene_motivo = bool(motivo_limpio and m_low not in {"no especificado", "revisar detalle de la alerta"})
    motivo_txt = motivo_limpio.lower() if tiene_motivo else ""

    idea, cortado_idea = extraer_idea_sencilla(cuerpo_sin_corchetes, motivo_limpio)
    aviso_corte = " (Aviso: el texto de la alerta venía cortado)." if (cortado_cuerpo or cortado_idea) else ""
    inicio_motivo = f" por {motivo_txt}" if motivo_txt else ""

    # Reglas sencillas basadas en lo que dice el texto
    if any(k in c_low for k in ["reacciones paradojicas", "reaccion paradojica"]):
        return (
            f"Con {etiqueta_f}{inicio_motivo} pueden darse efectos contrarios a lo esperado "
            f"(como nerviosismo, agitación o cambios de conducta). Si notas algo raro, avisa al médico.{aviso_corte}"
        )

    if any(k in c_low for k in ["cetoacidosis", "diabetes mellitus tipo 1", "coma diabetico"]):
        return (
            f"Con {etiqueta_f}{inicio_motivo}: no sirve para diabetes tipo 1 ni para subidas graves o cetoacidosis "
            f"(no sustituye a la insulina). Confirma bien el tipo de diabetes y cómo está el azúcar.{aviso_corte}"
        )

    if any(k in c_low for k in ["riesgos de hemorragias", "riesgo de hemorragia", "trastornos congenitos o adquiridos"]):
        return (
            f"Con {etiqueta_f}{inicio_motivo}: aunque normalmente no altera la coagulación, puede facilitar "
            f"sangrados si hay problemas previos de sangrado o toma otros fármacos que aumenten el riesgo.{aviso_corte}"
        )

    if any(k in c_low for k in ["incremento en las dosis de insulina", "hipoglucemiante oral", "antidiabetic"]):
        return (
            f"Con {etiqueta_f}{inicio_motivo}: puede subir el azúcar y hacer falta más insulina o pastillas "
            f"para la diabetes. Revisa la glucemia y consulta si se descompensa.{aviso_corte}"
        )

    if "valsartan" in f_low or "valsartan" in c_low or "hipotension" in c_low:
        if "ictus" in m_low or "vasculopatia" in c_low or "infarto" in c_low:
            return (
                f"Con {etiqueta_f}{inicio_motivo}: vigila la tensión para evitar bajadas bruscas o mareos, "
                f"y revisa riñón y potasio. Si hay síntomas nuevos, consulta.{aviso_corte}"
            )
        return (
            f"Con {etiqueta_f}{inicio_motivo}: conviene vigilar la tensión, el riñón y el potasio, "
            f"y evitar bajadas de tensión o deshidratación.{aviso_corte}"
        )

    if tipo == "Contraindicación":
        if idea:
            return (
                f"No conviene usar {etiqueta_f}{inicio_motivo} en los casos indicados: {idea} "
                f"Consúltalo antes de tomarlo.{aviso_corte}"
            )
        return f"Alerta de contraindicación con {etiqueta_f}{inicio_motivo}. Revisa con el médico antes de usar.{aviso_corte}"

    if tipo == "Duplicidad":
        return (
            f"Posible duplicidad con {etiqueta_f}{inicio_motivo}: comprueba que no se esté tomando el mismo "
            f"principio activo o un efecto repetido en otro medicamento.{aviso_corte}"
        )

    if idea:
        return (
            f"Alerta de {tipo.lower()} con {etiqueta_f}{inicio_motivo}: {idea} "
            f"Revisa si hay síntomas nuevos o dudas.{aviso_corte}"
        )

    return (
        f"Alerta de {tipo.lower()} con {etiqueta_f}{inicio_motivo}. "
        f"Revisa cómo está el paciente y si tiene síntomas nuevos o dudas.{aviso_corte}"
    )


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
