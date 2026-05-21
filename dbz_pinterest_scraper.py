"""
=============================================================
  DBZ Pinterest Scraper — Selenium
  Busca: cosplay, playeras, juguetes, figuras Dragon Ball
  Sube directamente a Google Drive
=============================================================

REQUISITOS:
    pip install selenium webdriver-manager requests pillow
    pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client

USO:
    1. Pon tu DRIVE_FOLDER_ID abajo
    2. Ejecuta: python dbz_pinterest_scraper.py
    3. Se abrirá Chrome — NO lo cierres mientras corre
    4. Ctrl+C para pausar y continuar después
"""

import os
import sys
import json
import hashlib
import logging
import time
import requests
from pathlib import Path
from io import BytesIO

# ─────────────────────────────────────────────
#  CONFIGURACIÓN  ← EDITA AQUÍ
# ─────────────────────────────────────────────

DRIVE_FOLDER_ID   = "1izaPq2jKtFT4gIjtyJA2bKnKRc3P_y26"
LOCAL_TEMP_DIR    = Path("dbz_pinterest_temp")
HASH_LOG_FILE     = Path("dbz_hashes.json")        # mismo archivo que el otro script
PROGRESS_FILE     = Path("dbz_pinterest_progress.json")

FILE_INDEX_START  = 75_001
FILE_INDEX_DIGITS = 6

MIN_WIDTH         = 100
MIN_HEIGHT        = 100
UPLOAD_BATCH_SIZE = 50

# Cuánto scroll hacer por búsqueda (más = más imágenes, más tiempo)
# Cada scroll carga ~25 imágenes nuevas aprox.
SCROLLS_PER_QUERY = 30   # ~750 imágenes por búsqueda

# Pausa entre scrolls (segundos) — no bajar de 1.5
SCROLL_PAUSE = 2.0

# ─────────────────────────────────────────────
#  PALABRAS CLAVE DE BÚSQUEDA EN PINTEREST
# ─────────────────────────────────────────────

