import streamlit as st
from PIL import Image # Pour les images
import piexif  # Pour lire/écrire métadonnées EXIF

# Fonction pour convertir un nombre décimal en format pour EXIF GPS
def deg_to_dms_rational(deg_float):
    deg_float = abs(deg_float)              # Prendre la valeur absolue
    deg = int(deg_float)                    # Partie entière degrés
    min_float = (deg_float - deg) * 60      # Décimale convertie en minutes
    minutes = int(min_float)                 # Minutes entières
    sec_float = (min_float - minutes) * 60  # Décimale convertie en secondes
    seconds = int(round(sec_float * 100))   # Multiplier par 100

    # Retourne la liste de tuples (numérateur, dénominateur) utilisée par piexif
    return [(deg, 1), (minutes, 1), (seconds, 100)]

st.title("TP 4 – Outils informatiques collaboratifs")

# Upload de l'image par l'utilisateur
uploaded_file = st.file_uploader(
    "Insérez une photographie",
    type=["jpg", "jpeg", "png"],
    key="unique_file_uploader"
)

if uploaded_file is not None:
    # Ouvre l'image avec Pillow pour l'afficher
    image = Image.open(uploaded_file)
    st.image(image, caption="Image chargée", width="stretch")

    # Charge les métadonnées EXIF via piexif
    # Si pas d'EXIF, un dictionnaire vide est renvoyé
    exif_data = piexif.load(image.info.get("exif", b""))

    st.subheader("Métadonnées EXIF détectées")
    # Parcours toutes les sections EXIF (0th, Exif, GPS, etc.)
    for ifd_name, ifd_dict in exif_data.items():
        # Vérifie que la section n'est pas vide ou None
        if ifd_dict:
            st.write(f"{ifd_name} : {len(ifd_dict)} tags")
        else:
            st.write(f"{ifd_name} : 0 tags")  # Remplace None par 0 tags

    # Formulaire pour saisir la nouvelle latitude et longitude
    st.subheader("Modifier les coordonnées GPS")
    with st.form("gps_form"):
        lat = st.number_input("Latitude (ex : 48.8566)", format="%.6f")
        lon = st.number_input("Longitude (ex : 2.3522)", format="%.6f")
        gps_submit = st.form_submit_button("Modifier GPS")

    if gps_submit:
        # Prépare les données GPS au format EXIF
        gps_ifd = {
            piexif.GPSIFD.GPSLatitudeRef: b'N' if lat >= 0 else b'S',
            piexif.GPSIFD.GPSLatitude: deg_to_dms_rational(lat),
            piexif.GPSIFD.GPSLongitudeRef: b'E' if lon >= 0 else b'W',
            piexif.GPSIFD.GPSLongitude: deg_to_dms_rational(lon),
        }

        # On remplace ou on crée la section GPS
        exif_data["GPS"] = gps_ifd

        # Convertit les métadonnées en bytes prêtes à être ajoutées à l'image
        exif_bytes = piexif.dump(exif_data)

        # Sauvegarde la nouvelle image avec les EXIF modifiés
        new_image_path = "image_gps_modifiee.jpg"
        image.save(new_image_path, "jpeg", exif=exif_bytes)

        st.success("✔ GPS EXIF modifiés avec succès !")

        # Recharge la nouvelle image pour vérification des données GPS
        new_image = Image.open(new_image_path)
        new_exif = piexif.load(new_image.info.get("exif", b""))

        # Affiche les coordonnées GPS modifiées si elles existent
        if new_exif and new_exif.get("GPS"):
            gps_data = new_exif["GPS"]
            lat_ref = gps_data.get(piexif.GPSIFD.GPSLatitudeRef, b'').decode()
            lon_ref = gps_data.get(piexif.GPSIFD.GPSLongitudeRef, b'').decode()
            lat_val = gps_data.get(piexif.GPSIFD.GPSLatitude)
            lon_val = gps_data.get(piexif.GPSIFD.GPSLongitude)
            st.write("Coordonnées GPS dans l'image modifiée :")
            st.write(f"Latitude : {lat_val} {lat_ref}")
            st.write(f"Longitude : {lon_val} {lon_ref}")
        else:
            st.info("Les données GPS ne sont pas présentes dans l'image modifiée.")

        # Bouton pour télécharger l'image modifiée
        with open(new_image_path, "rb") as file_bytes:
            st.download_button(
                label="Télécharger l'image modifiée",
                data=file_bytes,
                file_name="image_gps_modifiee.jpg",
                mime="image/jpeg"
            )

