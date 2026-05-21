# 🐉 DBZ Pinterest Scraper

Scraper automatizado desarrollado en Python utilizando Selenium para recopilar imágenes relacionadas con Dragon Ball desde Pinterest.

El proyecto realiza búsquedas automáticas sobre múltiples categorías relacionadas con cosplay, figuras, ropa y merchandising de Dragon Ball, descargando imágenes en alta calidad y subiéndolas automáticamente a Google Drive.

---

# ✨ Características

- 🔎 Búsqueda automatizada en Pinterest
- 🖼️ Descarga de imágenes en alta resolución
- ☁️ Subida automática a Google Drive
- 🧠 Sistema anti-duplicados mediante hashes MD5
- 💾 Persistencia de progreso
- 🚫 Filtrado de contenido no deseado
- 📜 Logging detallado
- ⚡ Scroll automático con Selenium
- 🧩 Integración con Google Drive API

---

# 🛠️ Tecnologías utilizadas

- Python
- Selenium
- Requests
- Pillow
- Google Drive API
- WebDriver Manager

---

# 📦 Instalación

## Clonar repositorio

```bash
git clone https://github.com/reyes107xd/dbz-pinterest-scraper.git
```

---

## Instalar dependencias

```bash
pip install -r requirements.txt
```

---

# ▶️ Ejecución

```bash
python dbz_pinterest_scraper.py
```

---

# 🔐 Configuración

El proyecto utiliza Google Drive API para subir imágenes automáticamente.

Debes agregar:

- `credentials.json`

en la raíz del proyecto para habilitar autenticación.

---

# 📁 Estructura del proyecto

```bash
dbz-pinterest-scraper/
│
├── dbz_pinterest_scraper.py
├── requirements.txt
├── .gitignore
├── README.md
```

---


# 👨‍💻 Autor

Miguel Angel Reyes Espinosa