PINTEREST_QUERIES = [
    # ══════════════════════════════════════════
    #  COSPLAY — PERSONAJES SECUNDARIOS Y RAROS
    # ══════════════════════════════════════════
    "cosplay android 17 dragon ball",
    "cosplay android 16 dragon ball",
    "cosplay raditz dragon ball cosplay",
    "cosplay nappa dragon ball cosplay",
    "cosplay zarbon dragon ball cosplay",
    "cosplay dodoria dragon ball cosplay",
    "cosplay ginyu force cosplay",
    "cosplay captain ginyu cosplay",
    "cosplay recoome cosplay",
    "cosplay burter cosplay",
    "cosplay jeice cosplay",
    "cosplay guldo cosplay",
    "cosplay dabura dragon ball cosplay",
    "cosplay supreme kai cosplay",
    "cosplay kibito cosplay",
    "cosplay videl dragon ball cosplay",
    "cosplay hercule mr satan cosplay",
    "cosplay android 19 cosplay",
    "cosplay dr gero cosplay",
    "cosplay goten dragon ball cosplay",
    "cosplay pan dragon ball cosplay",
    "cosplay uub dragon ball cosplay",
    "cosplay launch dragon ball cosplay",
    "cosplay yamcha dragon ball cosplay",
    "cosplay tien shinhan cosplay",
    "cosplay chiaotzu cosplay",
    "cosplay ox king cosplay",
    "cosplay oolong dragon ball cosplay",
    "cosplay puar dragon ball cosplay",
    "cosplay whis dragon ball cosplay",
    "cosplay black goku cosplay",
    "cosplay fused zamasu cosplay",
    "cosplay jiren dragon ball cosplay",
    "cosplay toppo cosplay dragon ball",
    "cosplay hit dragon ball super cosplay",
    "cosplay caulifla dragon ball cosplay",
    "cosplay kale dragon ball cosplay",
    "cosplay kefla dragon ball cosplay",
    "cosplay universe 6 dragon ball",
    "cosplay dyspo cosplay dragon ball",
    "cosplay universe 11 dragon ball",
    "cosplay cabba cosplay dragon ball",
    "cosplay fu dragon ball cosplay",
    "cosplay moro dragon ball cosplay",
    "cosplay granolah cosplay",
    "cosplay gas dragon ball cosplay",
    "cosplay elec dragon ball cosplay",
    "cosplay cell max cosplay",
    "cosplay orange piccolo cosplay",
    "cosplay beast gohan cosplay",
    "cosplay gohan blanco cosplay",
    # ══════════════════════════════════════════
    #  COSPLAY — VARIANTES Y EVENTOS
    # ══════════════════════════════════════════
    "dragon ball cosplay halloween",
    "dragon ball cosplay carnaval",
    "dragon ball cosplay niños kids",
    "dragon ball cosplay pareja couple",
    "dragon ball cosplay familia family",
    "dragon ball cosplay grupo friends",
    "dragon ball cosplay concurso contest",
    "dragon ball cosplay japan expo",
    "dragon ball cosplay mexico",
    "dragon ball cosplay argentina",
    "dragon ball cosplay españa",
    "dragon ball cosplay brasil",
    "dragon ball cosplay colombia",
    "dragon ball cosplay chile",
    "dragon ball cosplay peru",
    "dragon ball cosplay amateur",
    "dragon ball cosplay professional",
    "dragon ball cosplay award winner",
    "dragon ball cosplay handmade diy",
    "dragon ball cosplay foam armor",
    "dragon ball cosplay 3d printed",
    "dragon ball cosplay latex suit",
    "dragon ball cosplay body paint",
    "dragon ball cosplay wig peinado",
    "dragon ball cosplay maquillaje makeup",
    "dragon ball cosplay tutorial",
    "dragon ball cosplay process making",
    "dragon ball cosplay before after",
    "dragon ball cosplay photoshoot outdoor",
    "dragon ball cosplay studio photo",
    # ══════════════════════════════════════════
    #  ROPA — MARCAS Y COLECCIONES
    # ══════════════════════════════════════════
    "dragon ball z adidas shirt",
    "dragon ball z adidas collab",
    "dragon ball z uniqlo collection",
    "dragon ball z gap collab",
    "dragon ball z supreme collab",
    "dragon ball z bape collab",
    "dragon ball z puma shoes",
    "dragon ball z new balance",
    "dragon ball z reebok",
    "dragon ball z fila collab",
    "dragon ball z champion hoodie",
    "dragon ball z forever 21",
    "dragon ball z h&m collab",
    "dragon ball z primark",
    "dragon ball z pull and bear",
    "dragon ball z zara collab",
    "dragon ball z hot topic",
    "dragon ball z lids hat",
    "dragon ball z vans collab shoes",
    "dragon ball z jordan collab",
    "dragon ball z nike collab",
    "dragon ball z graphic tee aesthetic",
    "dragon ball z oversized shirt",
    "dragon ball z vintage bootleg shirt",
    "dragon ball z retro shirt 90s",
    "dragon ball z anime shirt outfit",
    "dragon ball z streetwear outfit",
    "dragon ball z fashion outfit",
    "dragon ball z ootd outfit day",
    "dragon ball z men fashion",
    "dragon ball z women fashion",
    "dragon ball z kids fashion",
    "dragon ball z baby outfit",
    "dragon ball z school outfit",
    "dragon ball z gym wear",
    "dragon ball z sports wear",
    "dragon ball z pajamas adults",
    "dragon ball z onesie kigurumi",
    "dragon ball z swimsuit",
    "dragon ball z underwear boxers",
    "dragon ball z socks fun",
    "dragon ball z beanie winter",
    "dragon ball z bucket hat",
    "dragon ball z fanny pack",
    "dragon ball z crossbody bag",
    "dragon ball z tote bag",
    "dragon ball z leather jacket",
    "dragon ball z denim jacket",
    "dragon ball z bomber jacket",
    "dragon ball z windbreaker",
    # ══════════════════════════════════════════
    #  FIGURAS — PERSONAJES ESPECÍFICOS
    # ══════════════════════════════════════════
    "goku figure super saiyan",
    "goku figure ultra instinct",
    "goku figure super saiyan blue",
    "goku figure super saiyan god",
    "goku figure kamehameha pose",
    "vegeta figure super saiyan",
    "vegeta figure super saiyan blue",
    "vegeta figure final flash",
    "vegeta figure great ape",
    "gohan figure super saiyan 2",
    "gohan figure mystic ultimate",
    "gohan figure beast",
    "trunks figure super saiyan",
    "trunks figure future",
    "frieza figure golden",
    "frieza figure final form",
    "cell figure perfect",
    "cell figure imperfect",
    "buu figure kid buu",
    "buu figure super buu",
    "broly figure legendary super saiyan",
    "broly figure dbs",
    "piccolo figure namekian",
    "krillin figure destructo disk",
    "android 18 figure",
    "android 17 figure",
    "gogeta figure super saiyan blue",
    "vegito figure super saiyan blue",
    "beerus figure god destruction",
    "whis figure angel",
    "jiren figure dragon ball",
    "hit figure dragon ball",
    "black goku figure rose",
    "zamasu figure fused",
    "bardock figure super saiyan",
    "raditz figure",
    "nappa figure",
    "zarbon figure",
    "ginyu force figure set",
    # ══════════════════════════════════════════
    #  FIGURAS — MARCAS Y TIPOS
    # ══════════════════════════════════════════
    "dragon ball z figure unboxing",
    "dragon ball z figure haul",
    "dragon ball z figure rare",
    "dragon ball z figure vintage old",
    "dragon ball z figure bootleg fake",
    "dragon ball z figure custom painted",
    "dragon ball z figure repaint",
    "dragon ball z figure diorama scene",
    "dragon ball z figure shelf setup",
    "dragon ball z figure collection room",
    "dragon ball z figure photography",
    "dragon ball z figure review",
    "dragon ball z figure comparison",
    "dragon ball z figure pose",
    "dragon ball z figure glow dark",
    "dragon ball z figure exclusive",
    "dragon ball z figure limited edition",
    "dragon ball z figure convention",
    "dragon ball z figure japan import",
    "dragon ball z figure amazon",
    # ══════════════════════════════════════════
    #  MERCHANDISING — CATEGORÍAS ESPECÍFICAS
    # ══════════════════════════════════════════
    "dragon ball z wall scroll poster",
    "dragon ball z canvas art",
    "dragon ball z pixel art",
    "dragon ball z fanart merchandise",
    "dragon ball z 3d print object",
    "dragon ball z 3d printed figure",
    "dragon ball z resin art",
    "dragon ball z handmade craft",
    "dragon ball z custom sneakers",
    "dragon ball z custom jacket painted",
    "dragon ball z custom shirt design",
    "dragon ball z etsy shop",
    "dragon ball z independent art merch",
    "dragon ball z fan made product",
    "dragon ball z inspired product",
    "dragon ball z decal sticker car",
    "dragon ball z vinyl sticker laptop",
    "dragon ball z phone wallpaper aesthetic",
    "dragon ball z iphone case",
    "dragon ball z samsung case",
    "dragon ball z airpods case",
    "dragon ball z tablet case",
    "dragon ball z laptop sleeve",
    "dragon ball z gaming setup",
    "dragon ball z gaming mouse pad",
    "dragon ball z gaming chair",
    "dragon ball z led light sign",
    "dragon ball z neon sign",
    "dragon ball z night light",
    "dragon ball z projector light",
    "dragon ball z alarm clock",
    "dragon ball z calendar 2024",
    "dragon ball z calendar 2025",
    "dragon ball z planner",
    "dragon ball z journal diary",
    "dragon ball z sketchbook",
    "dragon ball z art print",
    "dragon ball z enamel mug",
    "dragon ball z thermos",
    "dragon ball z water bottle",
    "dragon ball z bento box",
    "dragon ball z chopsticks",
    "dragon ball z plate bowl",
    "dragon ball z apron kitchen",
    "dragon ball z cutting board",
    "dragon ball z coaster drink",
    "dragon ball z candle",
    "dragon ball z soap handmade",
    "dragon ball z charm bracelet",
    "dragon ball z ring jewelry",
    "dragon ball z earrings",
    "dragon ball z necklace pendant",
    "dragon ball z brooch pin",
    "dragon ball z hair clip",
    "dragon ball z face mask",
    "dragon ball z umbrella",
    "dragon ball z pillow plush",
    "dragon ball z throw blanket",
    "dragon ball z curtain",
    "dragon ball z rug carpet",
    "dragon ball z towel",
    "dragon ball z shower curtain",
    # ══════════════════════════════════════════
    #  EVENTOS Y CULTURA
    # ══════════════════════════════════════════
    "dragon ball z birthday cake",
    "dragon ball z birthday party decoration",
    "dragon ball z birthday balloon",
    "dragon ball z pinata",
    "dragon ball z party favor",
    "dragon ball z wedding cake topper",
    "dragon ball z baby shower",
    "dragon ball z quinceañera theme",
    "dragon ball z themed room tour",
    "dragon ball z man cave",
    "dragon ball z office desk setup",
    "dragon ball z bedroom decoration",
    "dragon ball z living room decoration",
    "dragon ball z tattoo design",
    "dragon ball z tattoo leg sleeve",
    "dragon ball z tattoo arm",
    "dragon ball z tattoo back",
    "dragon ball z tattoo chest",
    "dragon ball z tattoo minimalist",
    "dragon ball z tattoo color",
    "dragon ball z tattoo black grey",
    "dragon ball z graffiti street art",
    "dragon ball z mural painting",
    "dragon ball z embroidery patch",
    "dragon ball z cross stitch",
    "dragon ball z amigurumi crochet",
    "dragon ball z origami",
    "dragon ball z clay figure handmade",
    "dragon ball z drawing illustration",
    "dragon ball z fan art print",
]

