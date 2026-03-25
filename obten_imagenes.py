import os
import re
import requests
from urllib.parse import urlparse

# --- CONFIGURACIÓN ---
PROPERTY_ID = ""  # <-- Agrega aquí el propertyId
BEARER_TOKEN = ""  # <-- Agrega aquí tu Bearer Token de Guesty

# --- VALIDACIÓN ---
if not PROPERTY_ID:
    raise ValueError("ERROR: Debes definir un PROPERTY_ID antes de ejecutar el script.")

HEADERS = {
    "accept": "application/json",
    "authorization": f"Bearer {BEARER_TOKEN}"
}

# --- OBTENER NICKNAME / TÍTULO DE LA PROPIEDAD ---
listing_url = f"https://open-api.guesty.com/v1/listings/{PROPERTY_ID}"
response = requests.get(listing_url, headers=HEADERS)
dataguesty = response.json()

nick = dataguesty.get("nickname")
output_folder = nick if nick else dataguesty.get("title", "Sin título")
print(f"Obteniendo fotos de: {output_folder}")

# --- OBTENER FOTOS DIRECTAMENTE DE GUESTY ---
photos_url = f"https://open-api.guesty.com/v1/properties-api/property-photos/property-photos/{PROPERTY_ID}"
photos_response = requests.get(photos_url, headers=HEADERS)
photos_data = photos_response.json()

links = [photo["source"] for photo in photos_data["photos"]]

# --- DESCARGAR FOTOS ---
os.makedirs(output_folder, exist_ok=True)

for url in links:
    try:
        file_name = os.path.basename(urlparse(url).path)

        # Eliminar "original_" del nombre si existe
        file_name = re.sub(r'original_', '', file_name)

        response = requests.get(url)
        if response.status_code == 200:
            with open(os.path.join(output_folder, file_name), 'wb') as f:
                f.write(response.content)
            print(f"Descargada: {file_name}")
        else:
            print(f"Error {response.status_code}: {url}")
    except Exception as e:
        print(f"Error con {url}: {e}")

print(f"\nTotal descargadas: {len(links)} fotos")