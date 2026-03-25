import os
import re
import requests
from urllib.parse import urlparse

# --- CONFIGURACIÓN ---
BEARER_TOKEN = ""  # <-- Agrega aquí tu Bearer Token de Guesty  

HEADERS = {
    "accept": "application/json",
    "authorization": f"Bearer {BEARER_TOKEN}"
}


def get_all_property_ids():
    """Obtiene todos los _id de las propiedades desde Guesty."""
    url = "https://open-api.guesty.com/v1/listings?fields=_id&limit=100"
    response = requests.get(url, headers=HEADERS)
    response.raise_for_status()
    data = response.json()

    ids = [listing["_id"] for listing in data.get("results", [])]
    print(f"Propiedades encontradas: {len(ids)}")
    return ids


def download_photos(property_id):
    """Descarga todas las fotos de una propiedad dado su ID."""
    if not property_id:
        raise ValueError("ERROR: property_id no puede estar vacío.")

    # --- OBTENER NICKNAME / TÍTULO ---
    listing_url = f"https://open-api.guesty.com/v1/listings/{property_id}"
    response = requests.get(listing_url, headers=HEADERS)
    response.raise_for_status()
    dataguesty = response.json()

    nick = dataguesty.get("nickname")
    output_folder = nick.replace(" ", "_") if nick else dataguesty.get("title", "Sin título").replace(" ", "_")
    print(f"\nObteniendo fotos de: {output_folder} ({property_id})")

    # --- OBTENER FOTOS ---
    photos_url = f"https://open-api.guesty.com/v1/properties-api/property-photos/property-photos/{property_id}"
    photos_response = requests.get(photos_url, headers=HEADERS)
    photos_response.raise_for_status()
    photos_data = photos_response.json()

    links = [photo["source"] for photo in photos_data.get("photos", [])]

    if not links:
        print(f"  Sin fotos para esta propiedad.")
        return

    # --- DESCARGAR FOTOS ---
    os.makedirs(output_folder, exist_ok=True)

    for url in links:
        try:
            file_name = os.path.basename(urlparse(url).path)
            file_name = re.sub(r'original_', '', file_name)

            img_response = requests.get(url)
            if img_response.status_code == 200:
                with open(os.path.join(output_folder, file_name), 'wb') as f:
                    f.write(img_response.content)
                print(f"  Descargada: {file_name}")
            else:
                print(f"  Error {img_response.status_code}: {url}")
        except Exception as e:
            print(f"  Error con {url}: {e}")

    print(f"  Total descargadas: {len(links)} fotos")


# --- MAIN ---
if __name__ == "__main__":
    property_ids = get_all_property_ids()

    for pid in property_ids:
        try:
            download_photos(pid)
        except Exception as e:
            print(f"Error procesando propiedad {pid}: {e}")