# Dominios/palabras en URLs que se bloquean por contenido inapropiado
BLOCKED_URL_TERMS = {
    "nsfw", "nude", "naked", "porn", "xxx", "hentai", "ecchi",
    "lewd", "sexy", "adult", "erotic", "onlyfans", "rule34",
    "gelbooru", "danbooru", "sankaku", "e621",
}

# ─────────────────────────────────────────────
#  LOGGING
# ─────────────────────────────────────────────

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("dbz_pinterest.log", encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
log = logging.getLogger(__name__)

# ─────────────────────────────────────────────
#  PERSISTENCIA
# ─────────────────────────────────────────────

def load_hashes() -> set:
    if HASH_LOG_FILE.exists():
        with open(HASH_LOG_FILE, "r") as f:
            return set(json.load(f))
    return set()

def save_hashes(hashes: set):
    with open(HASH_LOG_FILE, "w") as f:
        json.dump(list(hashes), f)

def load_progress() -> dict:
    # Leer progreso propio
    if PROGRESS_FILE.exists():
        with open(PROGRESS_FILE, "r") as f:
            return json.load(f)
    # Si no existe aún, intentar leer el total del script de videos/frames
    # para continuar la numeración desde donde se quedó
    other_progress = Path("dbz_progress.json")
    if other_progress.exists():
        with open(other_progress, "r") as f:
            other = json.load(f)
        total_previo = other.get("total", 0)
        return {"done_queries": [], "total": total_previo}
    return {"done_queries": [], "total": 0}

def save_progress(p: dict):
    with open(PROGRESS_FILE, "w") as f:
        json.dump(p, f, indent=2)

# ─────────────────────────────────────────────
#  GOOGLE DRIVE
# ─────────────────────────────────────────────

def get_drive_service():
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build

    SCOPES = ["https://www.googleapis.com/auth/drive.file"]
    creds = None
    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
            creds = flow.run_local_server(port=0)
        with open("token.json", "w") as f:
            f.write(creds.to_json())
    return build("drive", "v3", credentials=creds)

def upload_to_drive(service, file_path: Path, folder_id: str) -> bool:
    from googleapiclient.http import MediaFileUpload
    mime_map = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png"}
    mime = mime_map.get(file_path.suffix.lower(), "image/jpeg")
    meta = {"name": file_path.name, "parents": [folder_id]}
    media = MediaFileUpload(str(file_path), mimetype=mime, resumable=True)
    try:
        service.files().create(body=meta, media_body=media, fields="id").execute()
        return True
    except Exception as e:
        log.error(f"Error subiendo {file_path.name}: {e}")
        return False

# ─────────────────────────────────────────────
#  VALIDACIÓN DE IMAGEN
# ─────────────────────────────────────────────

def image_hash(data: bytes) -> str:
    return hashlib.md5(data).hexdigest()

def is_valid_image(data: bytes) -> bool:
    try:
        from PIL import Image
        img = Image.open(BytesIO(data))
        w, h = img.size
        return w >= MIN_WIDTH and h >= MIN_HEIGHT
    except Exception:
        return False

def is_safe_url(url: str) -> bool:
    url_low = url.lower()
    return not any(term in url_low for term in BLOCKED_URL_TERMS)

# ─────────────────────────────────────────────
#  SELENIUM — PINTEREST SCRAPER
# ─────────────────────────────────────────────

def get_driver():
    """Inicializa Chrome con Selenium."""
    from selenium import webdriver
    from selenium.webdriver.chrome.service import Service
    from selenium.webdriver.chrome.options import Options
    from webdriver_manager.chrome import ChromeDriverManager

    options = Options()
    options.add_argument("--start-maximized")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option("useAutomationExtension", False)
    # Bloquear imágenes en la carga de página (las cargamos nosotros directamente)
    # NO bloqueamos — necesitamos que carguen para obtener las URLs reales
    options.add_argument("--lang=es-419")

    driver = webdriver.Chrome(
        service=Service(ChromeDriverManager().install()),
        options=options,
    )
    # Ocultar que es Selenium
    driver.execute_script(
        "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
    )
    return driver


def scrape_pinterest_query(driver, query: str, num_scrolls: int) -> list[str]:
    """
    Busca en Pinterest y extrae URLs de imágenes haciendo scroll.
    Retorna lista de URLs de imágenes en alta resolución.
    """
    from urllib.parse import quote

    search_url = f"https://www.pinterest.com/search/pins/?q={quote(query)}&rs=typed"
    log.info(f"   🔍 Abriendo: {search_url}")
    driver.get(search_url)
    time.sleep(4)  # esperar carga inicial

    # Cerrar popup de login si aparece (Pinterest lo muestra a veces)
    try:
        from selenium.webdriver.common.by import By
        close_btns = driver.find_elements(By.CSS_SELECTOR, "[data-test-id='closeup-close-button'], button[aria-label='Close']")
        for btn in close_btns:
            btn.click()
            time.sleep(1)
            break
    except Exception:
        pass

    collected_urls = set()
    last_height = driver.execute_script("return document.body.scrollHeight")

    for scroll_num in range(num_scrolls):
        # Extraer URLs via JavaScript — evita StaleElementReferenceException
        # porque no guardamos referencias a elementos del DOM
        try:
            srcs = driver.execute_script("""
                var imgs = document.querySelectorAll('img[src]');
                var urls = [];
                for (var i = 0; i < imgs.length; i++) {
                    try {
                        var s = imgs[i].src || '';
                        if (s.indexOf('pinimg.com') !== -1) {
                            urls.push(s);
                        }
                    } catch(e) {}
                }
                return urls;
            """)
            for src in (srcs or []):
                high_res = (src.replace("/236x/", "/736x/")
                              .replace("/170x/", "/736x/")
                              .replace("/60x60/", "/736x/")
                              .replace("/75x75_RS/", "/736x/"))
                if is_safe_url(high_res):
                    collected_urls.add(high_res)
        except Exception as e:
            log.debug(f"   JS extract error scroll {scroll_num}: {e}")

        # Scroll hacia abajo
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(SCROLL_PAUSE)

        new_height = driver.execute_script("return document.body.scrollHeight")
        if new_height == last_height:
            log.info(f"   📄 Fin de página alcanzado en scroll {scroll_num + 1}")
            break
        last_height = new_height

        if (scroll_num + 1) % 5 == 0:
            log.info(f"   📜 Scroll {scroll_num + 1}/{num_scrolls} — URLs encontradas: {len(collected_urls)}")

    log.info(f"   📷 Total URLs extraídas: {len(collected_urls)}")
    return list(collected_urls)


def download_image(url: str) -> bytes | None:
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Referer": "https://www.pinterest.com/",
    }
    try:
        resp = requests.get(url, headers=headers, timeout=15)
        if resp.status_code == 200 and "image" in resp.headers.get("Content-Type", ""):
            return resp.content
    except Exception:
        pass
    return None

# ─────────────────────────────────────────────
#  MAIN
# ─────────────────────────────────────────────

def main():
    log.info("=" * 60)
    log.info("  DBZ Pinterest Scraper — Selenium")
    log.info(f"  Queries: {len(PINTEREST_QUERIES)} | Scrolls por query: {SCROLLS_PER_QUERY}")
    log.info("=" * 60)

    if DRIVE_FOLDER_ID == "PEGA_AQUI_EL_ID_DE_TU_CARPETA":
        log.error("⛔ Edita DRIVE_FOLDER_ID antes de ejecutar.")
        sys.exit(1)
    if not os.path.exists("credentials.json"):
        log.error("⛔ No encontré credentials.json.")
        sys.exit(1)

    LOCAL_TEMP_DIR.mkdir(exist_ok=True)

    hashes   = load_hashes()
    progress = load_progress()
    total    = progress["total"]
    current_index = FILE_INDEX_START + total

    log.info(f"✅ Imágenes previas: {total} | Índice actual: {current_index}")

    log.info("🔐 Conectando con Google Drive...")
    service = get_drive_service()
    log.info("✅ Conectado.")

    log.info("🌐 Iniciando Chrome...")
    driver = get_driver()
    log.info("✅ Chrome listo.")

    pending_upload = []

    def process_and_queue(data: bytes) -> bool:
        nonlocal current_index, total
        h = image_hash(data)
        if h in hashes:
            return False
        if not is_valid_image(data):
            return False
        # Detectar formato
        ext = ".jpg"
        if data[:8] == b'\x89PNG\r\n\x1a\n':
            ext = ".png"
        name = f"DBZ_frame_{current_index:0{FILE_INDEX_DIGITS}d}{ext}"
        save_path = LOCAL_TEMP_DIR / name
        save_path.write_bytes(data)
        hashes.add(h)
        current_index += 1
        total += 1
        progress["total"] = total
        pending_upload.append(save_path)
        return True

    def flush():
        if not pending_upload:
            return
        log.info(f"☁️  Subiendo {len(pending_upload)} imágenes a Drive...")
        for f in pending_upload:
            if upload_to_drive(service, f, DRIVE_FOLDER_ID):
                f.unlink(missing_ok=True)
        pending_upload.clear()
        save_hashes(hashes)
        save_progress(progress)
        log.info(f"📊 Total acumulado: {total}")

    try:
        for query in PINTEREST_QUERIES:
            if query in progress["done_queries"]:
                log.info(f"⏭️  Saltando (ya procesada): {query}")
                continue

            log.info(f"\n🔎 Query: '{query}'  ({total} imágenes acumuladas)")

            try:
                urls = scrape_pinterest_query(driver, query, SCROLLS_PER_QUERY)
            except KeyboardInterrupt:
                raise
            except Exception as e:
                log.warning(f"   ✗ Error en query '{query}': {e}")
                progress["done_queries"].append(query)
                save_progress(progress)
                continue

            accepted = 0
            for url in urls:
                data = download_image(url)
                if data is None:
                    continue
                if process_and_queue(data):
                    accepted += 1
                if len(pending_upload) >= UPLOAD_BATCH_SIZE:
                    flush()

            log.info(f"   ✔ Aceptadas: {accepted} / {len(urls)}")
            progress["done_queries"].append(query)
            save_progress(progress)
            save_hashes(hashes)
            time.sleep(2)

    except KeyboardInterrupt:
        log.info("\n⏸️  Pausado por el usuario.")
    finally:
        flush()
        try:
            driver.quit()
        except Exception:
            pass

    log.info("\n" + "=" * 60)
    log.info(f"  FINALIZADO — Total subidas: {total}")
    log.info(f"  Próximo índice: {current_index}")
    log.info("=" * 60)


if __name__ == "__main__":
    main()
